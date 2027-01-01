from aucternis.alignment import align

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
