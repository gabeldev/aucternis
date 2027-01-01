import pytest

from aucternis.editing import messages
from aucternis.revision import BRIEFS, panel_messages, revision_messages


def test_panel_matches_baseline_and_preserves_order():
    cases = [("en", "A request or a rule?"), ("pt-BR", "   A feira será no sábado.\n")]
    assert panel_messages(cases, "copyedit") == [messages(t) for _, t in cases]
    revision = panel_messages(cases, "revision")
    for chat, (language, original) in zip(revision, cases, strict=True):
        assert chat == [
            {"role": "system", "content": BRIEFS[language]},
            {"role": "user", "content": original},
        ]
    assert revision[0][0] != revision[1][0]


@pytest.mark.parametrize("mode", ["revision", "copyedit"])
def test_both_conditions_reject_invalid_inputs(mode):
    for cases in [[], [("fr", "Bonjour")], [("pt-BR", " \n")]]:
        with pytest.raises(ValueError):
            panel_messages(cases, mode)


def test_no_implicit_fallback():
    with pytest.raises(ValueError):
        revision_messages("draft", "es")
    with pytest.raises(ValueError):
        panel_messages([("en", "draft")], "other")
