"""Aucternis command line tools."""

import argparse
import json
import sys
from pathlib import Path

from .benchmark import evaluate
from .corpus import load_corpus
from .editing import Edit, LocalEditor
from .intake import check_pilot, export_colab_bundle
from .review import export_packets


def positive(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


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
    args = parser.parse_args()
    try:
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
