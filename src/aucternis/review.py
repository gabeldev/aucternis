"""Prepare blinded editorial review packets from recorded benchmark runs."""

import json
from pathlib import Path
from random import Random
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict

from .corpus import Corpus, Record, Split


class ReportCase(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str
    language: str
    task: Literal["keep", "edit"]
    output: str
    empty: bool
    truncated: bool


class ReportCorpus(BaseModel):
    fingerprint: str


class Report(BaseModel):
    schema_version: Literal[1]
    corpus: ReportCorpus
    split: Split
    run: dict
    cases: list[ReportCase]


def load_report(
    path: Path, corpus: Corpus, split: Split, records: dict[str, Record]
) -> tuple[dict, dict[str, ReportCase]]:
    report = Report.model_validate_json(path.read_bytes())
    if report.corpus.fingerprint != corpus.fingerprint or report.split != split:
        raise ValueError(f"{path}: fingerprint or split does not match the review corpus")
    cases = {case.id: case for case in report.cases}
    if len(cases) != len(report.cases) or cases.keys() != records.keys():
        raise ValueError(f"{path}: duplicate, missing, or unexpected case IDs")
    for case_id, case in cases.items():
        item = records[case_id]
        if (case.language, case.task) != (item.language, item.task):
            raise ValueError(f"{path}: language or task does not match case {case_id}")
        if case.empty != (not case.output.strip()):
            raise ValueError(f"{path}: inconsistent empty flag in case {case_id}")
    return report.run, cases


def write_json(path: Path, value: dict) -> None:
    with path.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def export_packets(
    corpus: Corpus,
    split: Split,
    reports: list[Path],
    output: Path,
    reviewers: int,
    seed: int,
) -> int:
    records = {record.id: record for record in corpus.records if record.split == split}
    if not records:
        raise ValueError(f"corpus contains no {split} records")
    if len(reports) < 2 or len({path.resolve() for path in reports}) != len(reports):
        raise ValueError("provide at least two distinct benchmark reports")
    if reviewers < 2:
        raise ValueError("at least two reviewer packets are required")
    arms = [load_report(path, corpus, split, records) for path in reports]
    items = {case_id: uuid4().hex for case_id in records}
    rows = []
    mapping = {}
    for arm_index, (_, cases) in enumerate(arms, 1):
        for case_id, record in records.items():
            case = cases[case_id]
            candidate_id = uuid4().hex
            mapping[candidate_id] = {
                "blind_item_id": items[case_id],
                "record_id": case_id,
                "document_id": record.document_id,
                "arm": arm_index,
                "empty": case.empty,
                "truncated": case.truncated,
            }
            rows.append({
                "blind_item_id": items[case_id],
                "blind_candidate_id": candidate_id,
                "language": record.language,
                "genre": record.genre,
                "task": "revise" if record.task == "edit" else "keep",
                "source": record.original,
                "candidate": case.output,
            })

    output.mkdir(parents=True, exist_ok=False)
    coordinator = output / "coordinator"
    coordinator.mkdir()
    packets = output / "packets"
    packets.mkdir()
    write_json(coordinator / "key.json", {
        "schema_version": 1,
        "corpus_fingerprint": corpus.fingerprint,
        "split": split,
        "shuffle_seed": seed,
        "arms": {index: run for index, (run, _) in enumerate(arms, 1)},
        "candidates": mapping,
    })
    for reviewer in range(1, reviewers + 1):
        shuffled = rows.copy()
        Random(f"{seed}:{reviewer}").shuffle(shuffled)
        write_json(packets / f"reviewer-{reviewer:02d}.json", {
            "schema_version": 1,
            "rubric_version": "1",
            "candidates": shuffled,
        })
    return len(rows)
