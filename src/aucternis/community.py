"""Offline bilingual distillation from fictional fact cards."""

import argparse
import hashlib
import json
import random
import re
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from .cardcheck import pair_issues
from .engine import Engine, Generation, LlamaServer
from .guard import detect_language
from .spelling import check_all, unknown_words

BASE = "Qwen/Qwen3.5-4B"
REVISION = "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
QWEN_REPO = "ggml-org/Qwen3.5-4B-GGUF"
QWEN_COMMIT = "8d43d974efc48399cb58957ad49c8b26bf5a109c"
QWEN_SHA = "23ac53ca9a982b6e5f400a8d0efc97cf70734192e47ecd4babd8e7e0a53ed579"
TEACHER = "jialinyyzz/humanizer"
UPSTREAM = "2e57b6528a4070c33f3e09ca24e3325a84272f68"
GGUF = "2229574dec5178629575ee4a153dfee7d9e924ab997d0ad9d2ac622b67e44834"
SEED = 731
LANGS = ("pt-BR", "en")
GENRES = ("local news", "personal letter", "field notes", "memo", "diary", "bulletin")
EVENTS = (
    "restoring trail signs",
    "cataloguing books",
    "repairing boats",
    "planting trees",
    "sewing costumes",
    "inspecting bridges",
    "sorting parcels",
    "painting murals",
    "installing benches",
    "collecting samples",
)


def cards():
    rng = random.Random(SEED)
    for i in range(240):
        first, second = rng.sample(range(11, 98), 2)
        place = rng.choice(("Vale", "Porto", "Monte", "Vila")) + rng.choice(
            ("lume", "nora", "vira", "dora", "brisa", "vento")
        )
        event = rng.choice(EVENTS)
        mode = rng.choice(("planned, not confirmed", "completed", "delayed", "cancelled"))
        year = rng.randrange(2031, 2051)
        left, right = rng.sample(("Lira", "Nilo", "Vega", "Sabi", "Turi", "Duna"), 2)
        relation = rng.randrange(4)
        detail = (
            f"Team {left}: {first} units. Team {right}: {second} units.",
            f"{left} lent {first} tools to {right} for {second} days.",
            f"{left} requested {max(first, second)} seats. {right} had {min(first, second)}.",
            f"{left} estimates {first} hours. {right} disputes this and suggests {second}.",
        )[relation]
        values = sorted((first, second), reverse=True) if relation == 2 else [first, second]
        yield {
            "truth": {
                "event": event,
                "status": mode,
                "year": year,
                "values": values,
                "relation": ("units", "loan", "seats", "estimate")[relation],
            },
            "anchors": [left, right, place],
            "id": i,
            "split": "test" if i < 40 else "dev" if i < 60 else "train",
            "genre": GENRES[i % len(GENRES)],
            "words": rng.choice((60, 100, 145, 190)),
            "facts": f"{place}, {year}. {event}, status: {mode}. "
            f"{detail} "
            f"Source: report R{i + 1000}.",
        }


