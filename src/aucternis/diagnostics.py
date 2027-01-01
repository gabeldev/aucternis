"""Paired development diagnostics. Risk flags never replace blind review."""

import re
from collections import Counter
from difflib import SequenceMatcher

from .panel import words

_CUES = {
    "attribution": r"according to|said|reported|told|segundo|de acordo com|informou|disse",
    "condition": r"if|unless|provided that|caso|se|desde que|depende|depends",
    "uncertainty": (
        r"might|may|could|possibly|perhaps|expected|approximately|about|talvez|"
        r"pode|poderá|poderão|podem|prevista|cerca de|aproximadamente"
    ),
    "negative": r"no|not|never|cannot|não|nunca|nenhum|nenhuma|sem",
}


def diagnose(draft: str, output: str) -> dict:
    """Report only counts and labels, never the private content."""
    original, revised = words(draft), words(output)
    if not original:
        raise ValueError("empty input")
    match = SequenceMatcher(None, original, revised, autojunk=False)
    flags = []
    for label, pattern in _CUES.items():
        cue = re.compile(rf"\b(?:{pattern})\b", re.I)
        if len(cue.findall(draft)) > len(cue.findall(output)):
            flags.append(label)
    if Counter(re.findall(r"\d+", draft)) != Counter(re.findall(r"\d+", output)):
        flags.append("numerals")
    return {
        "copy": draft == output,
        "lexical": original != revised and bool(revised),
        "distance": 1 - match.ratio(),
        "sentence_delta": len(re.findall(r"[.!?]+(?=\s|$)", output))
        - len(re.findall(r"[.!?]+(?=\s|$)", draft)),
        "flags": flags,
    }
