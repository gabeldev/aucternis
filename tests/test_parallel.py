import hashlib
import json
import threading
from argparse import Namespace
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from aucternis import community as c


@pytest.mark.parametrize("action", ["drafts", "base", "targets"])
def test_four_real_loopback_requests(tmp_path, monkeypatch, action):
    model = tmp_path / "mock.gguf"
    model.write_bytes(b"fixture")
    value = hashlib.sha256(b"fixture").hexdigest()
    monkeypatch.setattr(c, "GGUF" if action == "targets" else "QWEN_SHA", value)
    barrier = threading.Barrier(4, timeout=6)
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def send(self, obj):
            raw = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            self.send({"total_slots": 4, "model_path": str(model)})

        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append(self.path)
            barrier.wait()
            if self.path == "/completion":
                self.send(
                    {"content": "The local office received 12 maps today.", "stop_type": "eos"}
                )
            else:
                assert data["temperature"] == (0 if action == "base" else 0.8)
                text = data["messages"][0]["content"]
                self.send({"choices": [{"finish_reason": "stop", "message": {"content": text}}]})

    def produce(r, server):
        if action == "targets":
            return c.teacher(r, server)
        reply = c.chat(server, r["uid"], None if action == "base" else r["id"])
        return {"answer": reply.text}

    rows = [
        {"id": i, "uid": str(i), "draft": "The office received 12 maps today.", "language": "en"}
        for i in range(4)
    ]
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        args = Namespace(
            run=tmp_path,
            action=action,
            workers=4,
            gguf=model,
            server=f"http://127.0.0.1:{server.server_port}",
        )
        try:
            result = c.serve_rows(args, rows, produce)
        finally:
            server.shutdown()
            thread.join()
    assert [r["uid"] for r in result] == ["0", "1", "2", "3"]
    if action == "targets":
        assert calls == ["/completion"] * 8
    else:
        assert calls == ["/v1/chat/completions"] * 4
        assert all(r["answer"] == r["uid"] for r in result)
    model.unlink()
    assert c.serve_rows(args, rows, produce) == result


def test_retry_only_unfinished_and_keep_order(tmp_path):
    calls = Counter()
    rows = [{"uid": str(i)} for i in range(10)]

    def produce(row):
        uid = row["uid"]
        calls[uid] += 1
        if uid == "4" and calls[uid] == 1:
            raise ConnectionError("interrupted")
        return {"answer": uid}

    with pytest.raises(ConnectionError):
        c.stage(tmp_path, "drafts", rows, produce, 4)
    assert not (tmp_path / "drafts/4.json").exists()
    results = c.stage(tmp_path, "drafts", rows, produce, 4)
    assert [r["answer"] for r in results] == [r["uid"] for r in rows]
    assert all(calls[str(i)] == (2 if i == 4 else 1) for i in range(10))


def test_wrong_weight_or_slot_count(tmp_path, monkeypatch):
    model = tmp_path / "fixture"
    model.write_bytes(b"mock")
    args = Namespace(
        action="drafts", run=tmp_path, workers=4, gguf=model, server="http://127.0.0.1"
    )
    rows = [{"uid": "a"}]
    with pytest.raises(ValueError, match="GGUF"):
        c.serve_rows(args, rows, None)
    monkeypatch.setattr(c, "QWEN_SHA", hashlib.sha256(b"mock").hexdigest())
    monkeypatch.setattr(
        c.LlamaServer, "request", lambda *_: {"model_path": str(model), "total_slots": 1}
    )
    with pytest.raises(ValueError, match="workers"):
        c.serve_rows(args, rows, None)
