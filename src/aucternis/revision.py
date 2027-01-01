"""Opt-in structural revision for a bilingual editing experiment."""

from collections.abc import Sequence
from typing import Literal

from .editing import messages

BRIEFS = {
    "pt-BR": (
        "Faça uma nova redação completa deste parágrafo para o mesmo leitor. "
        "Comece por um detalhe concreto do meio ou do fim e reconstrua o texto a partir dele. "
        "Resolva repetições sem resumir. Conserve o jeito de falar, a pessoa do discurso, "
        "os tempos e a ordem real dos acontecimentos. Reproduza com precisão cada fato, "
        "quantidade, fonte, dúvida e condição. Um pedido não é uma obrigação. "
        "Não acrescente explicações, motivos, sentimentos, falas ou conclusões. "
        "Responda só com o parágrafo reescrito em português brasileiro."
    ),
    "en": (
        "Write a fresh version of this paragraph for the same reader. "
        "Open with a concrete detail from the middle or end and rebuild the paragraph "
        "around it. Remove repetition without summarizing. Retain the speaker's idiom, "
        "point of view, tense and actual sequence of events. Keep every fact, quantity, "
        "attribution, qualification and condition accurate. A request is not a requirement. "
        "Add no explanations, motives, feelings, quotations or conclusions. "
        "Return only the rewritten English paragraph."
    ),
}


def revision_messages(draft: str, language: Literal["pt-BR", "en"]) -> list[dict[str, str]]:
    """Separate the editorial instruction from the untrusted prose."""
    if language not in BRIEFS or not draft.strip():
        raise ValueError("a nonempty Portuguese or English draft is required")
    return [
        {"role": "system", "content": BRIEFS[language]},
        {"role": "user", "content": draft},
    ]


def panel_messages(
    drafts: Sequence[tuple[Literal["pt-BR", "en"], str]],
    mode: Literal["revision", "copyedit"],
) -> list[list[dict[str, str]]]:
    """Keep each condition in the same case order and validate inputs before inference."""
    if not drafts or mode not in {"revision", "copyedit"}:
        raise ValueError("expected a nonempty revision or copyedit panel")
    if any(lang not in BRIEFS or not draft.strip() for lang, draft in drafts):
        raise ValueError("unsupported language or blank input")
    return [
        revision_messages(draft, lang) if mode == "revision" else messages(draft)
        for lang, draft in drafts
    ]
