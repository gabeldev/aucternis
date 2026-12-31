"""Check a private pair-review ledger before starting the bilingual pilot."""

import hashlib
from collections import Counter
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .corpus import Corpus, NonEmpty, Split, json_line, load_corpus

Fingerprint = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class PairReview(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    draft_evidence: NonEmpty
    revision_evidence: NonEmpty
    rights_evidence: NonEmpty
    privacy_evidence: NonEmpty
    contributors: Annotated[list[NonEmpty], Field(min_length=1)]
    source_families: Annotated[list[NonEmpty], Field(min_length=1)]
    decision: Literal["approved", "pending", "rejected"]
    human_revision_verified: bool
    privacy_approved: bool
    colab_training_approved: bool
    sealed_evaluation_approved: bool
    redistribution_approved: bool


class ReviewLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: Literal[1]
    corpus_fingerprint: Fingerprint
    pairs: dict[NonEmpty, PairReview]


class BundleReceipt(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: Literal[1]
    original_corpus_fingerprint: Fingerprint
    ledger_fingerprint: Fingerprint
    colab_corpus_fingerprint: Fingerprint


def export_colab_bundle(corpus: Corpus, intake: dict, output: Path) -> BundleReceipt:
    records = [record for record in corpus.records if record.split != "test"]
    source_ids = {record.source_id for record in records}
    manifest = corpus.manifest.model_dump(mode="json")
    evidence = "https://github.com/gabeldev/aucternis/blob/main/docs/pilot-intake.md"
    manifest["sources"] = {
        key: {**source, "url": evidence, "rights_evidence": evidence}
        for key, source in manifest["sources"].items()
        if key in source_ids
    }
    output.mkdir(parents=True, exist_ok=False)
    manifest_path = output / "manifest.json"
    records_path = output / "records.jsonl"
    manifest_path.write_bytes((json_line(manifest) + "\n").encode())
    records_path.write_bytes("".join(
        json_line(record.model_dump(mode="json")) + "\n" for record in records
    ).encode())
    bundle = load_corpus(manifest_path, records_path)
    receipt = BundleReceipt(
        schema_version=1,
        original_corpus_fingerprint=corpus.fingerprint,
        ledger_fingerprint=intake["ledger_fingerprint"],
        colab_corpus_fingerprint=bundle.fingerprint,
    )
    (output / "intake-receipt.json").write_text(receipt.model_dump_json(indent=2) + "\n", "utf-8")
    return receipt


def verify_colab_bundle(corpus: Corpus, original: str, path: Path) -> BundleReceipt:
    try:
        receipt = BundleReceipt.model_validate_json(path.read_bytes())
    except ValidationError:
        raise ValueError("Colab intake receipt does not match schema v1") from None
    if receipt.original_corpus_fingerprint != original:
        raise ValueError("Colab receipt does not match the original frozen corpus")
    if receipt.colab_corpus_fingerprint != corpus.fingerprint:
        raise ValueError("Colab bundle does not match the intake receipt")
    if any(record.split == "test" for record in corpus.records):
        raise ValueError("Colab training bundles must exclude sealed test records")
    return receipt


def check_pilot(corpus: Corpus, ledger_path: Path) -> dict:
    raw_ledger = ledger_path.read_bytes()
    try:
        ledger = ReviewLedger.model_validate_json(raw_ledger)
    except ValidationError:
        raise ValueError("private review ledger does not match schema v1") from None
    if ledger.corpus_fingerprint != corpus.fingerprint:
        raise ValueError("review ledger does not match the frozen corpus fingerprint")
    if ledger.pairs.keys() != {record.id for record in corpus.records}:
        raise ValueError("review ledger must cover exactly the frozen corpus records")

    groups: dict[tuple[str, str], Split] = {}
    coverage: Counter[tuple[str, str, str]] = Counter()
    issues: Counter[str] = Counter()
    for record in corpus.records:
        pair = ledger.pairs[record.id]
        source = corpus.manifest.sources[record.source_id]
        if pair.decision != "approved":
            issues["pending_or_rejected"] += 1
        if not pair.human_revision_verified or record.reference_provenance != "human":
            issues["unverified_human_reference"] += 1
        if not pair.privacy_approved:
            issues["unapproved_privacy"] += 1
        if record.split == "test":
            if not pair.sealed_evaluation_approved:
                issues["unapproved_sealed_evaluation"] += 1
        elif not pair.colab_training_approved or not source.research_training_approved:
            issues["unapproved_colab_training"] += 1
        if pair.redistribution_approved and not source.redistribution_approved:
            issues["conflicting_redistribution_scope"] += 1

        # Use the same pseudonym for a person even if their editorial role changes.
        for kind, tokens in (
            ("contributor", [record.author_id, *pair.contributors]),
            ("source family", pair.source_families),
        ):
            previous_splits = {groups.setdefault((kind, token), record.split) for token in tokens}
            if previous_splits != {record.split}:
                issues[f"cross_split_{kind.replace(' ', '_')}"] += 1
        coverage[record.split, record.language, record.task] += 1

    for split in ("train", "validation", "test"):
        for language in ("en", "pt-BR"):
            if not coverage[split, language, "edit"]:
                issues[f"missing_edit_{split}_{language}"] += 1
    if issues:
        summary = ", ".join(f"{name}={count}" for name, count in sorted(issues.items()))
        raise ValueError(f"pilot intake failed ({summary})")
    return {
        "corpus_fingerprint": corpus.fingerprint,
        "ledger_fingerprint": hashlib.sha256(raw_ledger).hexdigest(),
        "reviewed_pairs": len(ledger.pairs),
        "pairs_with_redistribution_approval": sum(
            pair.redistribution_approved for pair in ledger.pairs.values()
        ),
        "counts": [
            {"split": split, "language": language, "task": task, "pairs": count}
            for (split, language, task), count in sorted(coverage.items())
        ],
    }
