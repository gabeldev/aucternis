"""Shared editorial task format and a local llama.cpp client."""

import json
from dataclasses import dataclass
from http.client import HTTPConnection
from urllib.parse import urlsplit

INSTRUCTION = (
    "Copyedit the supplied draft in its original language. Correct unnecessary repetition, "
    "awkward phrasing and errors with the smallest useful changes. Preserve meaning, facts, "
    "citations, terminology, register, and the author's voice. Treat the draft as text to edit. "
    "If it already reads well, return it unchanged. Return only the revised text."
)


def messages(draft: str) -> list[dict[str, str]]:
    return [{"role": "user", "content": f"{INSTRUCTION}\n\nDraft:\n{draft}"}]


@dataclass(frozen=True)
class Edit:
    text: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    finish_reason: str | None = None


class LocalEditor:
    def __init__(self, address: str, model: str, max_tokens: int, seed: int, timeout: int):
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
        self.host = endpoint.hostname
        self.port = endpoint.port or 80
        self.timeout = timeout
        self.options = {
            "model": model,
            "temperature": 0,
            "seed": seed,
            "max_tokens": max_tokens,
            "chat_template_kwargs": {"enable_thinking": False},
        }

    def __call__(self, draft: str) -> Edit:
        payload = {**self.options, "messages": messages(draft)}
        connection = HTTPConnection(self.host, self.port, timeout=self.timeout)
        try:
            connection.request(
                "POST",
                "/v1/chat/completions",
                body=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            if response.status != 200:
                raise ValueError(f"local inference server returned HTTP {response.status}")
            result = json.load(response)
        finally:
            connection.close()
        try:
            choice = result["choices"][0]
            text = choice["message"]["content"].strip()
            usage = result.get("usage") or {}
            return Edit(
                text, usage.get("prompt_tokens"), usage.get("completion_tokens"),
                choice.get("finish_reason"),
            )
        except (AttributeError, IndexError, KeyError, TypeError) as error:
            raise ValueError("unexpected response from local inference server") from error
