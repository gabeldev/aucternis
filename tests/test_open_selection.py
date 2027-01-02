import sys
from collections import Counter

import pytest

from aucternis import community as c
from aucternis.cardcheck import issues


def test_training_prefix_never_changes_reserved_cards(tmp_path):
    first = c.prepare(tmp_path, train_cards=180)
    large = c.prepare(tmp_path, train_cards=1600)
    assert large[: len(first)] == first
    assert Counter(r["language"] for r in large if r["split"] == "train") == {
        "pt-BR": 1600,
        "en": 1600,
    }
    assert all(r["split"] == "train" for r in large[len(first) :])
    assert c.prepare(tmp_path) == large
    with pytest.raises(ValueError, match="prefix"):
        c.prepare(tmp_path, train_cards=100)
    c.save(tmp_path / "training-input.json", {})
    with pytest.raises(ValueError, match="after training"):
        c.prepare(tmp_path, train_cards=1700)


def test_choose_late_valid_rewrite_and_resume_draws(tmp_path):
    card = next(r for r in c.cards() if r["split"] == "train" and r["truth"]["relation"] == "units")
    draft = card["facts"]
    row = {**card, "draft": draft, "language": "en"}
    seed = c.SEED + c.DRAWS * card["id"]
    left, right, _ = card["anchors"]
    good = draft.replace("Source: report", "Source: the report")
    wrong = good.replace(left, "@").replace(right, left).replace("@", right)
    outputs = [wrong, draft, "", wrong, wrong, wrong, wrong, good]
    calls = Counter()

    class Backend:
        def generate(self, prompt, s, limit):
            calls[s] += 1
            if s == seed + 4 and calls[s] == 1:
                raise ConnectionError
            return c.Generation(outputs[s - seed])

    with pytest.raises(ConnectionError):
        c.teacher(row, Backend(), tmp_path)
    selected = c.teacher(row, Backend(), tmp_path)
    assert selected["target"] == good
    assert selected["draws"] == 8 and selected["selected_seed"] == seed + 7
    assert len(selected["candidates"]) == 8
    assert [r["reasons"] for r in selected["candidates"][1:4]] == [
        ["copy"],
        ["empty"],
        ["duplicate"],
    ]
    assert calls == Counter(range(seed, seed + 8)) + Counter([seed + 4])
    assert "relation" in selected["candidates"][0]["reasons"]
    assert c.select([{**row, **selected}])


def test_reserved_teacher_never_uses_card_to_select():
    class Backend:
        def generate(self, prompt, s, limit):
            return c.Generation("The report is available for review today.")

    result = c.teacher(
        {
            "id": 0,
            "draft": "The report is available for review.",
            "split": "test",
            "language": "en",
        },
        Backend(),
    )
    assert result["draws"] == 2 and not result["candidates"]


def test_draft_retry_records_and_paragraphs(tmp_path):
    card = {**list(c.cards())[60], "language": "en"}
    text = card["facts"] + "\n\n" + (card["anchors"][0] + " and the team at the site ") * 4
    answers = iter([c.Generation("bad"), c.Generation(text)])
    result = c.draft(card, lambda *_: next(answers), tmp_path)
    assert "length" in result["attempts"][0]["reasons"]
    assert result["draft"] and "\n" not in result["draft"]
    assert len(list(tmp_path.glob("*.json"))) == 2


def test_floor_applies_per_language(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "prepare", lambda *_: [])
    monkeypatch.setattr(c, "stage", lambda *args: [])
    rows = [{"language": "en"}] * 401 + [{"language": "pt-BR"}] * 399
    monkeypatch.setattr(c, "select", lambda _: rows)
    c.save(tmp_path / "scope.json", {})
    for action in ("filter", "train"):
        monkeypatch.setattr(sys, "argv", ["community", action, "--run", str(tmp_path)])
        if action == "filter":
            c.main()
        else:
            with pytest.raises(SystemExit):
                c.main()
    assert not (tmp_path / "training-input.json").exists()


def test_valid_source_word_order_retains_numbers():
    card = list(c.cards())[60]
    text = card["facts"].replace("report R1060", "R1060 report")
    assert not issues(card, text)
    assert "numbers" in issues(card, text.replace("R1060", "R1061"))
