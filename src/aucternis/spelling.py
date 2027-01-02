"""Notice rewrites full of words that do not exist.

Small quantized models can produce damaged words, mostly in Portuguese. A few unknown words
are normal in any text, such as names and slang, so only a high share is reported.
"""

from __future__ import annotations

import re
from functools import lru_cache

from spellchecker import SpellChecker

from .guard import Finding, GuardReport, check

LIMIT, LEAST = 0.05, 3
_WORD = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
_PRONOUN = re.compile(r"-(?:me|te|se|l[oa]s?|n[oa]s?|lhes?|vos)(?:-[a-zí]+)?$")
_INFORMAL = {"pra", "pras", "pro", "pros", "tava", "tavam", "tô", "apê", "vó", "vô", "cê"}


@lru_cache(maxsize=2)
def _dictionary(language: str) -> SpellChecker:
    return SpellChecker(language=language.split("-")[0], distance=1)


def unknown_words(draft: str, output: str, language: str) -> tuple[set[str], float]:
    """Return lower-case words absent from the draft and the dictionary, and their share."""
    words = _WORD.findall(output.replace("’", "'"))
    source = _WORD.findall(draft.lower().replace("’", "'"))
    known = {part for word in source for part in (word, *word.split("-"))}
    known.update(_INFORMAL)
    fresh = []
    for word in words:
        if word != word.lower() or _PRONOUN.search(word):
            # Names, terms such as eSIM, and verb forms such as "enviá-lo" are not in dictionaries.
            continue
        word = word.removesuffix("'s").removesuffix("'")
        for part in (word,) if "'" in word else word.split("-"):
            if part and part not in known:
                fresh.append(part)
    missing = set(_dictionary(language).unknown(set(fresh)))
    return missing, sum(part in missing for part in fresh) / max(1, len(words))


def check_all(draft: str, output: str, language: str | None = None) -> GuardReport:
    """Rules of :func:`aucternis.guard.check` plus the spelling check."""
    report = check(draft, output, language)
    if draft.strip() == output.strip():
        return report
    missing, share = unknown_words(draft, output, report.language)
    if len(missing) < LEAST or share <= LIMIT:
        return report
    finding = Finding(
        "misspelled",
        "high",
        "Many words are not in the dictionary.",
        output=", ".join(sorted(missing)[:12]),
    )
    return GuardReport(report.language, (*report.findings, finding))
