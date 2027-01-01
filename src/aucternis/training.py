"""CUDA LoRA/QLoRA SFT with pinned inputs and checkpoint-only resume."""

import argparse
import json
import re
import sys
from importlib.metadata import version
from pathlib import Path

from .cli import positive
from .corpus import Corpus, Record, load_corpus
from .drafts import augment
from .editing import messages
from .intake import verify_colab_bundle
from .supervision import publication_messages, tokenized_example, verify_labels


def last_complete_checkpoint(output: Path) -> Path | None:
    completed = []
    for path in output.glob("checkpoint-*"):
        match = re.fullmatch(r"checkpoint-(\d+)", path.name)
        if match and (path / ".saved").is_file():
            completed.append((int(match.group(1)), path))
    return max(completed)[1] if completed else None


def training_rows(
    corpus: Corpus, *, require_test: bool = True, publication: bool = False
) -> tuple[list[dict], list[dict]]:
    splits: dict[str, list[dict]] = {"train": [], "validation": []}
    for record in corpus.records:
        if record.split not in splits:
            continue
        source = corpus.manifest.sources[record.source_id]
        if not source.research_training_approved or record.reference_provenance != "human":
            raise ValueError(f"{record.id}: training and validation require approved human targets")
        example = to_example(record)
        if publication:
            example["prompt"] = publication_messages(record.original, record.language)
        splits[record.split].append(example)
    if any(not rows for rows in splits.values()):
        raise ValueError("training requires nonempty train and validation splits")
    if require_test and not any(
        record.split == "test" for record in corpus.records
    ):
        raise ValueError("training requires a sealed test split or a verified Colab bundle")
    return splits["train"], splits["validation"]


def to_example(record: Record) -> dict:
    return {
        "prompt": messages(record.original),
        "completion": [{"role": "assistant", "content": record.reference}],
        "chat_template_kwargs": {"enable_thinking": False},
    }


def expansion_metadata(previous: dict, current: dict, parent: str) -> dict:
    """Allow a deliberate transition between two distinct reviewed bundles."""
    if not re.fullmatch(r"[0-9a-f]{64}", parent) or previous["corpus_fingerprint"] != parent:
        raise ValueError("unexpected parent corpus")
    for record in (previous, current):
        receipt = record.get("intake_receipt")
        if not receipt or receipt["colab_corpus_fingerprint"] != record["corpus_fingerprint"]:
            raise ValueError("expansion requires two matching Colab receipts")
    if current["corpus_fingerprint"] == parent:
        raise ValueError("use ordinary extension for unchanged data")
    return {"parent_corpus": parent, "restart_data_iterator": True}


