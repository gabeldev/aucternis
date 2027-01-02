"""Local text-only Qwen runtime. Imports GPU dependencies only when needed."""

import hashlib
from dataclasses import asdict

from .community import BASE, REVISION, SEED, Generation, freeze, read, save, stage, summarize


def load():
    import torch
    from transformers import AutoTokenizer, Qwen3_5ForCausalLM, set_seed

    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("a BF16 CUDA device is required")
    set_seed(SEED)
    tokenizer = AutoTokenizer.from_pretrained(BASE, revision=REVISION)
    model, info = Qwen3_5ForCausalLM.from_pretrained(
        BASE,
        revision=REVISION,
        dtype=torch.bfloat16,
        use_safetensors=True,
        output_loading_info=True,
        attn_implementation="eager",
    )
    if info.get("missing_keys") or info.get("mismatched_keys"):
        raise ValueError("incompatible text checkpoint")
    return model.to("cuda"), tokenizer


def prompt(tokenizer, task):
    text = tokenizer.apply_chat_template(
        [{"role": "user", "content": task}],
        tokenize=False,
        enable_thinking=False,
        add_generation_prompt=True,
    )
    return tokenizer.encode(text, add_special_tokens=False)


def instruction(row):
    return (
        "Rewrite naturally in " + row["language"] + ". Preserve every fact, number, name, "
        "attribution and degree of certainty. Return only the rewritten text.\n" + row["draft"]
    )


def example(tokenizer, row):
    if row["split"] != "train":
        raise ValueError("reserved card")
    prefix = prompt(tokenizer, instruction(row))
    target = tokenizer.encode(row["target"], add_special_tokens=False) + [tokenizer.eos_token_id]
    return {"input_ids": prefix + target, "labels": [-100] * len(prefix) + target}


def generator(adapter=None):
    from peft import PeftModel

    model, tokenizer = load()
    if adapter:
        model = PeftModel.from_pretrained(model, str(adapter), local_files_only=True)
    return decoder(model, tokenizer)


def decoder(model, tokenizer, limit=640):
    import torch
    from transformers import GenerationConfig, set_seed

    model.eval()

    @torch.inference_mode()
    def generate(task, seed=None):
        options = {}
        if seed is not None:
            set_seed(seed)
            options = {"temperature": 0.8, "top_p": 0.95}
        ids = torch.tensor([prompt(tokenizer, task)], device=model.device)
        config = GenerationConfig(
            max_new_tokens=limit,
            do_sample=seed is not None,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
            **options,
        )
        out = model.generate(
            input_ids=ids, attention_mask=torch.ones_like(ids), generation_config=config
        )[0, ids.size(1) :].tolist()
        return Generation(
            tokenizer.decode(out, skip_special_tokens=True).strip(),
            len(out),
            tokenizer.eos_token_id in out,
        )

    return generate


def checkpoint(run):
    ready = [p for p in run.glob("checkpoint-*") if (p / "ready.json").exists()]
    return max(ready, key=lambda p: int(p.name.split("-")[-1]), default=None)


def trainer_for(run, rows, model, tokenizer, cpu=False):
    from peft import LoraConfig, get_peft_model
    from transformers import DataCollatorForSeq2Seq, Trainer, TrainerCallback, TrainingArguments

    class MarkComplete(TrainerCallback):
        def on_save(self, args, state, control, **kwargs):
            save(run / f"checkpoint-{state.global_step}" / "ready.json", state.global_step)

    adapter = get_peft_model(
        model,
        LoraConfig(
            task_type="CAUSAL_LM",
            target_modules=["q_proj", "v_proj", "o_proj"],
            r=8,
            lora_alpha=16,
            lora_dropout=0.0,
            revision=REVISION,
        ),
    )
    config = TrainingArguments(
        output_dir=str(run),
        seed=SEED,
        data_seed=SEED,
        use_cpu=cpu,
        bf16=not cpu,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,
        num_train_epochs=1,
        learning_rate=0.0001,
        warmup_steps=2,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        save_strategy="steps",
        save_steps=5,
        report_to="none",
        logging_steps=2,
        optim="adamw_torch",
    )
    return Trainer(
        model=adapter,
        args=config,
        callbacks=[MarkComplete()],
        train_dataset=[example(tokenizer, row) for row in rows],
        data_collator=DataCollatorForSeq2Seq(tokenizer, label_pad_token_id=-100),
    )


def identity(run):
    with (run / "adapter" / "adapter_model.safetensors").open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def train(run, rows):
    if (run / "trained.json").exists():
        raise ValueError("already trained")
    model, tokenizer = load()
    trainer = trainer_for(run, rows, model, tokenizer)
    previous = checkpoint(run)
    result = trainer.train(resume_from_checkpoint=str(previous) if previous else None)
    trainer.model.save_pretrained(run / "adapter", safe_serialization=True)
    save(run / "trained.json", {"adapter": identity(run), "metrics": result.metrics})


def evaluate(run, rows):
    import gc

    import torch

    if read(run / "trained.json")["adapter"] != identity(run):
        raise ValueError("adapter mismatch")
    freeze(run / "evaluation.json", read(run / "trained.json"))
    for name in ("base", "adapter"):
        generate = generator(run / "adapter" if name == "adapter" else None)
        rows = stage(run, name, rows, lambda r, fn=generate: {name: asdict(fn(instruction(r)))})
        del generate
        gc.collect()
        torch.cuda.empty_cache()
    report = summarize(rows)
    save(run / "report.json", report)
    print(report)
