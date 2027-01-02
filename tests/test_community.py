import re
from itertools import combinations

from aucternis.community import DOMAINS, FROZEN, example, fingerprint, pairs, score


def test_disjoint_frozen_splits():
    anchors = []
    for split, count in zip(DOMAINS, [512, 48, 96], strict=True):
        rows = pairs(split)
        assert len({row.draft for row in rows}) == count
        assert fingerprint(rows) == FROZEN[split]
        anchors.append({n for row in rows for n in re.findall(r"\d+", row.draft)})
        for row in rows:
            assert row.draft != row.target
            assert all(part in row.draft and part in row.target for part in row.clauses)
            assert score(row, row.target, True)["exact_complete"]
    for a, b in combinations(anchors, 2):
        assert a.isdisjoint(b)


def test_swapping_roles_survives_bag_of_numbers_but_fails_clauses():
    for row in pairs("dev")[:2]:
        a, b = (part.split()[0] for part in row.clauses)
        swapped = row.target.replace(a, "#").replace(b, a).replace("#", b)
        scores = score(row, swapped, True)
        assert scores["anchor_match"]
        assert not scores["both_clauses"]
        assert not scores["exact_complete"]


def test_copies_omissions_and_truncation():
    row = pairs("dev")[2]
    assert score(row, row.draft, True)["copy"]
    assert not score(row, row.target, False)["exact_complete"]
    assert not score(row, row.target.replace("não ", ""), True)["both_clauses"]
    assert not score(row, "", False)["anchor_match"]


def test_prompt_mask_and_eos():
    row = pairs("train")[0]

    class Tokenizer:
        eos_token_id = 7

        def apply_chat_template(self, messages, **kwargs):
            assert row.draft in messages[0]["content"]
            assert row.target not in messages[0]["content"]
            return [1, 2]

        def encode(self, text, **kwargs):
            assert text == row.target
            return [3, 4]

    assert example(Tokenizer(), row) == {
        "input_ids": [1, 2, 3, 4, 7],
        "labels": [-100, -100, 3, 4, 7],
    }
