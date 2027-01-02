from dataclasses import asdict

import pytest

from aucternis import community as c
from aucternis import distill as d

DRAFT = "The team sent 12 maps to the local office."
GOOD = "The team sent 12 maps to the local office today."


def row(**kwargs):
    return dict(
        {
            "uid": "1-en",
            "language": "en",
            "draft": DRAFT,
            "split": "train",
            "target": GOOD,
            "complete": True,
            "status": "rewritten",
        },
        **kwargs,
    )


def test_split_and_resume(tmp_path):
    rows = c.prepare(tmp_path)
    assert len(rows) == 480
    assert len({r["facts"] for r in rows}) == 240
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        assert a["id"] == b["id"] and a["split"] == b["split"]
        assert a["language"] != b["language"]
    c.stage(tmp_path, "drafts", rows[:1], lambda _: {"draft": "saved"})
    calls = []
    result = c.stage(tmp_path, "drafts", rows[:2], lambda r: calls.append(r) or {"draft": "new"})
    assert calls == rows[1:2] and result[0]["draft"] == "saved"
    with pytest.raises(ValueError, match="stale"):
        c.stage(tmp_path, "drafts", [{**rows[0], "facts": "changed"}], None)


def test_draft_retry():
    card = {**next(c.cards()), "language": "en"}
    text = card["facts"] + " the example" * 21
    seq = iter([c.Generation(text, complete=False), c.Generation("short"), c.Generation(text)])
    assert c.draft(card, lambda *_: next(seq))["draft"] == text
    assert not c.draft(card, lambda *_: c.Generation(text * 9))["draft"]


def test_only_clean_training_outputs():
    card = list(c.cards())[60]
    raw = card["facts"]
    good = row(**card, draft=raw, target=raw + " Today.")
    bad = [
        row(target=DRAFT.upper()),
        row(target=GOOD.replace("12", "19")),
        row(complete=False),
        row(status="kept"),
        row(status="review"),
    ]
    assert c.select(bad + [good, good]) == [good]
    assert not c.select([good, {**good, "split": "test"}])
    assert len(list(c.unique([row(), row(draft=DRAFT.upper())]))) == 1
    with pytest.raises(ValueError, match="reserved"):
        d.example(None, row(split="dev"))


def test_teacher_and_test_denominator():
    class Fake:
        def generate(self, *args):
            return c.Generation(GOOD)

    assert c.teacher(row(id=0, split="test"), Fake())["target"] == GOOD
    rows = [
        row(
            language=lang,
            split="test",
            base=asdict(c.Generation(DRAFT)),
            adapter=asdict(c.Generation("", complete=False)),
        )
        for lang in c.LANGS
    ]
    for group in c.summarize(rows).values():
        assert not group["pass"]
        assert group["models"]["adapter"]["incomplete"] == 1
        assert group["models"]["base"]["copy"] == 1


def test_latest_complete_checkpoint(tmp_path):
    for n in [5, 10, 15]:
        path = tmp_path / f"checkpoint-{n}"
        path.mkdir()
        if n != 15:
            c.save(path / "ready.json", n)
    assert d.checkpoint(tmp_path).name == "checkpoint-10"


def test_cpu_forward_without_training(tmp_path):
    torch = pytest.importorskip("torch")
    pytest.importorskip("peft")
    from tokenizers import Tokenizer
    from tokenizers.models import WordLevel
    from tokenizers.pre_tokenizers import Whitespace
    from transformers import (
        PreTrainedTokenizerFast,
        Qwen3_5ForCausalLM,
        Qwen3_5TextConfig,
    )

    raw = Tokenizer(WordLevel({"<pad>": 0, "<eos>": 1, "<unk>": 2, "team": 3}, unk_token="<unk>"))
    raw.pre_tokenizer = Whitespace()
    tok = PreTrainedTokenizerFast(
        tokenizer_object=raw,
        pad_token="<pad>",
        eos_token="<eos>",
        unk_token="<unk>",
        chat_template="{{ messages[0]['content'] }}",
    )
    cfg = Qwen3_5TextConfig(
        vocab_size=4,
        hidden_size=16,
        intermediate_size=32,
        num_hidden_layers=2,
        num_attention_heads=2,
        num_key_value_heads=2,
        head_dim=8,
        linear_num_key_heads=2,
        linear_num_value_heads=2,
        linear_key_head_dim=8,
        linear_value_head_dim=8,
        layer_types=["linear_attention", "full_attention"],
        tie_word_embeddings=True,
    )
    model = Qwen3_5ForCausalLM(cfg)
    trainer = d.trainer_for(tmp_path, [row()], model, tok, cpu=True)
    batch = next(iter(trainer.get_train_dataloader()))
    assert batch["labels"][0, 0] == -100 and batch["labels"][0, -1] == 1
    with torch.inference_mode():
        trainer.model.eval()
        assert torch.isfinite(trainer.model(**batch).loss)
    assert d.decoder(trainer.model, tok, limit=2)("team").tokens in (1, 2)


def mock_request(path, model, payload, generate):
    if path == "/props":
        return {"model_path": str(model), "total_slots": 4}
    assert path == "/v1/chat/completions"
    assert payload["chat_template_kwargs"] == {"enable_thinking": False}
    task = payload["messages"][0]["content"]
    assert payload["temperature"] == (0.8 if task.startswith("Write") else 0.0)
    result = generate(task, payload["seed"] if payload["temperature"] else None)
    return {"choices": [{"message": {"content": result.text}, "finish_reason": "stop"}]}


