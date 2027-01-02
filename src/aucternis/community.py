"""Controlled bilingual editing pairs and conservative reference checks."""

import argparse
import hashlib
import json
import random
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

BASE = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
SEED = 731
# Disjoint IDs, event domains, amounts and years, including across languages.
DOMAINS = {
    "train": (0, 256, (("caixas", "boxes"), ("livros", "books"), ("sacos", "bags"))),
    "dev": (1, 24, (("mapas", "maps"),)),
    "test": (2, 48, (("kits", "kits"),)),
}


@dataclass(frozen=True)
class Pair:
    language: str
    draft: str
    target: str
    clauses: tuple[str, str]


def pairs(split: str) -> list[Pair]:
    index, size, nouns = DOMAINS[split]
    rng = random.Random(SEED + index)
    rows = []
    for i in range(size):
        a, b = rng.sample(range(10 + 100 * index, 100 + 100 * index), 2)
        year = 2020 + 10 * index + rng.randrange(10)
        left, right, source = (f"{prefix}{index + 7}{i:03}" for prefix in "ABR")
        for j, lang in enumerate(("pt-BR", "en")):
            noun = nouns[i % len(nouns)][j]
            verb = (
                ("recebeu", "não recebeu", "pode receber", "devolveu"),
                ("received", "did not receive", "may receive", "returned"),
            )[j]
            first = f"{left} {verb[i % 4]} {a} {noun}"
            second = f"{right} {verb[(i // 4) % 4]} {b} {noun}"
            when = ("em", "in")[j] + f" {year}"
            credit = ("segundo", "according to")[j] + f" {source}"
            filler = ("Cabe destacar que", "It is worth noting that")[j]
            join = ("e", "and")[j]
            if index == 2:
                draft = f"{when.capitalize()}, {first}, {credit}. {second}, {credit}, {when}."
            elif (i // 16) % 2:
                draft = f"{credit[0].upper() + credit[1:]}, {first} {when}. "
                draft += f"{credit[0].upper() + credit[1:]}, {second} {when}."
            else:
                draft = f"{filler}, {credit}, {first} {join} {second} {when}."
            target = f"{credit[0].upper() + credit[1:]}, {when}, {first} {join} {second}."
            rows.append(Pair(lang, draft, target, (first, second)))
    return rows


def fingerprint(rows):
    data = json.dumps([asdict(row) for row in rows], sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()


def prompt(tokenizer, row):
    task = (
        "Reescreva de forma concisa. Preserve todos os fatos. Retorne só o texto."
        if row.language == "pt-BR"
        else "Rewrite concisely. Preserve every fact. Return only the text."
    )
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": task + "\n" + row.draft}],
        tokenize=True,
        add_generation_prompt=True,
    )


def example(tokenizer, row):
    prefix = prompt(tokenizer, row)
    answer = tokenizer.encode(row.target, add_special_tokens=False) + [tokenizer.eos_token_id]
    return {"input_ids": prefix + answer, "labels": [-100] * len(prefix) + answer}


def score(row, output, complete):
    """Measure exact forms separately from token and role retention."""

    def tokens(text):
        return re.findall(r"\w+", text.casefold())

    actual = tokens(output)
    expected = tokens(row.target)

    def anchors(words):
        return Counter(w for w in words if any(c.isdigit() for c in w))

    clauses = all(
        any(actual[i : i + len(part)] == part for i in range(len(actual)))
        for part in map(tokens, row.clauses)
    )
    return {
        "incomplete": not complete,
        "copy": actual == tokens(row.draft),
        "anchor_match": anchors(actual) == anchors(expected),
        "both_clauses": clauses,
        "exact_complete": complete and actual == expected,
    }


FROZEN = {
    "train": "9f825fcea3977c8b5cde467460174bd9f8459251e87be44fb1018f54b9d97c46",
    "dev": "cf3882b6d2388fea47878db401aaf49eae407b21151e5614e90378315da79ebe",
    "test": "ade11abc1847127d37fd10c6799b6f6ea0d33c33f68fe9d5ff8c71dac59d25e6",
}


def manifest():
    hashes = {s: fingerprint(pairs(s)) for s in DOMAINS}
    if hashes != FROZEN:
        raise ValueError("synthetic split fingerprint mismatch")
    return {
        "base": BASE,
        "revision": REVISION,
        "seed": SEED,
        "splits": hashes,
        "recipe": hashlib.sha256(Path(__file__).read_text(encoding="utf8").encode()).hexdigest(),
    }


def train(model, tokenizer, directory):
    from peft import LoraConfig, get_peft_model
    from transformers import DataCollatorForSeq2Seq, Trainer, TrainingArguments

    adapter = get_peft_model(
        model,
        LoraConfig(
            task_type="CAUSAL_LM",
            target_modules=["q_proj", "v_proj"],
            r=8,
            lora_alpha=16,
            lora_dropout=0.0,
            revision=REVISION,
        ),
    )
    config = TrainingArguments(
        output_dir=str(directory),
        seed=SEED,
        data_seed=SEED,
        bf16=True,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=4,
        num_train_epochs=1,
        learning_rate=0.0001,
        warmup_steps=3,
        save_strategy="no",
        report_to="none",
        logging_steps=4,
        optim="adamw_torch",
        full_determinism=True,
    )
    trainer = Trainer(
        model=adapter,
        args=config,
        train_dataset=[example(tokenizer, row) for row in pairs("train")],
        data_collator=DataCollatorForSeq2Seq(tokenizer, label_pad_token_id=-100),
    )
    result = trainer.train()
    adapter.save_pretrained(directory / "adapter", safe_serialization=True)
    return result.metrics


def evaluate(model, tokenizer, rows):
    import torch
    from transformers import GenerationConfig

    config = GenerationConfig(
        max_new_tokens=96,
        do_sample=False,
        num_beams=1,
        pad_token_id=tokenizer.pad_token_id,
        eos_token_id=tokenizer.eos_token_id,
    )
    model.eval()
    totals = {"pt-BR": Counter(), "en": Counter()}
    details = []
    with torch.inference_mode():
        for row in rows:
            ids = torch.tensor([prompt(tokenizer, row)], device=model.device)
            sequence = model.generate(
                input_ids=ids, attention_mask=torch.ones_like(ids), generation_config=config
            )[0, ids.size(1) :].tolist()
            output = tokenizer.decode(sequence, skip_special_tokens=True)
            flags = score(row, output, tokenizer.eos_token_id in sequence)
            counts = totals[row.language]
            counts["n"] += 1
            counts.update(flags)
            details.append({"draft": row.draft, "output": output, **flags})
    return {"counts": totals, "rows": details}


def save(path, data):
    with path.open("x", encoding="utf8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["audit", "train", "dev", "test"])
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    info = manifest()
    if args.action == "audit":
        print(json.dumps(info, indent=2))
        return
    run = args.run
    if run is None:
        parser.error("--run is required")
    if args.action != "train":
        if json.loads((run / "manifest.json").read_text()) != info:
            parser.error("recipe or data mismatch")
        if (run / f"{args.action}.json").exists():
            parser.error("report already exists")

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, enable_full_determinism

    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        parser.error("a BF16 CUDA GPU is required")
    enable_full_determinism(SEED)
    if args.action == "train":
        run.mkdir(parents=True, exist_ok=False)
        save(run / "manifest.json", info)
    tokenizer = AutoTokenizer.from_pretrained(BASE, revision=REVISION)
    model = AutoModelForCausalLM.from_pretrained(
        BASE,
        revision=REVISION,
        dtype=torch.bfloat16,
        use_safetensors=True,
        attn_implementation="eager",
    ).to("cuda")
    if args.action == "train":
        save(run / "training.json", train(model, tokenizer, run))
    else:
        from peft import PeftModel

        rows = pairs(args.action)
        baseline = evaluate(model, tokenizer, rows)
        adapted = PeftModel.from_pretrained(model, str(run / "adapter"), local_files_only=True)
        result = evaluate(adapted, tokenizer, rows)
        save(run / f"{args.action}.json", {"base": baseline, "adapter": result})
        print(json.dumps([baseline["counts"], result["counts"]], indent=2))


if __name__ == "__main__":
    main()
