import pytest

from aucternis.supervision import edit_mask, publication_messages, tokenized_example


class ToyTokenizer:
    eos_token_id = 99

    def encode(self, text, **kwargs):
        return list(map(int, text))

    def apply_chat_template(self, messages, *, add_generation_prompt, **kwargs):
        prompt = [80, 81]
        if add_generation_prompt:
            return prompt
        return prompt + self.encode(messages[-1]["content"]) + [99, 88]


def example():
    return dict(
        prompt=publication_messages("12345678", "en"),
        completion=[dict(role="assistant", content="12305678")],
        chat_template_kwargs={"enable_thinking": False},
    )


def test_replacements_insertions_and_deletions():
    assert edit_mask([1, 2, 3, 4], [1, 7, 3, 4]) == [0, 1, 1, 0]
    assert edit_mask([1, 2, 3], [1, 4, 5, 2, 3]) == [0, 1, 1, 1, 0]
    assert edit_mask([1, 2, 3, 4], [1, 3, 4]) == [0, 1, 0]
    assert edit_mask([1, 2], [1]) == [1]
    assert edit_mask([1] * 16, [1] * 16) == ([0] * 7 + [1]) * 2
    with pytest.raises(ValueError):
        edit_mask([], [1])


def test_identical_tokens_and_complete_evaluation():
    full, focus = [
        tokenized_example(ToyTokenizer(), example(), focus=f, max_length=12) for f in (False, True)
    ]
    assert full["input_ids"] == focus["input_ids"]
    assert full["completion_mask"] == [0, 0] + [1] * 10
    assert focus["completion_mask"] == [0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1]


def test_reject_template_drift():
    tok = ToyTokenizer()
    with pytest.raises(ValueError, match="context"):
        tokenized_example(tok, example(), focus=True, max_length=11)
    tok.eos_token_id = 77
    with pytest.raises(ValueError, match="terminator"):
        tokenized_example(tok, example(), focus=True, max_length=12)


def test_bilingual_publication_format():
    pt = publication_messages(" Texto.", "pt-BR")
    assert pt[1] == {"role": "user", "content": " Texto."}
    assert pt[0]["role"] == "system"
    assert pt[0] != publication_messages(" Text.", "en")[0]
    with pytest.raises(ValueError):
        publication_messages("text", "fr")


def test_actual_trainer_labels_are_checked():
    from aucternis.supervision import verify_labels

    rows = [{"input_ids": [8, 1, 2], "completion_mask": [0, 1, 0]}]
    prepared = [{"input_ids": [8, 1, 2], "labels": [-100, 1, -100]}]
    assert verify_labels(rows, prepared) == 1
    for bad in [
        [],
        rows,
        [dict(prepared[0], labels=[8, 1, 2])],
        [dict(prepared[0], input_ids=[1, 8, 2])],
    ]:
        with pytest.raises(ValueError):
            verify_labels(rows, bad)
