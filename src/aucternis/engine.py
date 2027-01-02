"""Local rewriting engine: generate candidates, check each one, keep the safest.

The parts are separate on purpose. A backend produces text, a checker reports problems
and a selector chooses. Any of them can be replaced without touching the others.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from http.client import HTTPConnection, HTTPException
from typing import Protocol
from urllib.parse import urlsplit

from .guard import GuardReport, detect_language, restore_quotations
from .spelling import check_all

# Prompt of the open humanizer model (Apache-2.0, jialinyyzz/humanizer). It was trained on
# this exact text, so the fingerprint is verified at import time.
INSTRUCTION = (
    "Rewrite the text below so it reads like a person wrote it, not a language model.\n"
    "\n"
    "Reorganize it as you see fit. Vary sentence length on purpose. Cut hedging,\n"
    "throat-clearing, and any sentence that only announces what comes next.\n"
    "Prefer the concrete word over the abstract one. It is fine to sound uneven.\n"
    "\n"
    "Every fact, number, unit, date, name and quotation must survive unchanged."
)
SEPARATOR = "\n\n### Rewritten:\n\n"
FINGERPRINT = "cc51d66b4c593fbe"


def rewrite_prompt(draft: str) -> str:
    return f"{INSTRUCTION}\n\n{draft.strip()}{SEPARATOR}"


if hashlib.sha256(rewrite_prompt("X").encode()).hexdigest()[:16] != FINGERPRINT:
    raise RuntimeError("the rewriting prompt was altered")


@dataclass(frozen=True)
class Generation:
    text: str
    tokens: int | None = None
    complete: bool = True


class Backend(Protocol):
    def generate(self, prompt: str, seed: int, max_tokens: int) -> Generation: ...


@dataclass(frozen=True)
class Candidate:
    text: str
    guard: GuardReport
    seed: int
    tokens: int | None = None


@dataclass(frozen=True)
class Passage:
    draft: str
    text: str
    status: str
    guard: GuardReport
    candidates: tuple[Candidate, ...] = ()


@dataclass(frozen=True)
class Result:
    text: str
    status: str
    passages: tuple[Passage, ...]
    seconds: float
    tokens: int
    settings: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "text": self.text,
            "status": self.status,
            "seconds": round(self.seconds, 2),
            "tokens": self.tokens,
            "settings": self.settings,
            "passages": [
                {
                    "draft": item.draft,
                    "text": item.text,
                    "status": item.status,
                    "guard": item.guard.as_dict(),
                    "candidates": len(item.candidates),
                }
                for item in self.passages
            ],
        }


class LlamaServer:
    """Text completion client for a llama.cpp server on this computer."""

    def __init__(self, address: str = "http://127.0.0.1:18145", timeout: int = 300):
        endpoint = urlsplit(address)
        if (
            endpoint.scheme != "http"
            or endpoint.hostname not in {"127.0.0.1", "::1"}
            or endpoint.username is not None
            or endpoint.path not in {"", "/"}
            or endpoint.query
            or endpoint.fragment
        ):
            raise ValueError("server must be a loopback HTTP origin")
        self.host, self.port, self.timeout = endpoint.hostname, endpoint.port or 80, timeout

    def request(self, method: str, path: str, payload: dict | None = None) -> dict:
        connection = HTTPConnection(self.host, self.port, timeout=self.timeout)
        try:
            body = None if payload is None else json.dumps(payload).encode("utf-8")
            connection.request(method, path, body, {"Content-Type": "application/json"})
            response = connection.getresponse()
            raw = response.read()
        except (OSError, HTTPException) as error:
            raise ConnectionError(
                f"no local model server at http://{self.host}:{self.port}"
            ) from error
        finally:
            connection.close()
        if response.status != 200:
            raise ValueError(f"local inference server returned HTTP {response.status}")
        return json.loads(raw)

    def generate(self, prompt: str, seed: int, max_tokens: int) -> Generation:
        result = self.request(
            "POST",
            "/completion",
            {
                "prompt": prompt,
                "n_predict": max_tokens,
                "seed": seed,
                "temperature": 1.0,
                "top_p": 0.95,
                "top_k": 0,
                "min_p": 0.0,
                "repeat_penalty": 1.0,
                "cache_prompt": True,
            },
        )
        try:
            return Generation(
                result["content"].strip(),
                result.get("tokens_predicted"),
                not result.get("truncated") and result.get("stop_type", "eos") != "limit",
            )
        except (AttributeError, KeyError, TypeError) as error:
            raise ValueError("unexpected response from local inference server") from error


Checker = Callable[[str, str, str], GuardReport]
Selector = Callable[[str, Sequence[Candidate]], Candidate | None]


def safest(draft: str, candidates: Sequence[Candidate]) -> Candidate | None:
    """Prefer fewer serious findings, then fewer findings, then generation order."""
    usable = [item for item in candidates if item.guard.status != "high"]
    if not usable:
        return None
    return min(usable, key=lambda item: len(item.guard.findings))


_KEEP = re.compile(r"^\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||```|~~~|!\[|<)")


def _blocks(text: str) -> list[tuple[str, bool]]:
    """Split on blank lines and mark fenced code, which may itself hold blank lines."""
    blocks: list[tuple[str, bool]] = []
    lines: list[str] = []
    fence = ""

    def flush(code: bool) -> None:
        if any(line.strip() for line in lines):
            blocks.append(("\n".join(lines), code))
        lines.clear()

    for line in text.split("\n"):
        mark = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            lines.append(line)
            if mark and mark[1].startswith(fence) and not mark[2].strip():
                flush(True)
                fence = ""
        elif mark and not (mark[1][0] == "`" and "`" in mark[2]):
            flush(False)
            fence = mark[1]
            lines.append(line)
        elif line.strip():
            lines.append(line)
        else:
            flush(False)
    flush(bool(fence))
    return blocks


def split_passages(text: str, target_words: int = 180) -> list[tuple[str, bool]]:
    """Split on blank lines and report whether each block is prose to rewrite.

    Headings, lists, tables, quotes and code are kept as written. Very short paragraphs
    are joined with the next one so that the model sees enough context.
    """
    blocks: list[tuple[str, bool]] = []
    for block, code in _blocks(text.replace("\r\n", "\n").strip("\n")):
        prose = not code and not _KEEP.match(block) and len(block.split()) >= 5
        if prose and blocks and blocks[-1][1]:
            before = blocks[-1][0]
            if len(before.split()) < 40 and len(f"{before} {block}".split()) <= target_words:
                blocks[-1] = (f"{before}\n\n{block}", True)
                continue
        blocks.append((block, prose))
    return blocks


class Engine:
    def __init__(
        self,
        backend: Backend,
        samples: int = 4,
        seed: int = 1,
        checker: Checker = check_all,
        selector: Selector = safest,
    ):
        if not 1 <= samples <= 32:
            raise ValueError("samples must be between 1 and 32")
        self.backend, self.samples, self.seed = backend, samples, seed
        self.checker, self.selector = checker, selector

    def passage(self, draft: str, language: str) -> tuple[Passage, int]:
        limit = min(2048, max(256, int(len(draft.split()) * 4)))
        candidates, tokens, seen = [], 0, set()
        for offset in range(self.samples):
            made = self.backend.generate(rewrite_prompt(draft), self.seed + offset, limit)
            tokens += made.tokens or 0
            text = restore_quotations(draft, made.text)
            if (
                not made.complete
                or not text.strip()
                or text.strip() == draft.strip()
                or text in seen
            ):
                continue
            seen.add(text)
            report = self.checker(draft, text, language)
            candidates.append(Candidate(text, report, self.seed + offset, made.tokens))
        chosen = self.selector(draft, candidates)
        if chosen is None:
            # A wrong fact costs more than an unedited sentence, so the draft is returned.
            unchanged = self.checker(draft, draft, language)
            return Passage(draft, draft, "kept", unchanged, tuple(candidates)), tokens
        status = "rewritten" if chosen.guard.status == "clear" else "review"
        return Passage(draft, chosen.text, status, chosen.guard, tuple(candidates)), tokens

    def rewrite(self, text: str, language: str | None = None) -> Result:
        if not text.strip():
            raise ValueError("the text is empty")
        lang = language or detect_language(text)
        if lang not in {"pt-BR", "en"}:
            raise ValueError("language must be pt-BR or en")
        started, passages, tokens = time.perf_counter(), [], 0
        for block, prose in split_passages(text):
            if prose:
                made, used = self.passage(block, lang)
                tokens += used
            else:
                made = Passage(block, block, "skipped", GuardReport(lang, ()))
            passages.append(made)
        states = {item.status for item in passages}
        status = next((s for s in ("review", "kept", "rewritten") if s in states), "skipped")
        return Result(
            "\n\n".join(item.text for item in passages),
            status,
            tuple(passages),
            time.perf_counter() - started,
            tokens,
            {"samples": self.samples, "seed": self.seed, "language": lang},
        )
