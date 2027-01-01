import pytest

from aucternis.alignment import align, bounded_excerpt, extent

BASE = " ".join(f"private{i}" for i in range(60))
EDIT = " ".join(BASE.split()[:20] + ["new"] * 6 + BASE.split()[26:])


def test_substantial_alignment_without_text():
    (pair,) = align({"a": BASE}, {"b": EDIT})
    assert (pair.before, pair.after, pair.edited_words) == ("a", "b", 6)
    assert pair.anchors == 50
    assert "private" not in repr(pair)


def test_ambiguous_and_repeated_passages():
    assert not align({"a": BASE, "b": BASE}, {"c": EDIT})
    assert not align({"a": BASE}, {"b": EDIT, "c": EDIT})
    assert not align({"a": BASE}, {"b": EDIT, "c": BASE})
    assert not align({}, {"c": EDIT})


def test_no_short_or_cosmetic_revisions():
    for text in (BASE.upper(), BASE + "!", BASE.replace("private1 ", "new "), "short"):
        assert not align({"a": BASE}, {"b": text})


def test_count_only_the_training_span():
    before = "Unrelated introductory material. Begin the long sentence here. End."
    after = "Begin the short sentence here! End."
    span = bounded_excerpt(before, "Begin", "End.")
    assert extent(span, after) == (6, 6, 1)
    assert extent(before, after)[2] == 4
    assert bounded_excerpt("A\nB\nC", "A", "C") == "A\nB\nC"


@pytest.mark.parametrize("source", ["", "End Begin", "Begin Begin End", "Begin End End"])
def test_ambiguous_boundaries(source):
    with pytest.raises(ValueError):
        bounded_excerpt(source, "Begin", "End")
