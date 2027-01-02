"""Aucternis command line tools."""

import argparse
import json
import sys
from pathlib import Path

from . import evaluation
from .benchmark import evaluate
from .corpus import load_corpus
from .editing import Edit, LocalEditor
from .engine import Engine, LlamaServer
from .intake import check_pilot, export_colab_bundle
from .review import export_packets
from .server import make_server
from .spelling import check_all


def positive(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def port(value: str) -> int:
    number = int(value)
    if not 0 <= number <= 65535:
        raise argparse.ArgumentTypeError("expected a port between 0 and 65535")
    return number


def read_text(source: str) -> str:
    if source == "-":
        return sys.stdin.buffer.read().decode("utf-8-sig")
    return Path(source).read_text(encoding="utf-8-sig")


def emit(value: str) -> None:
    """Write UTF-8 even when a Windows console uses another code page."""
    sys.stdout.buffer.write((value + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


def write_new(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        handle.write(value)


def rewrite(args: argparse.Namespace) -> int:
    engine = Engine(LlamaServer(args.server, args.timeout), args.samples, args.seed)
    result = engine.rewrite(read_text(args.input), args.language)
    shown = json.dumps(result.as_dict(), ensure_ascii=False, indent=2) if args.json else result.text
    if args.output:
        write_new(args.output, shown + "\n")
    else:
        emit(shown)
    for number, passage in enumerate(result.passages, 1):
        if passage.status == "kept":
            print(f"passage {number}: kept as written, no safe rewrite", file=sys.stderr)
        for finding in passage.guard.findings:
            detail = finding.draft or finding.output
            print(f"passage {number}: {finding.message} {detail}".rstrip(), file=sys.stderr)
    print(f"{result.status}, {result.seconds:.1f} s, {result.tokens} tokens", file=sys.stderr)
    return 0


def guard(args: argparse.Namespace) -> int:
    if args.draft == args.rewrite == "-":
        raise ValueError("only one guard input can use stdin")
    report = check_all(read_text(args.draft), read_text(args.rewrite), args.language)
    emit(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
    return 2 if report.status == "high" else 0


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def eval_prepare(args: argparse.Namespace) -> int:
    official = args.official.read_text(encoding="utf-8").split() if args.official else ()
    outputs = {}
    for pair in args.system:
        name, _, path = pair.partition("=")
        if not name or not path or name in outputs:
            raise ValueError("--system expects one NAME=FILE for each system")
        outputs[name] = read_json(Path(path))
    count = evaluation.prepare(
        args.run, evaluation.load_items(args.items, official), outputs, args.seed, args.size)
    print(f"Wrote {count} blind packets for each of {evaluation.JUDGES} judges.")
    return 0


def eval_report(args: argparse.Namespace) -> int:
    items = evaluation.load_items(args.items)
    verdicts = read_json(args.verdicts) if args.verdicts else {}
    results = evaluation.read_run(args.run, items, verdicts)
    targets = read_json(args.targets) if args.targets else None
    report = {"systems": [], "comparisons": []}
    for result in results:
        row = evaluation.summary(result, items)
        if targets:
            row["targets"] = evaluation.against(row, targets)
        report["systems"].append(row)
    for number, first in enumerate(results):
        for second in results[number + 1:]:
            for language in sorted({i.language for i in items}):
                part = [i for i in items if i.language == language]
                row = evaluation.compare(first, second, part)
                report["comparisons"].append({"language": language, **row})
    write_new(args.output, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    for row in report["systems"]:
        for language, part in row["languages"].items():
            print(f"{row['system']} {language}: quality {part['quality']:.2f}"
                  f" on {part['texts']} texts")
    return 0


def serve(args: argparse.Namespace) -> int:
    engine = None
    if args.server:
        engine = Engine(LlamaServer(args.server, args.timeout), args.samples, args.seed)
    server = make_server(engine, args.port)
    print(f"Listening on http://127.0.0.1:{server.server_port}", file=sys.stderr, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="aucternis")
    commands = parser.add_subparsers(dest="command", required=True)
    audit = commands.add_parser("audit", help="validate a corpus and check split isolation")
    bench = commands.add_parser("bench", help="evaluate a frozen split")
    review = commands.add_parser("blind-review", help="export blinded benchmark packets")
    intake = commands.add_parser("pilot-intake", help="check a private pair-review ledger")
    for command in (audit, bench, review, intake):
        command.add_argument("--manifest", required=True, type=Path)
        command.add_argument("--records", required=True, type=Path)
    bench.add_argument("--split", choices=["train", "validation", "test"], default="test")
    bench.add_argument("--server", help="llama.cpp loopback origin, such as http://127.0.0.1:8080")
    bench.add_argument("--model", help="model identifier reported by the local server")
    bench.add_argument("--revision", help="model artifact revision or immutable identifier")
    bench.add_argument("--runtime", help="inference runtime version and configuration")
    bench.add_argument("--seed", type=int, default=42)
    bench.add_argument("--max-tokens", type=positive, default=192)
    bench.add_argument("--timeout", type=positive, default=180)
    bench.add_argument("--output", required=True, type=Path)
    review.add_argument("--report", required=True, action="append", type=Path)
    review.add_argument("--split", choices=["train", "validation", "test"], default="test")
    review.add_argument("--reviewers", type=positive, default=2)
    review.add_argument("--seed", type=int, default=42)
    review.add_argument("--output", required=True, type=Path, help="new private output directory")
    intake.add_argument("--ledger", required=True, type=Path)
    intake.add_argument("--colab-bundle", type=Path, help="new directory for the Colab upload")
    humanize = commands.add_parser("rewrite", help="rewrite a text with a local model")
    humanize.add_argument("input", help="UTF-8 text or Markdown file, or - for standard input")
    humanize.add_argument("--output", type=Path, help="new file for the result")
    humanize.add_argument("--json", action="store_true", help="include checks and settings")
    compare = commands.add_parser("guard", help="compare the facts of a draft and its rewrite")
    compare.add_argument("draft", help="UTF-8 file with the draft")
    compare.add_argument("rewrite", help="UTF-8 file with the rewrite")
    for command in (humanize, compare):
        command.add_argument("--language", choices=["pt-BR", "en"])
    local = commands.add_parser("serve", help="start the HTTP API on this computer")
    local.add_argument("--port", type=port, default=8765)
    humanize.add_argument("--server", default="http://127.0.0.1:18145", help="llama.cpp origin")
    local.add_argument("--server", help="llama.cpp origin; omit to serve only the guard")
    for command in (humanize, local):
        command.add_argument("--samples", type=positive, default=4)
        command.add_argument("--seed", type=int, default=1)
        command.add_argument("--timeout", type=positive, default=300)
    study = commands.add_parser("eval", help="judge rewrites on eight quality measures")
    steps = study.add_subparsers(dest="step", required=True)
    ready = steps.add_parser("prepare", help="write blind packets for three judges")
    ready.add_argument("--system", required=True, action="append", metavar="NAME=FILE",
                       help="JSON object with one rewrite per item id; repeat for each system")
    ready.add_argument("--official", type=Path, help="SHA-256 hashes of texts to refuse")
    ready.add_argument("--seed", type=int, help="random by default; keep it from the judges")
    ready.add_argument("--size", type=positive, default=10, help="items in each packet")
    shown = steps.add_parser("report", help="join the answers and compare the systems")
    shown.add_argument("--verdicts", type=Path, help="JSON: system, detector, item, true or false")
    shown.add_argument("--targets", type=Path, help="JSON: measure and desired value")
    shown.add_argument("--output", required=True, type=Path, help="new file for the report")
    for command in (ready, shown):
        command.add_argument("--items", required=True, type=Path)
        command.add_argument("--run", required=True, type=Path, help="folder of this evaluation")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    actions = {"rewrite": rewrite, "guard": guard, "serve": serve}
    try:
        if args.command == "eval":
            return {"prepare": eval_prepare, "report": eval_report}[args.step](args)
        if args.command in actions:
            return actions[args.command](args)
        if args.command == "pilot-intake":
            try:
                corpus = load_corpus(args.manifest, args.records)
            except ValueError:
                raise ValueError("private corpus failed schema or split checks") from None
            summary = check_pilot(corpus, args.ledger)
            if args.colab_bundle:
                receipt = export_colab_bundle(corpus, summary, args.colab_bundle)
                summary["colab_corpus_fingerprint"] = receipt.colab_corpus_fingerprint
            print(json.dumps(summary, indent=2))
            return 0
        corpus = load_corpus(args.manifest, args.records)
        if args.command == "audit":
            print(json.dumps(corpus.statistics(), indent=2))
            return 0
        if args.command == "blind-review":
            count = export_packets(
                corpus, args.split, args.report, args.output, args.reviewers, args.seed
            )
            print(f"Wrote {args.reviewers} packets with {count} candidates each.")
            return 0
        metadata = {"editor": "identity"}
        editor = Edit
        if args.server:
            if not all((args.model, args.revision, args.runtime)):
                parser.error("--server requires --model, --revision and --runtime")
            editor = LocalEditor(args.server, args.model, args.max_tokens, args.seed, args.timeout)
            metadata = {
                "editor": "llama.cpp",
                "model": args.model,
                "revision": args.revision,
                "runtime": args.runtime,
                "seed": args.seed,
                "max_tokens": args.max_tokens,
                "temperature": 0,
            }
        report = evaluate(corpus, args.split, editor, metadata)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps(report["overall"], indent=2))
        return 0
    except (OSError, ValueError) as error:
        print(f"aucternis: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
