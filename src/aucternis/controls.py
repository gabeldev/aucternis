"""Summarize paired generated controls without exporting texts or treating labels as truth."""

from collections.abc import Iterable
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Control(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    case: str = Field(min_length=1)
    draft: str = Field(min_length=1)
    output: str = Field(min_length=1)
    draft_human_pct: float = Field(ge=0, le=100)
    output_human_pct: float = Field(ge=0, le=100)
    fidelity: Literal["preserved", "changed", "uncertain", "unreviewed"]

    @model_validator(mode="after")
    def check_pair(self) -> "Control":
        if not all(value.strip() for value in (self.case, self.draft, self.output)):
            raise ValueError("blank case or text")
        if self.draft == self.output and self.draft_human_pct != self.output_human_pct:
            raise ValueError("duplicate strings must share one observation")
        return self


def summarize(controls: Iterable[Control]) -> dict[str, int]:
    """One version and one editing condition per panel, with a single scan per string."""
    cases = set()
    observations = {}
    edits = reviewed_edits = above = initial = crossings = 0
    for pair in controls:
        if pair.case in cases:
            raise ValueError("duplicate case")
        cases.add(pair.case)
        for text, score in (
            (pair.draft, pair.draft_human_pct),
            (pair.output, pair.output_human_pct),
        ):
            if observations.setdefault(text, score) != score:
                raise ValueError("conflicting scores for the same text")
        changed = pair.draft != pair.output
        preserved = changed and pair.fidelity == "preserved"
        edits += changed
        reviewed_edits += preserved
        initial += pair.draft_human_pct >= 90
        above += pair.output_human_pct >= 90
        crossings += preserved and pair.draft_human_pct < 90 <= pair.output_human_pct
    if not cases:
        raise ValueError("empty panel")
    return dict(
        cases=len(cases),
        unique_strings=len(observations),
        edits=edits,
        copies=len(cases) - edits,
        preserved_edits=reviewed_edits,
        initial_at_least_90=initial,
        output_at_least_90=above,
        preserved_crossings=crossings,
    )
