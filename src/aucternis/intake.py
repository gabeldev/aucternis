"""Check a private pair-review ledger before starting the bilingual pilot."""

import hashlib
from collections import Counter
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .corpus import Corpus, NonEmpty, Split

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
