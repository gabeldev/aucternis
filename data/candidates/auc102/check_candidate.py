"""Verify the deliberately unapproved AUC-102 source allocation offline.

From the Aucternis checkout: python data/candidates/auc102/check_candidate.py.
This checks metadata and fail-closed behavior only, not actual text rights.
"""

import json
from collections import Counter
from pathlib import Path

from aucternis.corpus import Manifest, Record, audit


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    root = Path(__file__).resolve().parent
    manifest = Manifest.model_validate_json((root / "candidate-manifest.json").read_bytes())
    allocation = json.loads((root / "candidate-allocation.json").read_bytes())
    works = allocation["works"]
    require(allocation["status"] == "CANDIDATE_ONLY", "unexpected allocation status")
    require(
        allocation["approved_training_records"] == allocation["publicly_releasable_records"] == 0,
        "candidate metadata must not approve records",
    )
    require(
        set(manifest.sources) == {row["source_id"] for row in works},
        "allocation and manifest sources differ",
    )
    for field in ("author_id", "document_id", "source_id"):
        require(len({row[field] for row in works}) == len(works), f"duplicate {field}")
    for row in works:
        source = manifest.sources[row["source_id"]]
        require(source.revision == f"sha256:{row['sha256']}", "source fingerprint mismatch")
        require(
            not source.research_training_approved
            and not source.redistribution_approved
            and not source.privacy_reviewed,
            "candidate source unexpectedly cleared",
        )
    require(
        Counter((row["language"], row["split"]) for row in works)
        == {
            ("en", "train"): 1,
            ("en", "validation"): 1,
            ("pt", "train"): 1,
            ("pt", "validation"): 1,
        },
        "candidate train/validation coverage mismatch",
    )
    holdout = allocation["external_test_candidates"]
    require(
        holdout["en"] == holdout["pt"] == 1
        and holdout["records_approved"] == 0
        and holdout["content_sealed"]
        and not holdout["identity_verified"],
        "external holdout gate/coverage mismatch",
    )
    # Constructed sentinel confirms the existing audit rejects an unreviewed source.
    sentinel = Record(
        id="sentinel",
        source_id=works[0]["source_id"],
        author_id="sentinel",
        document_id="sentinel",
        language="en",
        genre="test",
        split="train",
        provenance="constructed",
        reference_provenance="constructed",
        task="keep",
        original="Synthetic audit sentinel",
        reference="Synthetic audit sentinel",
        anchors=[],
    )
    try:
        audit([sentinel], manifest)
    except ValueError as exc:
        require("privacy" in str(exc), "unexpected audit failure")
    else:
        raise ValueError("unreviewed source was admitted")
    print(
        "PASS: schema, group allocation, all rights gates, sentinel rejection; 0 approved records"
    )


if __name__ == "__main__":
    main()
