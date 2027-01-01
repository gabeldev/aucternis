# Aucternis

[![CI](https://github.com/gabeldev/aucternis/actions/workflows/ci.yml/badge.svg)](https://github.com/gabeldev/aucternis/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-3974a5)

**Evaluate whether a text editor improves writing while preserving facts and voice.**

Aucternis is a Python toolkit for Brazilian Portuguese and English. It checks
dataset splits, benchmarks edits against references and prepares blind review
packets. The included examples run locally without a model, API key or GPU.

## Try it locally

With Python 3.11 or newer in an activated virtual environment, run these
commands from the repository root.

```sh
python -m pip install -e .
aucternis audit --manifest data/smoke/manifest.json --records data/smoke/records.jsonl
aucternis bench --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --output runs/identity.json
```

The audit checks eight synthetic records. The benchmark copies four held-out
inputs unchanged to establish a baseline. Open the [example report](results/smoke-1/identity.json)
to inspect per-case outputs. Choose a new output path for each run.

## What should a good edit preserve?

The following [synthetic example](data/smoke/records.jsonl) illustrates why a
shorter sentence still needs a factual check.

| | Brazilian Portuguese |
| --- | --- |
| Draft | É importante salientar que, no total, foram coletadas um total de 42 amostras no pátio norte. O resultado não permite inferir a origem do vazamento. |
| Reference | Foram coletadas 42 amostras no pátio norte. O resultado não permite inferir a origem do vazamento. |

The reference removes repetition while retaining the sample count, location
and limit on what can be inferred. A reviewer still needs to check meaning
in context. Some examples call for leaving the draft untouched.

## Choose a workflow

| Goal | Start here |
| --- | --- |
| Run a local model with llama.cpp | [Reproduction guide](docs/reproduce.md) |
| Understand metrics and compare runs | [Benchmark protocol](docs/benchmark.md) |
| Review edits without model labels | [Rubric](docs/editorial-rubric.md) · [Blank CSV](docs/editorial-annotations.csv) |
| Prepare a corpus for training | [Dataset schema](data/smoke/DATASET_CARD.md) · [Intake checks](docs/pilot-intake.md) |
| Train with your own approved data | [Colab notebook](notebooks/qlora_colab.ipynb) · [Model scope](docs/MODEL_CARD.md) |

The four test cases exercise the software. They are too few to estimate
quality on real-world text. This repository distributes no trained weights.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Citation](CITATION.cff) · [Apache 2.0](LICENSE)