def run(args: argparse.Namespace) -> None:
    if args.expand_from_corpus and not args.extend_from:
        raise ValueError("--expand-from-corpus requires --extend-from")
    corpus = load_corpus(args.manifest, args.records)
    receipt = None
    if args.intake_receipt:
        receipt = verify_colab_bundle(corpus, args.fingerprint, args.intake_receipt)
    elif corpus.fingerprint != args.fingerprint:
        raise ValueError("corpus fingerprint differs from the frozen input")
    if re.fullmatch(r"[0-9a-f]{40}", args.revision) is None:
        raise ValueError("--revision must be a full Hugging Face commit SHA")
    if args.code_revision and re.fullmatch(r"[0-9a-f]{40}", args.code_revision) is None:
        raise ValueError("--code-revision must be a full project commit SHA")
    publication = args.supervision != "copyedit"
    train, validation = training_rows(
        corpus, require_test=receipt is None, publication=publication
    )
    extra = {}
    if args.drafts is not None or args.drafts_sha256 is not None:
        if not (args.drafts and args.drafts_sha256 and receipt and publication):
            raise ValueError("drafts require digest, verified bundle and publication prompts")
        derived = augment(corpus, args.drafts, args.drafts_sha256)
        train.extend(derived)
        extra = {"model_drafts": len(derived), "drafts_sha256": args.drafts_sha256}
    stats = {**extra, "training": len(train), "validation": len(validation), **corpus.statistics()}
    if publication:
        stats["supervision"] = args.supervision
    if receipt:
        stats["original_corpus_fingerprint"] = receipt.original_corpus_fingerprint
    print(json.dumps(stats))
    if args.preflight:
        return

    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        TrainerCallback,
        set_seed,
    )
    from trl import SFTConfig, SFTTrainer

    class CheckpointCompletion(TrainerCallback):
        def on_save(self, args, state, control, **kwargs):
            checkpoint = Path(args.output_dir) / f"checkpoint-{state.global_step}"
            (checkpoint / ".saved").touch()

    if not torch.cuda.is_available():
        raise ValueError("this training entry point requires a CUDA runtime")
    free, capacity = torch.cuda.mem_get_info()
    gpu = torch.cuda.get_device_name()
    print(json.dumps({"gpu": gpu, "free_bytes": free, "total_bytes": capacity}))
    bf16 = torch.cuda.is_bf16_supported(including_emulation=False)
    dtype = torch.bfloat16 if bf16 else torch.float16
    run_record = {
        **extra,
        "corpus_fingerprint": corpus.fingerprint,
        "model": args.model,
        "revision": args.revision,
        "code_revision": args.code_revision,
        "method": args.method,
        "seed": args.seed,
        "rank": args.rank,
        "learning_rate": args.learning_rate,
        "max_length": args.max_length,
        "max_steps": args.max_steps,
        "accumulation": args.accumulation,
        "save_steps": args.save_steps,
        "dtype": str(dtype),
        "software": {
            name: version(name) for name in (
                "aucternis", "torch", "transformers", "trl", "peft", "bitsandbytes",
                "accelerate", "datasets", "jinja2",
            )
        },
    }
    if publication:
        run_record["supervision"] = args.supervision
    if receipt:
        run_record["intake_receipt"] = receipt.model_dump()
    metadata = args.output / "run.json"
    checkpoint = None
    if args.extend_from:
        checkpoint = args.extend_from.resolve()
        if checkpoint.parent == args.output.resolve():
            raise ValueError("an extension requires a separate output directory")
        previous = json.loads((checkpoint.parent / "run.json").read_text("utf-8"))
        state_path = checkpoint / "trainer_state.json"
        step = json.loads(state_path.read_text("utf-8"))["global_step"]
        if (
            checkpoint.name != f"checkpoint-{step}"
            or step != previous["max_steps"]
            or not all((checkpoint / name).is_file() for name in (
                ".saved", "optimizer.pt", "scheduler.pt", "rng_state.pth",
            ))
        ):
            raise ValueError("an extension requires a complete terminal training checkpoint")
        if args.max_steps <= step or (args.max_steps - step) % args.save_steps:
            raise ValueError("extend by one or more full checkpoint intervals")
        original_config = {key: value for key, value in previous.items()
                           if key not in {"max_steps", "code_revision", "extension"}}
        current_config = {key: value for key, value in run_record.items()
                          if key not in {"max_steps", "code_revision"}}
        transition = {}
        if args.expand_from_corpus:
            transition = expansion_metadata(previous, run_record, args.expand_from_corpus)
            for field in ("corpus_fingerprint", "intake_receipt"):
                original_config.pop(field)
                current_config.pop(field)
        if original_config != current_config:
            raise ValueError("extension requires the same training inputs, software and precision")
        run_record["extension"] = {
            **transition,
            "source_code_revision": previous["code_revision"],
            "checkpoint_step": step,
            "scheduler": "restored state with extended total step count",
        }
    if args.resume:
        if not metadata.is_file():
            raise ValueError("resume requires existing run metadata")
        saved_config = json.loads(metadata.read_text("utf-8"))
        extension = saved_config.pop("extension", None)
        if saved_config != run_record:
            raise ValueError("resume requires identical run inputs, software and precision")
        if extension is not None:
            run_record["extension"] = extension
        checkpoint = last_complete_checkpoint(args.output)
        if checkpoint is None:
            raise ValueError("no complete checkpoint found in the run directory")
    else:
        args.output.mkdir(parents=True, exist_ok=True)
        if any(args.output.iterdir()):
            raise ValueError("fresh runs require an empty output directory")
        with metadata.open("x", encoding="utf-8") as handle:
            json.dump(run_record, handle, indent=2)
    print(json.dumps(run_record))

    set_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    if publication:
        train = [
            tokenized_example(
                tokenizer, row, focus=args.supervision == "focused", max_length=args.max_length
            )
            for row in train
        ]
        validation = [
            tokenized_example(tokenizer, row, focus=False, max_length=args.max_length)
            for row in validation
        ]
    for example in ([] if publication else train + validation):
        prompt = tokenizer.apply_chat_template(
            example["prompt"],
            tokenize=True,
            add_generation_prompt=True,
            return_dict=False,
            **example["chat_template_kwargs"],
        )
        token_ids = tokenizer.apply_chat_template(
            example["prompt"] + example["completion"],
            tokenize=True,
            add_generation_prompt=False,
            return_dict=False,
            **example["chat_template_kwargs"],
        )
        if token_ids[:len(prompt)] != prompt or len(token_ids) <= len(prompt):
            raise ValueError("chat template does not yield a valid completion after the prompt")
        if len(token_ids) > args.max_length:
            raise ValueError("an example exceeds --max-length. Segment it or increase context.")
    quantization = None
    if args.method == "qlora":
        quantization = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=dtype,
        )
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        revision=args.revision,
        dtype=dtype,
        quantization_config=quantization,
        device_map={"": 0},
    )
    model.config.use_cache = False
    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=Dataset.from_list(train),
        eval_dataset=Dataset.from_list(validation),
        callbacks=[CheckpointCompletion()],
        peft_config=LoraConfig(
            r=args.rank,
            lora_alpha=2 * args.rank,
            lora_dropout=0.05,
            target_modules="all-linear",
            task_type="CAUSAL_LM",
        ),
        args=SFTConfig(
            output_dir=str(args.output),
            max_length=args.max_length,
            max_steps=args.max_steps,
            ignore_data_skip=bool(args.expand_from_corpus),
            per_device_train_batch_size=1,
            per_device_eval_batch_size=1,
            gradient_accumulation_steps=args.accumulation,
            gradient_checkpointing=True,
            gradient_checkpointing_kwargs={"use_reentrant": False},
            learning_rate=args.learning_rate,
            completion_only_loss=True,
            bf16=bf16,
            fp16=not bf16,
            seed=args.seed,
            data_seed=args.seed,
            save_steps=args.save_steps,
            save_total_limit=2,
            logging_steps=1,
            report_to="none",
        ),
    )
    coverage = {}
    if publication:
        coverage = {
            "train_labels": verify_labels(train, trainer.train_dataset),
            "validation_labels": verify_labels(validation, trainer.eval_dataset),
        }
        print(json.dumps(coverage))
    torch.cuda.reset_peak_memory_stats()
    result = trainer.train(resume_from_checkpoint=str(checkpoint) if checkpoint else None)
    validation_metrics = trainer.evaluate()
    trainer.save_model(str(args.output / "adapter"))
    metrics = {
        **coverage,
        "gpu": gpu,
        "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
        "peak_reserved_bytes": torch.cuda.max_memory_reserved(),
        "train": result.metrics,
        "validation": validation_metrics,
    }
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", "utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drafts", type=Path)
    parser.add_argument("--drafts-sha256")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--fingerprint", required=True)
    parser.add_argument("--intake-receipt", type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--code-revision")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--method", choices=["lora", "qlora"], default="qlora")
    parser.add_argument("--max-steps", type=positive, default=12)
    parser.add_argument("--save-steps", type=positive, default=4)
    parser.add_argument("--accumulation", type=positive, default=4)
    parser.add_argument("--max-length", type=positive, default=512)
    parser.add_argument("--rank", type=positive, default=8)
    parser.add_argument("--learning-rate", type=float, default=0.0001)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--supervision", choices=("copyedit", "publication", "focused"), default="copyedit",
        help="Publication uses a bilingual brief. Focused also masks most unchanged targets.",
    )
    parser.add_argument("--expand-from-corpus", metavar="PARENT_COLAB_SHA256")
    continuation = parser.add_mutually_exclusive_group()
    continuation.add_argument("--resume", action="store_true")
    continuation.add_argument("--extend-from", type=Path, metavar="CHECKPOINT")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    try:
        run(args)
    except (OSError, ValueError) as error:
        print(f"aucternis training: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