def test_commands_resume_without_training(tmp_path, monkeypatch):
    import hashlib
    import sys

    pytest.importorskip("torch")
    run = tmp_path / "run"
    gguf = tmp_path / "mock.gguf"
    gguf.write_bytes(b"mock")
    monkeypatch.setattr(c, "GGUF", hashlib.sha256(b"mock").hexdigest())
    monkeypatch.setattr(c, "QWEN_SHA", c.GGUF)
    deck = list(c.cards())
    monkeypatch.setattr(c, "MIN_PAIRS", 1)
    monkeypatch.setattr(c, "cards", lambda count: [deck[0], deck[60]])
    monkeypatch.setattr(c, "guard_ready", lambda: True)

    def generate(task, seed=None):
        if seed is None:
            return c.Generation(task.split("\n")[-1])
        facts = task.split("only prose. ")[-1]
        words = " a equipe foi para o local" if "pt-BR" in task else " the team was at the site"
        words = " " + facts.split(",")[0] + words
        return c.Generation(facts + words * 7)

    class Server:
        def __init__(self, address):
            pass

        def request(self, method, path, payload=None):
            return mock_request(path, gguf, payload, generate)

        def generate(self, prompt, *args):
            text = prompt.split("\n\n")[-3]
            return c.Generation(text + (" hoje" if "equipe" in text else " today"))

    def simulate_training(directory, rows):
        assert len(rows) == 2 and all(r["split"] == "train" for r in rows)
        (directory / "adapter").mkdir()
        (directory / "adapter" / "adapter_model.safetensors").write_bytes(b"fixture")
        c.save(directory / "trained.json", {"adapter": d.identity(directory)})

    monkeypatch.setattr(c, "LlamaServer", Server)
    monkeypatch.setattr(d, "generator", lambda *args: generate)
    monkeypatch.setattr(d, "train", simulate_training)
    for action in ("drafts", "targets", "filter", "train", "base", "evaluate", "evaluate"):
        monkeypatch.setattr(
            sys, "argv", ["community", action, "--run", str(run), "--gguf", str(gguf)]
        )
        c.main()
    assert c.read(run / "report.json")["en"]["n"] == 1


def test_sample_review(tmp_path, monkeypatch):
    import hashlib
    import sys

    def run(action):
        monkeypatch.setattr(
            sys,
            "argv",
            ["community", action, "--sample", "--run", str(tmp_path), "--gguf", str(weights)],
        )
        c.main()

    ticks = iter(range(1000))
    monkeypatch.setattr(c, "perf_counter", lambda: next(ticks))
    weights = tmp_path / "fixture.gguf"
    weights.write_bytes(b"fixture")
    monkeypatch.setattr(c, "GGUF", hashlib.sha256(b"fixture").hexdigest())
    monkeypatch.setattr(c, "guard_ready", lambda: True)
    monkeypatch.setattr(c, "QWEN_SHA", c.GGUF)
    calls = []

    def generate(task, seed):
        calls.append(seed)
        facts = task.split("only prose. ")[-1]
        if "R1060" in facts:
            return c.Generation("short")
        words = " a equipe foi para o local" if "pt-BR" in task else " the team was at the site"
        words = " " + facts.split(",")[0] + words
        return c.Generation(facts + words * 7 + " <script>")

    class Server:
        def __init__(self, address):
            pass

        def request(self, method, path, payload=None):
            return mock_request(path, weights, payload, generate)

        def generate(self, prompt, *args):
            text = prompt.split("\n\n")[-3]
            if "R1061" in text:
                return c.Generation(text, complete=False)
            return c.Generation(text + (" hoje" if "equipe" in text else " today"))

    monkeypatch.setattr(c, "LlamaServer", Server)
    run("drafts")
    assert len(calls) == 28
    assert all(r["split"] == "train" for r in c.prepare(tmp_path, sample=True))
    run("targets")
    run("filter")
    summary = c.read(tmp_path / "sample.json")
    assert summary["cards"] == list(range(60, 72))
    for lang in c.LANGS:
        assert summary["languages"][lang] == {"planned": 12, "valid": 11, "accepted": 10}
    assert set(summary["seconds"]) == {"drafts", "targets", "filter"}
    assert summary["seconds"] == {"drafts": 48, "targets": 44, "filter": 1}
    page = (tmp_path / "sample.html").read_text(encoding="utf8")
    assert "<script>" not in page and "&lt;script&gt;" in page
    assert page.count("<article") == 24
    assert "Invalid draft" in page and "Incomplete" in page and "Accepted" in page
    assert "R1059" not in page and "R1072" not in page
    weights.unlink()
    monkeypatch.setattr(d, "generator", lambda: pytest.fail("reloaded writer"))
    run("drafts")
    run("targets")
    run("filter")
    assert len(calls) == 28
    assert c.read(tmp_path / "sample.json")["seconds"] == summary["seconds"]
    with pytest.raises(ValueError, match="input changed"):
        c.prepare(tmp_path)
    for action in ("train", "base", "evaluate"):
        with pytest.raises(SystemExit):
            run(action)
