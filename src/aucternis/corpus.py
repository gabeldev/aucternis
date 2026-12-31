"""Validate versioned editorial pairs and audit split isolation."""

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, HttpUrl, StringConstraints, model_validator

NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Split = Literal["train", "validation", "test"]


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    url: HttpUrl
    revision: NonEmpty
    license: NonEmpty
    rights_evidence: HttpUrl
    redistribution_approved: bool
    research_training_approved: bool
    privacy_reviewed: bool


class Manifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal[1]
    corpus_version: NonEmpty
    sources: dict[NonEmpty, Source]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: NonEmpty
    source_id: NonEmpty
    author_id: NonEmpty
    document_id: NonEmpty
    language: NonEmpty
    genre: NonEmpty
    split: Split
    provenance: Literal["human", "hybrid", "model", "constructed"]
    reference_provenance: Literal["human", "constructed"]
    task: Literal["edit", "keep"]
    original: NonEmpty
    reference: NonEmpty
    anchors: list[NonEmpty]

    @model_validator(mode="after")
    def check_edit(self):
        if (self.original == self.reference) != (self.task == "keep"):
            raise ValueError("keep requires identical text and edit requires a revision")
        for anchor in self.anchors:
            if anchor not in self.original or anchor not in self.reference:
                raise ValueError(f"protected anchor absent from original or reference: {anchor!r}")
        return self


@dataclass(frozen=True)
class Corpus:
    manifest: Manifest
    records: tuple[Record, ...]
    fingerprint: str

    def statistics(self) -> dict:
        return {
            "version": self.manifest.corpus_version,
            "fingerprint": self.fingerprint,
            "records": len(self.records),
            "splits": dict(Counter(record.split for record in self.records)),
            "languages": dict(Counter(record.language for record in self.records)),
            "tasks": dict(Counter(record.task for record in self.records)),
            "reference_provenance": dict(
                Counter(record.reference_provenance for record in self.records)
            ),
        }


def normalized(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def shingles(text: str) -> set[tuple[str, ...]]:
    words = re.findall(r"\w+", text)
    return set(zip(words, words[1:], words[2:]))


def audit(records: list[Record], manifest: Manifest) -> None:
    ids: set[str] = set()
    groups: dict[tuple[str, str], Split] = {}
    exact: dict[str, str] = {}
    near_index: dict[tuple[str, ...], list[int]] = defaultdict(list)
    indexed: list[tuple[Record, set[tuple[str, ...]]]] = []
    for record in records:
        if record.id in ids:
            raise ValueError(f"duplicate record ID: {record.id}")
        ids.add(record.id)
        source = manifest.sources.get(record.source_id)
        if source is None or not source.privacy_reviewed:
            raise ValueError(f"{record.id}: source is missing or lacks privacy review")
        for kind in ("author_id", "document_id", "source_id"):
            key = (kind, getattr(record, kind))
            if groups.setdefault(key, record.split) != record.split:
                raise ValueError(f"{record.id}: {kind} crosses splits")
        for candidate in sorted({normalized(record.original), normalized(record.reference)}):
            if exact.setdefault(candidate, record.id) != record.id:
                raise ValueError(f"{record.id}: exact duplicate of {exact[candidate]}")
            grams = shingles(candidate)
            if len(grams) < 5:
                continue
            matches = Counter(index for gram in grams for index in near_index[gram])
            for index, overlap in matches.items():
                previous, previous_grams = indexed[index]
                union = len(grams) + len(previous_grams) - overlap
                if previous.split != record.split and overlap / union >= 0.8:
                    raise ValueError(f"{record.id}: near duplicate across splits of {previous.id}")
            for gram in grams:
                near_index[gram].append(len(indexed))
            indexed.append((record, grams))


def load_corpus(manifest_path: Path, records_path: Path) -> Corpus:
    manifest_data = manifest_path.read_bytes()
    records_data = records_path.read_bytes()
    manifest = Manifest.model_validate_json(manifest_data)
    records = []
    for number, line in enumerate(records_data.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(Record.model_validate_json(line))
        except ValueError as error:
            raise ValueError(f"{records_path}:{number}: {error}") from error
    if not records:
        raise ValueError("corpus contains no records")
    audit(records, manifest)
    fingerprint = hashlib.sha256(manifest_data + b"\0" + records_data).hexdigest()
    return Corpus(manifest, tuple(records), fingerprint)


def json_line(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)
