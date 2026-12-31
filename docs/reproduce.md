# Reproduce the baseline and training preflight

Install the core package with `python -m pip install -e .`. All commands below
run from the repository root. The filenames under `runs/` must be new.

```sh
aucternis bench --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --output runs/identity.json
```

## Local neural baseline

Use the [llama.cpp b13876 release](https://github.com/ggml-org/llama.cpp/releases/tag/b13876)
for the corresponding platform. Obtain the pinned 5.68 GB GGUF from Hugging Face.
The CPU path avoids dependence on the available VRAM.

```sh
hf download unsloth/Qwen3.5-9B-GGUF Qwen3.5-9B-Q4_K_M.gguf --revision 3885219b6810b007914f3a7950a8d1b469d598a5 --local-dir .cache/models
llama-server -m .cache/models/Qwen3.5-9B-Q4_K_M.gguf --host 127.0.0.1 --port 18145 -c 1024 -np 1 -t 8 -ngl 0 --alias qwen35-9b-q4
```

After the server is ready, run the benchmark from a second terminal.

```sh
aucternis bench --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --server http://127.0.0.1:18145 --model qwen35-9b-q4 --revision 3885219b6810b007914f3a7950a8d1b469d598a5 --runtime "llama.cpp b13876 CPU Q4_K_M, 8 threads, context 1024" --output runs/qwen35-9b.json
```

## Train with a reviewed corpus

Create a manifest on the smoke schema with source-level evidence, pinned
revisions, review flags, and separate records for train, validation and test.
Use pseudonymous author keys and stable source and document groups. Freeze the
manifest and records together and record the fingerprint from `aucternis audit`.
Complete the [per-pair intake check and Colab bundle export](pilot-intake.md)
locally before opening the training runtime. Upload only the exported bundle.
Keep test texts sealed from model selection and training. Store checkpoints in
Drive using [the notebook](../notebooks/qlora_colab.ipynb).

Run `python -m aucternis.training --help` for the CLI. Preflight checks data,
training eligibility, and the frozen fingerprint without downloading weights.
The CUDA pilot then records its dependencies and writes resumable checkpoints.
Use `--resume` with the original run options on a compatible runtime. Run
identity and the unchanged base before interpreting adapter performance.
