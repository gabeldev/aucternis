"""Experimental editing prompts and a training-only mask for reviewed edits."""

from collections.abc import Sequence
from difflib import SequenceMatcher

PUBLICATION = {
    "pt-BR": (
        "Edite o parágrafo para publicação em português brasileiro. Refaça a construção das "
        "frases, corte redundâncias e use verbos diretos, mantendo a voz e o registro do autor. "
        "Preserve todos os fatos, nomes, números, negações, incertezas, condições, atribuições "
        "e a ordem real dos eventos. Não invente detalhes nem explique a edição. "
        "Devolva apenas o parágrafo revisado."
    ),
    "en": (
        "Edit the paragraph for publication in English. Recast the sentences, cut redundancy "
        "and use direct verbs while keeping the author's voice and register. Preserve every "
        "fact, name, number, negation, uncertainty, condition, attribution and the actual order "
        "of events. Do not invent details or explain the edit. Return only the edited paragraph."
    ),
}


def publication_messages(draft: str, language: str) -> list[dict[str, str]]:
    """Use the same brief and roles as the 100-case evaluation."""
    if language not in PUBLICATION or not draft.strip():
        raise ValueError("expected a nonblank pt-BR or en draft")
    return [
        {"role": "system", "content": PUBLICATION[language]},
        {"role": "user", "content": draft},
    ]


def edit_mask(source: Sequence[int], target: Sequence[int]) -> list[int]:
    """Keep replacements, insertions and the next token after each edit.

    A deletion is learned by predicting the next surviving token instead
    of the dropped span. The caller also retains the assistant terminator
    for deletions at the end. Keep periodic anchors in unchanged spans.
    """
    if not source or not target:
        raise ValueError("empty source or target")
    mask = [0] * len(target)
    matcher = SequenceMatcher(None, source, target, autojunk=False)
    for tag, _, _, start, end in matcher.get_opcodes():
        if tag == "equal":
            for i in range(start + 7, end, 8):
                mask[i] = 1
        else:
            for i in range(start, min(end + 1, len(target))):
                mask[i] = 1
    if not any(mask):
        mask[-1] = 1
    return mask


def tokenized_example(tokenizer, example: dict, *, focus: bool, max_length: int) -> dict:
    """Keep context intact and reject any drift at the template boundaries."""
    options = dict(tokenize=True, return_dict=False, **example["chat_template_kwargs"])
    prompt = tokenizer.apply_chat_template(
        example["prompt"], add_generation_prompt=True, **options
    )
    full = tokenizer.apply_chat_template(
        example["prompt"] + example["completion"], add_generation_prompt=False, **options
    )
    source = tokenizer.encode(example["prompt"][-1]["content"], add_special_tokens=False)
    target = tokenizer.encode(example["completion"][0]["content"], add_special_tokens=False)
    end = len(prompt) + len(target)
    if not target or full[:end] != prompt + target or tokenizer.eos_token_id not in full[end:]:
        raise ValueError("unexpected token boundaries or missing assistant terminator")
    if len(full) > max_length:
        raise ValueError("example exceeds context limit")
    mask = edit_mask(source, target) if focus else [1] * len(target)
    return {
        "input_ids": full,
        "completion_mask": [0] * len(prompt) + mask + [1] * (len(full) - end),
    }


def verify_labels(expected: Sequence[dict], prepared: Sequence[dict]) -> int:
    """Check actual SFTTrainer rows before the first optimizer step."""
    if not expected or len(expected) != len(prepared):
        raise ValueError("trainer changed the dataset size")
    count = 0
    for before, after in zip(expected, prepared, strict=True):
        ids, mask = before["input_ids"], before["completion_mask"]
        labels = [t if keep else -100 for t, keep in zip(ids, mask, strict=True)]
        if after["input_ids"] != ids or after.get("labels") != labels:
            raise ValueError("trainer changed token alignment or supervision")
        count += sum(mask)
    return count
