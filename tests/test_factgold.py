import pytest

from aucternis.factgold import agreement, resolve, score


def test_minor_and_none_agree_but_clear_is_disputed():
    first = {"a": "none", "b": "clear", "c": "clear", "d": "none"}
    second = {"a": "minor", "b": "clear", "c": "none", "d": "none"}
    result = agreement(first, second)
    assert result["agreement"] == 0.75
    assert result["kappa"] == pytest.approx(0.5)
    assert result["disputed"] == ["c"]


def test_kappa_is_undefined_without_variation():
    assert agreement({"a": "none"}, {"a": "none"})["kappa"] is None


def test_dispute_waits_for_third_reviewer():
    first, second = {"a": "clear", "b": "none"}, {"a": "none", "b": "none"}
    assert resolve(first, second) == ({"b": False}, ["a"])
    assert resolve(first, second, {"a": "clear"}) == ({"a": True, "b": False}, [])


def test_languages_are_accepted_separately():
    gold = {"p1": True, "p2": False, "e1": True, "e2": False}
    flags = {"p1": True, "p2": False, "e1": False, "e2": True}
    groups = {"p1": "pt-BR", "p2": "pt-BR", "e1": "en", "e2": "en"}
    result = score(gold, flags, groups)
    assert result["pt-BR"]["accepted"] is True
    assert result["en"]["accepted"] is False
    assert (result["en"]["missed"], result["en"]["false_alarms"]) == (1, 1)


def test_silent_verifier_and_missing_verdict_cannot_pass():
    assert score({"a": True}, {"a": False}, {"a": "en"})["en"]["accepted"] is False
    assert score({"a": False}, {"a": False}, {"a": "en"})["en"]["accepted"] is False
    with pytest.raises(ValueError, match="no verdict"):
        score({"a": True}, {}, {"a": "en"})


def test_bad_labels_and_disjoint_reviews_fail():
    with pytest.raises(ValueError, match="unknown"):
        agreement({"a": "maybe"}, {"a": "none"})
    with pytest.raises(ValueError, match="share no items"):
        agreement({"a": "none"}, {"b": "none"})
