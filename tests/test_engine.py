import json
import socket
import threading
import time
from http.client import HTTPConnection

import pytest

from aucternis.engine import Engine, Generation, LlamaServer, rewrite_prompt, split_passages
from aucternis.server import make_server

DRAFT = "According to the council, 12 buses were bought in June for the new routes."
GOOD = "The council bought 12 buses in June for the new routes, according to its notice."


class Scripted:
    def __init__(self, *outputs):
        self.outputs, self.calls = outputs, []

    def generate(self, prompt, seed, max_tokens):
        self.calls.append((prompt, seed, max_tokens))
        value = self.outputs[(len(self.calls) - 1) % len(self.outputs)]
        return value if isinstance(value, Generation) else Generation(value, 10)


def test_candidate_with_wrong_number_is_never_chosen():
    backend = Scripted(DRAFT.replace("12", "15"), GOOD)
    result = Engine(backend, samples=2).rewrite(DRAFT)
    assert (result.text, result.status, result.tokens) == (GOOD, "rewritten", 20)
    assert [seed for _, seed, _ in backend.calls] == [1, 2]
    assert backend.calls[0][0] == rewrite_prompt(DRAFT)


def test_draft_is_kept_when_every_candidate_fails():
    result = Engine(Scripted(DRAFT.replace("June", "July")), samples=3).rewrite(DRAFT)
    assert (result.text, result.status) == (DRAFT, "kept")


def test_truncated_and_empty_outputs_are_discarded():
    backend = Scripted(Generation(GOOD, 10, complete=False), "")
    assert Engine(backend, samples=2).rewrite(DRAFT).status == "kept"


def test_markdown_structure_survives():
    code = "```python\nx = 1\n\ny = 2\n```"
    text = f"# Title\n\n{DRAFT}\n\n- one\n- two\n\n{code}"
    result = Engine(Scripted(GOOD), samples=1).rewrite(text)
    assert result.text == f"# Title\n\n{GOOD}\n\n- one\n- two\n\n{code}"
    assert [item.status for item in result.passages] == [
        "skipped",
        "rewritten",
        "skipped",
        "skipped",
    ]


def test_short_paragraphs_are_joined_for_context():
    first, second = "One short opening line here.", "Another short line follows it."
    assert split_passages(f"{first}\n\n{second}") == [(f"{first}\n\n{second}", True)]


def test_only_loopback_model_servers():
    for address in (
        "http://example.com",
        "https://127.0.0.1",
        "http://u@127.0.0.1",
        "http://127.0.0.1/x",
    ):
        with pytest.raises(ValueError, match="loopback"):
            LlamaServer(address)


@pytest.fixture
def api():
    server = make_server(Engine(Scripted(GOOD), samples=1), 0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    def call(method, path, body=None, **headers):
        connection = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        data = body if isinstance(body, bytes) or body is None else json.dumps(body).encode()
        connection.request(method, path, data, {"Content-Type": "application/json", **headers})
        response = connection.getresponse()
        value = json.loads(response.read())
        connection.close()
        return response.status, value

    yield call
    server.shutdown()
    server.server_close()
    thread.join()


def test_api_rewrites_and_checks(api):
    assert api("GET", "/health") == (200, {"status": "ok", "rewriting": True})
    status, value = api("POST", "/v1/rewrite", {"text": DRAFT})
    assert (status, value["text"], value["status"]) == (200, GOOD, "rewritten")
    status, value = api("POST", "/v1/guard", {"draft": DRAFT, "output": DRAFT.replace("12", "9")})
    assert (status, value["status"]) == (200, "high")


def test_api_rejects_bad_requests(api):
    assert api("POST", "/v1/rewrite", {"text": " "})[0] == 422
    assert api("POST", "/v1/rewrite", {"text": "a", "language": "fr"})[0] == 422
    assert api("POST", "/v1/rewrite", b"{")[0] == 400
    assert api("POST", "/v1/rewrite", b"[]")[0] == 400
    assert api("POST", "/v1/rewrite", {"text": "word " * 5001})[0] == 413
    assert api("GET", "/missing")[0] == 404


def test_api_refuses_other_sites(api):
    assert api("GET", "/health", Origin="https://example.com")[0] == 403
    assert api("GET", "/health", Host="attacker.example")[0] == 403
    assert api("POST", "/v1/guard", b"{}", **{"Content-Type": "text/plain"})[0] == 415


def test_busy_port_is_refused():
    first = make_server(None, 0)
    with pytest.raises(OSError):
        make_server(None, first.server_port)
    first.server_close()


PROSE = "This ordinary paragraph has more than five words."


@pytest.mark.parametrize(
    "code",
    [
        "~~~markdown\n```python\nx = 1\n\nprint('this line has more than five words')\n```\n~~~",
        "```markdown\n~~~\n```",
        "  ```\n  a\n\n  this code line has more than five words\n  ```",
    ],
)
def test_fenced_code_is_never_rewritten(code):
    assert split_passages(f"{PROSE}\n{code}\n\n{PROSE}") == [
        (PROSE, True),
        (code, False),
        (PROSE, True),
    ]


def test_open_fence_keeps_the_rest():
    assert split_passages("```\na\n\n" + PROSE) == [("```\na\n\n" + PROSE, False)]


def test_api_answers_malformed_requests(api):
    assert api("GET", "/health", Host="[")[0] == 403
    assert api("POST", "/v1/guard", b"{}", **{"Content-Length": "²"})[0] == 411
    started = time.monotonic()
    headers = {"Content-Length": "250000", "Expect": "100-continue"}
    assert api("POST", "/v1/guard", b"", **headers)[0] == 413
    assert time.monotonic() - started < 2


@pytest.mark.parametrize("answer", [b"nonsense\r\n\r\n", b"HTTP/1.0 200 OK\r\n\r\n[]"])
def test_broken_model_server_is_reported(answer):
    with socket.create_server(("127.0.0.1", 0)) as server:

        def reply():
            client, _ = server.accept()
            client.recv(65536)
            client.sendall(answer)
            client.close()

        threading.Thread(target=reply, daemon=True).start()
        model = LlamaServer(f"http://127.0.0.1:{server.getsockname()[1]}", 5)
        with pytest.raises((ConnectionError, ValueError)):
            model.generate("x", 1, 1)


def test_context_truncation_is_incomplete(monkeypatch):
    model = LlamaServer()
    response = {"content": GOOD, "truncated": True, "stop_type": "eos"}
    monkeypatch.setattr(model, "request", lambda *args: response)
    assert not model.generate("draft", 1, 100).complete


def test_local_page_on_another_port_is_another_origin(api):
    assert api("GET", "/health", Origin="http://127.0.0.1:1")[0] == 403


def test_echo_is_kept():
    assert Engine(Scripted(DRAFT), samples=1).rewrite(DRAFT).status == "kept"
