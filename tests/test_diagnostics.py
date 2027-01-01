import pytest

from aucternis.diagnostics import diagnose


def test_matching_words_with_changed_punctuation():
    result = diagnose("A. B.", "A, B.")
    assert result == {
        "copy": False, "lexical": False, "distance": 0, "sentence_delta": -1, "flags": [],
    }


def test_flags_are_possible_loss_only():
    result = diagnose("Segundo a nota, talvez não abra se chover às 18.", "Abre às 19.")
    assert result["flags"] == [
        "attribution", "condition", "uncertainty", "negative", "numerals"
    ]
    assert result["lexical"]
    assert "chover" not in repr(result)
    assert diagnose("They said it may cost 10 or 10.", "It costs 10.")["flags"] == [
        "attribution", "uncertainty", "numerals"
    ]


def test_empty_and_reordered():
    assert not diagnose("Some input", "")["lexical"]
    assert not diagnose("12 and 14", "14 and 12")["flags"]
    with pytest.raises(ValueError):
        diagnose("", "Output")
