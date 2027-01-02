# Controlled bilingual editing pilot

This recipe builds a LoRA adapter for a small instruction model. It is a
standalone experiment. The chat template differs from the local rewrite
engine's completion prompt. Do not load this adapter into a different base.

## Inputs and rights

* Base and tokenizer come from [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306).
  The pinned [license](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/LICENSE)
  is Apache-2.0. The loader uses safetensors and the built-in Qwen2 implementation.
  Upstream pretraining provenance has not been independently audited. Review
  upstream notices and redistribution terms before sharing any artifact.
* The only supervision comes from the project's Apache-2.0 rule generator
  in [community.py](../src/aucternis/community.py). It samples fictional
  identifiers, dates and amounts, builds two event clauses and applies
  deterministic edits to remove filler or consolidate attribution. No
  people, external corpora, model responses or service calls supply pairs.
  The generator accepts no dataset path. Rows are constructed in memory.
* Seed 731 reserves 512 training pairs, 48 development pairs and 96 test
  pairs, half in each language. Translations stay together. IDs, years,
  quantities and object vocabularies are separated across splits. Test uses
  a different sentence plan. SHA-256 checks reject split drift. The grammar
  is shared and public, so this is a diagnostic, not a blind benchmark.

## Run

Use an isolated Python 3.11 environment and a single BF16 CUDA GPU
(16 GB suggested). From the repository root, install the CUDA build of
PyTorch 2.8.0 for your driver, then run these commands in the new environment.
Keep this environment separate from the optional train extra.

```sh
python -m pip install -e . torch==2.8.0 transformers==4.57.3 peft==0.18.0 accelerate==1.12.0 numpy==2.2.6
python -m aucternis.community audit
```

Audit checks the split fingerprints offline. Before reserving compute,
confirm the budget, available credit, base terms and permission to run.
Use a new local directory. Keep it outside public artifacts.

```sh
python -m aucternis.community train --run runs/community-v1
python -m aucternis.community dev --run runs/community-v1
```

One epoch uses rank 8 on query and value projections, alpha 16, no dropout,
AdamW at 0.0001 with three warmup steps, batch 4 accumulated four times
and 32 updates. Only answer tokens and EOS contribute to the loss.
Keep the manifest, package freeze, device and driver details with the run.
Deterministic settings cannot guarantee identical results across hardware.

Freeze the recipe and adapter before this last command. Do not tune on test.

```sh
python -m aucternis.community test --run runs/community-v1
```

Each evaluation compares base and adapter with greedy decoding and a
96-token cap. Inspect the local JSON rows alongside counts by language.
All denominators include copies and unfinished generations. Anchor match
checks the multiset of digit-bearing tokens. Both clauses checks contiguous
subject, verb, quantity and object sequences. Exact complete requires EOS
and the reference token sequence ignoring case and punctuation. A valid
paraphrase can fail these checks. Extra claims can pass the first two.
Review attribution, polarity, uncertainty and fluency independently.

## Planning estimate

Budget roughly 0.25–1 GPU-hour for the pilot including both evaluations.
At an assumed 100–500 training tokens/s, about 71k tokens take 2–12 minutes.
At 12–50 generated tokens/s, 288 generations of up to 96 tokens take
up to 9–39 minutes, plus setup. These are assumptions, not measurements.
Multiply GPU-hours by the provider's hourly price. Downloads and cold starts
can add time. No provider account or paid API is required by the scripts.
