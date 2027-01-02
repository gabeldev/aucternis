# Aucternis

[![CI](https://github.com/gabeldev/aucternis/actions/workflows/ci.yml/badge.svg)](https://github.com/gabeldev/aucternis/actions/workflows/ci.yml) · [Example report](results/smoke-1/identity.json) · [Evaluation protocol](docs/benchmark.md) · [Apache 2.0](LICENSE)

Aucternis rewrites text in **English and Brazilian Portuguese** on your own computer and checks each version against the original. It also evaluates text editors: it checks dataset splits, compares edits against references and prepares blind reviews so readers can judge whether a revision preserves facts and the writer’s voice.

## When should an editor leave a sentence alone?

Consider two examples from the [synthetic test set](data/smoke/records.jsonl).

| Task | Original | Reference |
| --- | --- | --- |
| Edit a lab note | It should be noted that the control sample was not heated, as described in Rivera (2019, p. 7). This limitation limits the scope of the inference. | The control sample was not heated, as Rivera (2019, p. 7) describes. This limits the scope of the inference. |
| Keep a joke intact | We named the dog Tuesday because Monday was already taken. He answered to neither. | Unchanged |

The lab note needs a shorter lead-in while preserving the negation and citation. In the second example, an explanatory rewrite could spoil the joke. Aucternis flags missing phrases and unnecessary changes. Human reviewers assess the effect on meaning and voice.

## Check a rewrite

```console
$ echo "The library opens 12 rooms on Monday and will not charge a fee." > draft.txt
$ echo "The library opens 15 rooms on Monday and charges a fee." > rewrite.txt
$ aucternis guard draft.txt rewrite.txt
```

The report lists numbers, dates, names, quotations, negation, attribution and degree of certainty that differ. It needs no model. The exit code is 2 when a difference is serious. These rules miss many changes of meaning, so read the text before you publish it.

## Rewrite on your computer

Start a local model as described in the [reproduction guide](docs/reproduce.md#local-rewriting), then run:

```sh
aucternis rewrite draft.txt --output rewritten.txt
```

Aucternis asks the model for four versions of each paragraph, discards those with serious differences and keeps the one with the fewest. When none is safe, it returns your paragraph unchanged. Headings, lists, tables and code stay as written. `aucternis serve` offers the same work as an HTTP API that only accepts connections from your computer.

## Run the baseline

You need Python 3.11 or later. The bundled examples run locally on a CPU without an API key or model download.

```sh
git clone https://github.com/gabeldev/aucternis.git
cd aucternis
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then run:

```sh
python -m pip install -e .
aucternis audit --manifest data/smoke/manifest.json --records data/smoke/records.jsonl
aucternis bench --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --output runs/identity.json
```

The audit checks eight records across three splits. The identity baseline copies each of the four test inputs unchanged. Use a fresh output path for each run.

## Read the results

| Field | Expected value | Interpretation |
| --- | ---: | --- |
| `exact_reference` | 2 | Copying matches both keep cases and misses both requested edits. |
| `missing_anchors` | 0 | All seven protected strings survive. |
| `unnecessary_changes` | 0 | Both keep cases remain untouched. |

Open [the full report](results/smoke-1/identity.json) to inspect individual cases. A reference is one acceptable edit. Exact matches alone cannot measure writing quality, and four synthetic cases are too few to estimate real-world performance.

## Evaluate your own editor

| Goal | Resources |
| --- | --- |
| Run a local model with llama.cpp | [Reproduction guide](docs/reproduce.md) |
| Compare runs and interpret metrics | [Benchmark protocol](docs/benchmark.md) |
| Review outputs without model labels | [Editorial rubric](docs/editorial-rubric.md) · [Annotation template](docs/editorial-annotations.csv) |
| Prepare a corpus | [Dataset card](data/smoke/DATASET_CARD.md) · [Intake checks](docs/pilot-intake.md) |
| Train on approved data | [Colab notebook](notebooks/qlora_colab.ipynb) · [Model card](docs/MODEL_CARD.md) |

The repository ships no trained weights. To run the test suite, install the development dependencies with `python -m pip install -e ".[dev]"` and run `python -m pytest -q`.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Citation](CITATION.cff) · [License](LICENSE)
