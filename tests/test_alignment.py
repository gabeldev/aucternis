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

def test_changed_span_split_merge_and_stable_offsets():
    from aucternis.alignment import changed_spans

    original = BASE.split()
    revised = original[:30] + ["replacement"] * 9 + original[39:]
    single = ["header", BASE, "footer"]
    split = ["header", " ".join(revised[:25]), " ".join(revised[25:]), "footer"]
    (forward,) = changed_spans(single, split)
    (reverse,) = changed_spans(split, single)
    assert forward.before == reverse.after == (1, 2)
    assert forward.after == reverse.before == (1, 3)
    assert forward.edited_words == reverse.edited_words == 9
    assert "private" not in repr(forward)


def test_span_exclusions_and_no_padding():
    from aucternis.alignment import changed_spans

    revised = " ".join(["changed"] * 12 + BASE.split()[12:])
    assert not changed_spans([BASE], [revised, ""])
    assert not changed_spans([BASE + " 13 13"], [revised + " 13 14"])
    assert not changed_spans([BASE, "brief"], [BASE, "another short text"])
    assert not changed_spans([BASE], [EDIT])
    assert not changed_spans([BASE], [BASE, revised])
    assert not changed_spans([BASE], [BASE.upper()])
    assert not changed_spans([BASE], [" ".join(BASE.split()[i:i+12]) for i in range(0, 60, 12)])
