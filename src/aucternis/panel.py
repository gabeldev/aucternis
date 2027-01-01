"""Audit a fixed 100-case private panel. Never emit prose in reports."""

import hashlib
import re
from collections import Counter
from collections.abc import Iterable
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from .corpus import normalized

Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class Draft(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    case: str = Field(pattern=r"^[a-z0-9-]+$")
    language: Literal["pt-BR", "en"]
    genre: Literal["argument", "news", "narrative"]
    draft: str = Field(pattern=r"\S")
    provenance: Literal["GPT synthetic scenario"]


class Observation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    case: str
    adapter: Digest
    settings: Digest
    detector: str = Field(pattern=r"\S")
    output: str
    finished: bool
    fidelity: Literal["preserved", "changed", "uncertain", "unreviewed"]
    reason: str = Field(pattern=r"\S")
    human_pct: float | None = Field(ge=0, le=100, allow_inf_nan=False)


def words(text: str) -> tuple[str, ...]:
    return tuple(re.findall(r"\w+", normalized(text)))


def audit(raw: bytes, expected_sha256: str, rows: Iterable[Observation]) -> dict:
    """The caller supplies the preregistered panel digest independently of the results."""
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("panel digest mismatch")
    drafts = [Draft.model_validate_json(line) for line in raw.splitlines()]
    by_id = {item.case: item for item in drafts}
    quotas = Counter((d.language, d.genre) for d in drafts)
    expected = {
        (lang, genre): n
        for lang in ("en", "pt-BR")
        for genre, n in (("narrative", 17), ("news", 17), ("argument", 16))
    }
    originals = {words(d.draft) for d in drafts}
    if quotas != expected or len(by_id) != 100 or len(originals) != 100 or () in originals:
        raise ValueError("invalid panel composition")
    results = {}
    conditions = set()
    for row in rows:
        if row.case not in by_id or row.case in results:
            raise ValueError("unknown or repeated case")
        results[row.case] = row
        conditions.add((row.adapter, row.settings, row.detector))
    if len(conditions) > 1:
        raise ValueError("mixed conditions")
    outputs = Counter(words(r.output) for r in results.values())
    totals = Counter()
    groups = {f"{lang}/{genre}": Counter() for lang, genre in expected}
    for case, draft in by_id.items():
        result = results.get(case)
        if result is None:
            outcome = "missing"
        elif not result.finished or not (tokens := words(result.output)):
            outcome = "incomplete"
        elif tokens in originals:
            outcome = "copy"
        elif outputs[tokens] > 1:
            outcome = "duplicate"
        elif result.fidelity != "preserved":
            outcome = result.fidelity
        elif result.human_pct is None:
            outcome = "unmeasured"
        else:
            outcome = "pass" if result.human_pct >= 90 else "below"
        totals[outcome] += 1
        groups[f"{draft.language}/{draft.genre}"][outcome] += 1
    failures = 100 - totals["pass"]
    return dict(
        counts=dict(totals),
        groups={k: dict(v) for k, v in groups.items()},
        failures=failures,
        meets_target=failures <= 5,
    )
