"""Find historical revision candidates. Alignment is not evidence of equivalence."""

from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from difflib import SequenceMatcher

from .corpus import normalized, shingles
from .panel import words


@dataclass(frozen=True)
class Alignment:
    before: str
    after: str
    anchors: int
    edited_words: int
    similarity: float


def align(before: Mapping[str, str], after: Mapping[str, str]) -> list[Alignment]:
    """Resolve source collisions among unique best proposals."""
    index = defaultdict(list)
    for key, text in before.items():
        for gram in shingles(normalized(text)):
            index[gram].append(key)
    proposals = defaultdict(list)
    for key, text in after.items():
        counts = Counter(
            source
            for gram in shingles(normalized(text))
            if len(index.get(gram, ())) <= 5
            for source in index.get(gram, ())
        )
        top = counts.most_common(2)
        if not top or top[0][1] < 6 or (len(top) == 2 and top[0][1] == top[1][1]):
            continue
        source, anchors = top[0]
        proposals[source].append((anchors, key))

    results = []
    for source, options in sorted(proposals.items()):
        options.sort(reverse=True)
        anchors, key = options[0]
        if len(options) > 1 and options[1][0] == anchors:
            continue
        a, b = words(before[source]), words(after[key])
        if min(len(a), len(b)) < 50 or max(len(a), len(b)) > 105 or abs(len(a) - len(b)) > 9:
            continue
        match = SequenceMatcher(None, a, b, autojunk=False)
        edits = sum(
            max(j - i, end - start) for op, i, j, start, end in match.get_opcodes() if op != "equal"
        )
        if edits >= 5 and 0.68 < match.ratio() < 0.94:
            results.append(Alignment(source, key, anchors, edits, match.ratio()))
    return results


def bounded_excerpt(text: str, start: str, end: str) -> str:
    """Extract one contiguous span. Reject missing or ambiguous boundaries."""
    if not start.strip() or not end.strip():
        raise ValueError("empty boundary")
    first = text.find(start)
    if first < 0 or text.find(start, first + 1) >= 0:
        raise ValueError("missing or repeated start")
    last = text.find(end, first + len(start))
    if last < 0 or text.find(end, last + 1) >= 0:
        raise ValueError("missing or repeated end after start")
    return text[first : last + len(end)]


def extent(before: str, after: str) -> tuple[int, int, int]:
    """Count normalized words and edits on the actual training span."""
    a, b = words(before), words(after)
    if not a or not b:
        raise ValueError("empty excerpt")
    edits = sum(
        max(j - i, end - start)
        for op, i, j, start, end in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        if op != "equal"
    )
    return len(a), len(b), edits


@dataclass(frozen=True)
class RevisionSpan:
    before: tuple[int, int]
    after: tuple[int, int]
    edited_words: int
    similarity: float


def changed_spans(before: list[str], after: list[str]) -> list[RevisionSpan]:
    """Find contiguous replacement hunks without padding edits with unchanged prose.

    One element per paragraph. Use an empty element for excluded material.
    Offsets are zero-based and half-open. Results need manual evidence review.
    """
    left, right = ([normalized(p) for p in side] for side in (before, after))
    matches = SequenceMatcher(None, left, right, autojunk=False)
    found = []
    for op, i, j, k, stop in matches.get_opcodes():
        if op != "replace" or max(j - i, stop - k) > 4:
            continue
        x, y = left[i:j], right[k:stop]
        if not all(x + y):
            continue
        a, b = words(" ".join(x)), words(" ".join(y))
        if min(len(a), len(b)) < 60 or max(len(a), len(b)) > 180:
            continue
        if Counter(t for t in a if t.isdecimal()) != Counter(t for t in b if t.isdecimal()):
            continue
        diff = SequenceMatcher(None, a, b, autojunk=False)
        if not 0.52 <= diff.ratio() <= 0.94:
            continue
        edits = sum(
            max(v - u, z - w) for kind, u, v, w, z in diff.get_opcodes() if kind != "equal"
        )
        if edits >= 8:
            found.append(RevisionSpan((i, j), (k, stop), edits, diff.ratio()))
    return found
