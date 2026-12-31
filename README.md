# Aucternis

**Preserving the human voice.**

Aucternis is an open research project on neural post-editing for human and
human–AI writing. Its objective is to improve a draft while retaining its
meaning, facts, citations, register and authorial choices. Aucternis-9B is the
first planned trained editor.

## Run the bilingual baseline

Requires Python 3.11 or newer.

```sh
python -m pip install -e ".[dev]"
aucternis audit --manifest data/smoke/manifest.json --records data/smoke/records.jsonl
aucternis bench --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --output runs/identity.json
python -m pytest
```

The smoke suite contains constructed Portuguese and English examples, including
drafts that should be kept as written. See the [dataset card](data/smoke/DATASET_CARD.md).
The benchmark also supports local GGUF models through a loopback llama.cpp server.
See the [reproduction guide](docs/reproduce.md) for the model revision and commands.

## Research and development

- [AucternisCorpus source review](docs/research.md)
- [AucternisBench protocol](docs/benchmark.md) and [first 9B smoke results](EXPERIMENTS.md)
- [Colab training notebook](notebooks/qlora_colab.ipynb)
- [Aucternis-9B model card](docs/MODEL_CARD.md)
- [Project state](PROJECT_STATE.md) and [task queue](TASK_QUEUE.md)

The software and original smoke fixtures are distributed under Apache-2.0.
Future model and data artifacts disclose their own license and upstream terms.
