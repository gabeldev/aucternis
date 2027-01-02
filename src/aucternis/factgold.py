"""Score fact verifiers against independent human labels.

Labels are ``none``, ``minor`` or ``clear``. Only ``clear`` counts as an error.
"""

from __future__ import annotations

from collections.abc import Mapping

LABELS = ("none", "minor", "clear")


def _check(labels: Mapping[str, str]) -> None:
    bad = sorted({value for value in labels.values() if value not in LABELS})
    if bad:
        raise ValueError(f"unknown labels: {bad}")


def agreement(first: Mapping[str, str], second: Mapping[str, str]) -> dict:
    """Raw agreement and Cohen's kappa on clear versus not clear."""
    _check(first)
    _check(second)
    shared = sorted(first.keys() & second.keys())
    if not shared:
        raise ValueError("the reviewers share no items")
    a = [first[key] == "clear" for key in shared]
    b = [second[key] == "clear" for key in shared]
    n = len(shared)
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    rate_a, rate_b = sum(a) / n, sum(b) / n
    expected = rate_a * rate_b + (1 - rate_a) * (1 - rate_b)
    kappa = None if expected == 1 else (observed - expected) / (1 - expected)
    disputed = [key for key, x, y in zip(shared, a, b, strict=True) if x != y]
    return {"items": n, "agreement": observed, "kappa": kappa, "disputed": disputed}


def resolve(
    first: Mapping[str, str],
    second: Mapping[str, str],
    tiebreak: Mapping[str, str] | None = None,
) -> tuple[dict[str, bool], list[str]]:
    """Return item -> is clear error, plus items that still need a third reviewer."""
    disputed = agreement(first, second)["disputed"]
    third = tiebreak or {}
    _check(third)
    gold = {
        key: first[key] == "clear" for key in first.keys() & second.keys() if key not in disputed
    }
    gold.update({key: third[key] == "clear" for key in disputed if key in third})
    return gold, [key for key in disputed if key not in third]


def score(
    gold: Mapping[str, bool],
    flags: Mapping[str, bool],
    groups: Mapping[str, str],
    min_recall: float = 0.85,
    min_precision: float = 0.80,
) -> dict[str, dict]:
    """Score alarms per group. A missing verdict is an error, never a silent pass."""
    missing = sorted(gold.keys() - flags.keys())
    if missing:
        raise ValueError(f"verifier returned no verdict for: {missing}")
    result = {}
    for group in sorted({groups[key] for key in gold}):
        keys = [key for key in gold if groups[key] == group]
        tp = sum(gold[key] and flags[key] for key in keys)
        fp = sum(not gold[key] and flags[key] for key in keys)
        fn = sum(gold[key] and not flags[key] for key in keys)
        recall = tp / (tp + fn) if tp + fn else None
        precision = tp / (tp + fp) if tp + fp else None
        result[group] = {
            "items": len(keys),
            "errors": tp + fn,
            "caught": tp,
            "missed": fn,
            "false_alarms": fp,
            "recall": recall,
            "precision": precision,
            "accepted": recall is not None
            and precision is not None
            and recall >= min_recall
            and precision >= min_precision,
        }
    return result
