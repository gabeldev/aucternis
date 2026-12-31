# Contributing

Open or claim an issue before starting concurrent work. Read AGENTS.md and
submit a pull request from an isolated branch. Describe how the change was
tested and include reproducible evidence for dataset and model claims.

```sh
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
```

Provide upstream provenance and rights evidence for every external artifact.
Keep unrelated changes and private data out of contributions.
