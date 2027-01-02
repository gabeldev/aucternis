# Bilingual distillation pilot

This experiment trains a text-only LoRA adapter. It does not export a
quantized desktop model. Keep all run files on a persistent local volume.

## Provenance

* The draft writer and student are the same
  [Qwen3.5-4B revision](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a).
  Its [license](https://huggingface.co/Qwen/Qwen3.5-4B/blob/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a/LICENSE)
  is Apache-2.0. The local loader uses safetensors and the text model,
  disables thinking in the chat template and loads no remote code.
* The Open engine uses two samples from
  [humanizer 12B](https://huggingface.co/jialinyyzz/humanizer/tree/2e57b6528a4070c33f3e09ca24e3325a84272f68).
  Its [NOTICE](https://huggingface.co/jialinyyzz/humanizer/blob/2e57b6528a4070c33f3e09ca24e3325a84272f68/NOTICE)
  covers code and weights under Apache-2.0 and identifies Gemma 4 12B as
  the parent. The pinned model card, LICENSE and NOTICE state no separate
  output license or distillation prohibition. This does not establish rights
  to every generated passage. Upstream training corpora are not independently
  cleared. Inspect outputs for reproduction and review rights and notices
  separately before any distribution.
* The only prompts for drafts come from project-owned procedural fiction
  in community.py. No external corpus, real subjects or hosted generators
  are used. Seed 731 fixes 240 cards across six genres and ten activities.
  Each card supplies both languages in one split. Before generation 180 cards
  go to training, 20 to development and 40 to test. Do not tune on test.
  The same generator across splits limits claims about generalization.

## Preregistered pilot decision

On the reserved cards, require **both languages** to pass independently.
At least 30 distinct drafts per language must survive draft validation.
The adapter's usable rate must exceed the original 4B by at least five
percentage points and trail the Open 12B by at most five points. Allow
at most 5% damaged, 5% incomplete and 10% copies. A usable answer is complete,
nonblank, different after word normalization and free of guard findings.
These thresholds screen feasibility. They do not establish factual fidelity.
Blindly review changes to ownership, attribution, modality and writing quality
against cards and drafts before any product decision.

All three systems use the same valid unique test drafts, including teacher
fallbacks. The teacher is the two-sample engine, the other two use one greedy
answer each. A kept draft counts as a copy. Teacher incompleteness means no
complete generation, with individual truncations recorded separately.
Report fields are fractions except findings and unknown_types (means per
draft). Damaged means the spelling rule fired. Unknown words can be valid.
The report excludes rejected draft attempts. Inspect attrition by split.
Test rows and outputs remain local.

## Setup

Use Linux, Python 3.11, a single BF16 GPU, a persistent RUN directory and
a current CUDA llama-server build supporting Gemma 4. Confirm compute
authorization and credit before starting. Install the CUDA version of
PyTorch 2.8.0 for the driver. Run from a checkout containing this recipe
and the local engine fixes. To combine the two open changes without
modifying a checkout, use this optional temporary source tree from the
recipe branch with the engine commit available locally.

```bash
src=$(mktemp -d)
git archive 7610710182f10190e0768acfa9355c07d85264de | tar -x -C "$src"
cp src/aucternis/{community,distill,sample}.py "$src/src/aucternis/"
cp tests/test_community.py "$src/tests/"
cd "$src"
```

Use an isolated environment. Record the package freeze, device, driver,
llama-server version and launch arguments locally. No paid service is needed.

```bash
python -m pip install -e . torch==2.8.0 transformers==5.9.0 peft==0.19.1 accelerate==1.13.0 pyspellchecker==0.8.4 pytest==8.4.2
python -m pytest tests/test_community.py
export RUN="$HOME/aucternis-runs/distill-v1"
export GGUF="$HOME/models/humanizer-12b-Q4_K_M.gguf"
hf download jialinyyzz/humanizer humanizer-12b-Q4_K_M.gguf --revision 2e57b6528a4070c33f3e09ca24e3325a84272f68 --local-dir "$HOME/models"
```

## Inspect a small sample first

Use a separate folder. The first 12 training cards (60–71) cover each
genre twice, with one draft per language per card. No development or
test outputs enter this run. Sample mode cannot train or evaluate.

```bash
export SAMPLE="$HOME/aucternis-runs/sample-v1"
python -m aucternis.community drafts --sample --run "$SAMPLE"
```

After drafts finish, start the teacher in another terminal with the
same GGUF path. Stop it after targets finish.

```bash
llama-server -m "$GGUF" --host 127.0.0.1 --port 18145 -ngl 99 -c 4096 -np 1
```

In the original terminal run the remaining stages.

```bash
python -m aucternis.community targets --sample --run "$SAMPLE" --gguf "$GGUF"
python -m aucternis.community filter --sample --run "$SAMPLE"
```

Open sample.html locally to inspect the facts, draft and Open output
for each planned entry, including rejections. A kept output is the original
draft. Inspect accepted pairs for factual drift before expanding the run.
Keep this file local. The text-free sample.json contains decisions, counts
per language and seconds per stage. Draft and target times sum completed
rows including retries, writer initialization and GGUF verification.
They exclude server startup, idle time and work interrupted before a row
was saved. Filter time covers selection and sealing before report rendering.
Rerun the same commands after an interruption. Completed rows and their
timings are retained. Use a fresh directory for the full experiment because
deduplication there also considers the reserved splits.

## Full experiment

```bash
python -m aucternis.community drafts --run "$RUN"
```

Drafts get up to three attempts with temperature 0.8 and top-p 0.95.
Require 40–220 words, requested language, names and digit anchors, a single
paragraph and EOS. Check valid counts before spending more time.
Start the teacher after the draft process exits. In another terminal run
the targets command with the same environment variables and Python environment.
Use an absolute model path. The client checks /props and the GGUF SHA-256.

```bash
llama-server -m "$GGUF" --host 127.0.0.1 --port 18145 -ngl 99 -c 4096 -np 1
```

```bash
python -m aucternis.community targets --run "$RUN" --gguf "$GGUF"
python -m aucternis.community filter --run "$RUN"
```

Stop llama-server before loading the student. Filter rejects copies,
incomplete, skipped, kept or flagged rewrites. It deduplicates normalized
word sequences against drafts, reserved outputs and earlier targets.
Inspect train-only examples and counts for both languages before training.
A clean guard can still miss incorrect prose. Development cards are reserved
for inspection. Evaluation never trains on filtered test targets.

```bash
python -m aucternis.community train --run "$RUN"
python -m aucternis.community evaluate --run "$RUN"
```

One epoch uses BF16, rank 8, alpha 16, query/value/output projections,
AdamW at 0.0001, two warmup steps and eight accumulated single-row batches.
Only target tokens and EOS contribute to loss. Evaluation writes report.json.
Review per-row files under base, adapter and targets.

## Recovery and L4 budget

Repeat the interrupted command with the same RUN, source and dependencies.
Use one writer at a time. Atomic per-row records bind inputs and checksums.
Filter is deterministic. Training resumes from the last completed five-step
checkpoint, or starts over if none exists. A completed adapter is sealed
before evaluation. Do not change run files or load untrusted checkpoints.
For a different recipe use a fresh directory.

For 480 drafts averaging 200 tokens, 1.5 attempts, 960 teacher samples and
160 student evaluations, plan for about 176k student-side generation tokens
and 192k teacher tokens. At assumed 6–20 and 18–40 tokens/s respectively,
generation takes about 3.8–11.1 hours. Allow 0.5–2 more hours for setup
and training on one L4 24 GB. Budget **roughly 4.5–13.5 hours**.
This is a planning range, not measured throughput. Slow fallback kernels,
retries and long answers can exceed it. Re-estimate from the first completed
rows before committing a full allocation.
