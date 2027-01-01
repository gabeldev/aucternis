# Contributing

Check open issues and pull requests for related work. Submit a pull request from an isolated branch. Describe how the change was
tested and include reproducible evidence for dataset and model claims.

```sh
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
```

Provide upstream provenance and rights evidence for every external artifact.
Keep unrelated changes and private data out of contributions.

Use synthetic examples in regression tests. Keep completed review forms,
model weights, notebook outputs, access tokens and local paths out of commits.
