# Changelog

## Unreleased

- Add `aucternis rewrite`: local rewriting that keeps the original when no version is safe.
- Add `aucternis guard`: compare numbers, dates, names, quotations, negation, attribution and
  certainty between a draft and its rewrite.
- Discard rewrites full of words that do not exist, a common fault of small quantized models.
- Add `aucternis serve`: the same functions as a local HTTP API.
- Add agreement and verifier scoring against independent human labels.
- Add `aucternis eval`: blind judging on eight quality measures, with detector readings kept apart,
  sealed final sets and paired comparisons for each language.

## 0.1.0

- Add provenance and split auditing for editorial JSONL corpora.
- Add the bilingual smoke dataset and identity and local model evaluation.
- Add a CUDA LoRA/QLoRA SFT entry point and Colab notebook.
