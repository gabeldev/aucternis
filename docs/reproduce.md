# Reproduce the baseline and training preflight

Install the core package with `python -m pip install -e .`. All commands below
run from the repository root. The filenames under `runs/` must be new.

```sh
aucternis bench --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --output runs/identity.json
```

## Local rewriting

`aucternis rewrite` talks to a [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13876)
server on your computer. The prompt belongs to
[jialinyyzz/humanizer](https://huggingface.co/jialinyyzz/humanizer), a 12B model under
Apache 2.0. Read its model card before use: it describes the training data, some of which
restricts commercial use.

```sh
hf download jialinyyzz/humanizer humanizer-12b-Q4_K_M.gguf --local-dir .cache/models
llama-server -m .cache/models/humanizer-12b-Q4_K_M.gguf --host 127.0.0.1 --port 18145 -c 4096 -np 1
aucternis rewrite draft.txt --output rewritten.txt
```

The file has 7.6 GB and used 8.4 GB of GPU memory in our test. With less memory, llama.cpp
keeps part of the model in RAM and runs slower. Avoid the smaller files for Portuguese. On 12
Portuguese drafts with two samples each, the 3-bit file damaged many words in 22 of 24 outputs
and the 4-bit file in 1 of 24. Aucternis discards such outputs, so the smaller file mostly
returns your text unchanged.

### HTTP API

`aucternis serve --server http://127.0.0.1:18145` listens on port 8765 of your computer only.
Choose another with `--port` if that one is in use.
Without `--server` it offers the comparison and no rewriting.

| Request | JSON body |
| --- | --- |
| `GET /health` | |
| `POST /v1/guard` | `draft`, `output`, optional `language` |
| `POST /v1/rewrite` | `text`, optional `language` |

`language` is `pt-BR` or `en`. The answer of `/v1/rewrite` holds the text, one status per
passage and the differences found. The statuses are `rewritten`, `review` (differences for you
to check), `kept` (no safe version) and `skipped` (not prose).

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
