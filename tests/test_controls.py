import pytest

from aucternis.controls import Control, summarize


def pair(case, before, after, start, end, fidelity="preserved"):
    return Control(
        case=case,
        draft=before,
        output=after,
        draft_human_pct=start,
        output_human_pct=end,
        fidelity=fidelity,
    )


def test_counts_only_reviewed_changes_and_keeps_originals_separate():
    panel = [
        pair("a", "one", "one", 100, 100),
        pair("b", "two", "three", 89, 90),
        pair("c", "four", "five", 0, 94, "uncertain"),
        pair("d", "six", "one", 20, 100, "changed"),
        pair("e", "seven", "eight", 90, 95),
        pair("f", "nine", "ten", 0, 99, "unreviewed"),
    ]
    assert summarize(panel) == dict(
        cases=6,
        unique_strings=10,
        edits=5,
        copies=1,
        preserved_edits=2,
        initial_at_least_90=2,
        output_at_least_90=6,
        preserved_crossings=1,
    )


@pytest.mark.parametrize(
    "args",
    [
        ("a", "a", 0, 100),
        ("a", "  ", 0, 0),
        ("a", "b", 0, 101),
        ("a", "b", -1, 0),
        ("a", "b", 0, float("nan")),
    ],
)
def test_invalid_observation(args):
    with pytest.raises(ValueError):
        pair("x", *args)


def test_invalid_panel():
    first = pair("x", "a", "b", 0, 2)
    for panel in [[], [first, first], [first, pair("z", "b", "c", 3, 0)]]:
        with pytest.raises(ValueError):
            summarize(panel)
