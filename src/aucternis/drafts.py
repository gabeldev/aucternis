"""Bind model-written inputs to existing approved training targets."""

import hashlib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .corpus import Corpus, NonEmpty, Record, audit
from .supervision import publication_messages


class Draft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    parent: NonEmpty
    original: NonEmpty
    provenance: Literal["model"]
    generator: NonEmpty
    review: Literal["meaning-rights-privacy-checked"]


class DraftSet(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bundle_sha256: NonEmpty
    drafts: list[Draft] = Field(min_length=1)


def augment(corpus: Corpus, path: Path, digest: str) -> list[dict]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("draft digest mismatch")
    data = DraftSet.model_validate_json(raw)
    if data.bundle_sha256 != corpus.fingerprint:
        raise ValueError("draft bundle mismatch")
    eligible = {
        r.id: r for r in corpus.records
        if r.split == "train" and r.task == "edit" and r.reference_provenance == "human"
        and corpus.manifest.sources[r.source_id].research_training_approved
    }
    rows = []
    checks = list(corpus.records)
    for item in data.drafts:
        parent = eligible.pop(item.parent, None)
        if parent is None:
            raise ValueError("ineligible or repeated draft parent")
        # Validate the derived pair including protected anchors. Audit only its
        # new input since the inherited target is already in the corpus.
        pair = Record.model_validate({
            **parent.model_dump(), "id": f"model-{parent.id}",
            "original": item.original, "provenance": item.provenance,
        })
        checks.append(pair.model_copy(update={"task": "keep", "reference": pair.original}))
        rows.append({
            "prompt": publication_messages(pair.original, pair.language),
            "completion": [{"role": "assistant", "content": pair.reference}],
            "chat_template_kwargs": {"enable_thinking": False},
        })
    audit(checks, corpus.manifest)
    return rows
