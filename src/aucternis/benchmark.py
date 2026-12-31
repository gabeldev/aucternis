"""Bilingual smoke metrics and model comparison records."""

from collections import Counter, defaultdict
from collections.abc import Callable
from difflib import SequenceMatcher
from time import perf_counter

from .corpus import Corpus, Record, Split, normalized
from .editing import Edit


def score(record: Record, edit: Edit) -> dict:
    output = normalized(edit.text)
    original = normalized(record.original)
    tokens = output.split()
    trigrams = list(zip(tokens, tokens[1:], tokens[2:]))
    return {
        "empty": not output,
        "truncated": edit.finish_reason == "length",
        "exact_reference": edit.text == record.reference,
        "changed": edit.text != record.original,
        "missing_anchors": [anchor for anchor in record.anchors if anchor not in edit.text],
        "anchors": len(record.anchors),
        "token_edit_fraction": 1 - SequenceMatcher(
            None, original.split(), tokens, autojunk=False
        ).ratio(),
        "repeated_trigram_fraction": (
            1 - len(set(trigrams)) / len(trigrams) if trigrams else 0.0
        ),
    }


def summarize(rows: list[dict]) -> dict:
    counts = Counter()
    time = sum(row["seconds"] for row in rows)
    completion_tokens = sum(row["completion_tokens"] or 0 for row in rows)
    complete_usage = all(row["completion_tokens"] is not None for row in rows)
    for row in rows:
        counts["exact_reference"] += row["exact_reference"]
        counts["anchors"] += row["anchors"]
        counts["missing_anchors"] += len(row["missing_anchors"])
        counts["keep_cases"] += row["task"] == "keep"
        counts["unnecessary_changes"] += row["task"] == "keep" and row["changed"]
        counts["empty"] += row["empty"]
        counts["truncated"] += row["truncated"]
    return {
        "cases": len(rows),
        **counts,
        "wall_seconds": time,
        "mean_latency_seconds": time / len(rows),
        "end_to_end_completion_tokens_per_second": (
            completion_tokens / time if complete_usage and time > 0 else None
        ),
        "mean_token_edit_fraction": sum(row["token_edit_fraction"] for row in rows) / len(rows),
        "mean_repeated_trigram_fraction": (
            sum(row["repeated_trigram_fraction"] for row in rows) / len(rows)
        ),
    }


def evaluate(corpus: Corpus, split: Split, editor: Callable[[str], Edit], metadata: dict) -> dict:
    rows = []
    languages = defaultdict(list)
    for record in corpus.records:
        if record.split != split:
            continue
        start = perf_counter()
        edit = editor(record.original)
        seconds = perf_counter() - start
        row = {
            "id": record.id,
            "language": record.language,
            "task": record.task,
            "output": edit.text,
            "seconds": seconds,
            "prompt_tokens": edit.prompt_tokens,
            "completion_tokens": edit.completion_tokens,
            "finish_reason": edit.finish_reason,
            **score(record, edit),
        }
        rows.append(row)
        languages[record.language].append(row)
    if not rows:
        raise ValueError(f"corpus contains no {split} records")
    return {
        "schema_version": 1,
        "corpus": corpus.statistics(),
        "split": split,
        "run": metadata,
        "overall": summarize(rows),
        "by_language": {language: summarize(items) for language, items in languages.items()},
        "cases": rows,
    }