def key(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def freeze(path, data):
    if path.exists() and read(path) != data:
        raise ValueError(f"input changed: {path.name}")
    save(path, data)


def prepare(run, sample=False):
    run.mkdir(parents=True, exist_ok=True)
    deck = list(cards())
    if sample:
        deck = [c for c in deck if c["split"] == "train"][:12]
    freeze(
        run / "manifest.json",
        {
            "student": BASE,
            "revision": REVISION,
            "qwen_gguf": [QWEN_REPO, QWEN_COMMIT, QWEN_SHA],
            "teacher": TEACHER,
            "upstream": UPSTREAM,
            "gguf": GGUF,
            "cards": digest(deck),
            "sample": sample,
            "seed": SEED,
            "code": {
                p: digest(Path(__file__).with_name(p + ".py").read_text(encoding="utf8"))
                for p in ("community", "distill", "engine", "guard", "spelling", "cardcheck")
            },
        },
    )
    return [{**c, "language": lang, "uid": f"{c['id']}-{lang}"} for c in deck for lang in LANGS]


def stage(run, name, rows, produce, workers=1):
    """Keep completed rows on interruption. Order is independent of worker completion."""
    directory = run / name
    directory.mkdir(exist_ok=True)
    started, session = perf_counter(), uuid4().hex

    def one(row):
        path = directory / (row["uid"] + ".json")
        if not path.exists():
            start = perf_counter()
            result = produce(row)
            end = perf_counter()
            save(
                path,
                {
                    "input": digest(row),
                    "result": result,
                    "checksum": digest(result),
                    "seconds": end - start,
                    "session": session,
                    "elapsed": end - started,
                },
            )
        record = read(path)
        if record["input"] != digest(row) or record["checksum"] != digest(record["result"]):
            raise ValueError("stale stage input")
        return {**row, **record["result"]}

    if workers == 1:
        return [one(r) for r in rows]
    results = {}
    todo = iter(enumerate(rows))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        active = {}
        while True:
            while len(active) < workers:
                pair = next(todo, None)
                if pair is None:
                    break
                i, row = pair
                active[pool.submit(one, row)] = i
            if not active:
                break
            for future in wait(active, return_when=FIRST_COMPLETED).done:
                results[active.pop(future)] = future.result()
    return [results[i] for i in range(len(rows))]


def chat(server, task, seed=None):
    sampled = seed is not None
    payload = {
        "messages": [{"role": "user", "content": task}],
        "chat_template_kwargs": {"enable_thinking": False},
        "max_tokens": 640,
        "temperature": 0.8 if sampled else 0.0,
        "top_p": 0.95 if sampled else 1.0,
        "top_k": 0,
        "min_p": 0.0,
        "repeat_penalty": 1.0,
        "seed": seed if sampled else SEED,
    }
    reply = server.request("POST", "/v1/chat/completions", payload)
    choice = reply["choices"][0]
    text = choice["message"]["content"]
    if not isinstance(text, str):
        raise ValueError("invalid Qwen response")
    return Generation(
        text.strip(),
        reply.get("usage", {}).get("completion_tokens"),
        choice["finish_reason"] == "stop" and not reply.get("truncated"),
    )


def serve_rows(args, rows, produce):
    """Verify the model once before dispatch. A fully cached run needs no server."""
    name, run = args.action, args.run
    backend = None
    if any(not (run / name / (r["uid"] + ".json")).exists() for r in rows):
        if args.gguf is None:
            raise ValueError("--gguf is required for uncached outputs")
        expected = GGUF if name == "targets" else QWEN_SHA
        with args.gguf.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("wrong GGUF for " + name)
        backend = LlamaServer(args.server)
        props = backend.request("GET", "/props")
        if Path(props.get("model_path", "")).resolve() != args.gguf.resolve():
            raise ValueError("server model_path mismatch")
        if props.get("total_slots", 0) < args.workers:
            raise ValueError("increase llama-server -np or lower --workers")
        freeze(
            run / ("teacher.json" if name == "targets" else "qwen.json"),
            {"build": props.get("build_info"), "sha256": expected, "slots": props["total_slots"]},
        )
    result = stage(run, name, rows, lambda r: produce(r, backend), args.workers)
    print(name, len(rows), "rows,", round(stage_time(run, name, rows), 2), "seconds")
    return result


def stage_time(run, name, rows):
    sessions = {}
    for row in rows:
        record = read(run / name / (row["uid"] + ".json"))
        session = record["session"]
        sessions[session] = max(sessions.get(session, 0), record["elapsed"])
    return sum(sessions.values())


def draft(row, generate):
    task = (
        f"Write a fictional {row['genre']} in {row['language']}, about {row['words']} "
        "words (40 to 220), one paragraph. Use every fact, including the exact IDs, "
        "team names, digit quantities and attribution. No new facts. Return only prose. "
        + row["facts"]
    )
    for attempt in range(3):
        made = generate(task, SEED + row["id"] * 3 + attempt)
        text = made.text.strip()
        if (
            made.complete
            and 40 <= len(text.split()) <= 220
            and detect_language(text) == row["language"]
            and all(x.casefold() in key(text).split() for x in row["anchors"])
            and Counter(re.findall(r"\br?\d+\b", text.casefold()))
            == Counter(re.findall(r"\br?\d+\b", row["facts"].casefold()))
            and "\n\n" not in text
        ):
            return {"draft": text}
    return {"draft": ""}


def unique(rows):
    seen = set()
    for row in rows:
        token = key(row["draft"])
        if token and token not in seen:
            seen.add(token)
            yield row


def teacher(row, backend):
    calls = []

    class Recorder:
        def generate(self, *args):
            made = backend.generate(*args)
            calls.append(made)
            return made

    result = Engine(Recorder(), samples=2, seed=SEED + 2 * row["id"]).rewrite(
        row["draft"], row["language"]
    )
    return {
        "target": result.text,
        "status": result.status,
        "complete": bool(calls) and any(c.complete for c in calls),
        "truncated_calls": sum(not c.complete for c in calls),
    }


def select(rows):
    seen = {key(r["draft"]) for r in rows}
    seen.update(key(r["target"]) for r in rows if r["split"] != "train")
    selected = []
    for r in rows:
        if r["split"] != "train":
            continue
        text = r["target"]
        norm = key(text)
        if (
            norm
            and norm not in seen
            and r["complete"]
            and r["status"] == "rewritten"
            and not check_all(r["draft"], text, r["language"]).findings
            and not pair_issues(r)
        ):
            seen.add(norm)
            selected.append(r)
    return selected


def measure(row, answer):
    raw, lang = row["draft"], row["language"]
    text = answer.text
    report = check_all(raw, text, lang)
    missing, share = unknown_words(raw, text, lang)
    return {
        "findings": len(report.findings),
        "flagged": bool(report.findings),
        "damaged": any(f.kind == "misspelled" for f in report.findings),
        "unknown_types": len(missing),
        "unknown_share": share,
        "copy": key(text) == key(raw),
        "incomplete": not answer.complete or not text.strip(),
        "usable": bool(text.strip())
        and answer.complete
        and not report.findings
        and key(text) != key(raw),
    }


def summarize(rows):
    report = {}
    for lang in LANGS:
        group = [r for r in rows if r["language"] == lang]
        if not group:
            raise ValueError("empty language split")
        stats = {}
        for model in ("teacher", "base", "adapter"):
            totals = Counter()
            for r in group:
                answer = (
                    Generation(r["target"], complete=r["complete"])
                    if model == "teacher"
                    else (Generation(**r[model]))
                )
                totals.update(measure(r, answer))
            stats[model] = {k: v / len(group) for k, v in totals.items()}
        a, b, t = stats["adapter"], stats["base"], stats["teacher"]
        passed = (
            len(group) >= 30
            and a["usable"] >= b["usable"] + 0.05
            and a["usable"] >= t["usable"] - 0.05
            and a["damaged"] <= 0.05
            and a["incomplete"] <= 0.05
            and a["copy"] <= 0.10
        )
        report[lang] = {"n": len(group), "models": stats, "pass": passed}
    return report


def guard_ready():
    return check_all("It was −8°C.", "It was 8°C.", "en").status == "high"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("drafts", "targets", "filter", "train", "base", "evaluate")
    )
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--gguf", type=Path)
    parser.add_argument("--server", default="http://127.0.0.1:18145")
    parser.add_argument(
        "--sample",
        action="store_true",
        help="inspect 12 bilingual training cards in a separate run",
    )
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    args = parser.parse_args()
    if args.sample and args.action in {"train", "base", "evaluate"}:
        parser.error("sample mode is for drafts, targets and filter only")
    run = args.run
    rows = prepare(run, args.sample)
    from . import distill

    def missing(_):
        raise ValueError("complete earlier stages first")

    if args.action == "drafts":
        serve_rows(
            args, rows, lambda r, server: draft(r, lambda task, seed: chat(server, task, seed))
        )
        return
    drafts = stage(run, "drafts", rows, missing)
    rows = list(unique(drafts))
    print("Valid drafts", Counter((r["split"], r["language"]) for r in rows))
    if args.action == "targets":
        if not guard_ready():
            parser.error("install the signed quantity and truncation fixes from PR 47 first")
        serve_rows(args, rows, teacher)
        return
    rows = stage(run, "targets", rows, missing)
    start = perf_counter()
    train = select(rows)
    seal = {"rows": digest(rows), "train": digest(train)}
    if args.action == "filter":
        freeze(run / "split.json", seal)
        print("Training pairs", Counter(r["language"] for r in train))
        print(
            "Card review",
            Counter(issue for r in rows if r["split"] == "train" for issue in pair_issues(r)),
        )
        if args.sample:
            from .sample import review

            review(run, drafts, rows, train, perf_counter() - start)
        return
    if read(run / "split.json") != seal:
        parser.error("data changed after filtering")
    if args.action == "train":
        if any(not any(r["language"] == lang for r in train) for lang in LANGS):
            parser.error("missing training language")
        distill.train(run, train)
        return
    test = [r for r in rows if r["split"] == "test"]
    if args.action == "base":
        serve_rows(
            args, test, lambda r, server: {"base": asdict(chat(server, distill.instruction(r)))}
        )
        return
    distill.evaluate(run, stage(run, "base", test, missing))


if __name__ == "__main__":
    main()
