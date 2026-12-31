# Task queue

Last reviewed on 2026-12-31.

| ID | Owner | Status | Priority | Dependencies | Branch | Acceptance | Updated |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AUC-101 | Codex | Done | P0 | — | main | Public package, workflow, corpus audit and smoke fixtures | 2026-12-31 |
| [AUC-102](https://github.com/gabeldev/aucternis/issues/1) | Dotti | Ready | P0 | AUC-101 | dotti/corpus-provenance | Review per-source rights and supply an independent PT/EN candidate split with verifiable human edit provenance | 2026-12-31 |
| [AUC-103](https://github.com/gabeldev/aucternis/issues/3) | Dotti | Review | P1 | AUC-101 | dotti/editorial-rubric | Blind rubric covering meaning, facts, voice, grammar and justified intervention in both languages | 2026-12-31 |
| [AUC-104](https://github.com/gabeldev/aucternis/issues/4) | Codex | Done | P0 | AUC-101 | codex/smoke-baseline | Reproduce identity and original ≥8B inference on frozen smoke fixtures | 2026-12-31 |
| [AUC-105](https://github.com/gabeldev/aucternis/issues/5) | Codex | Blocked | P0 | AUC-102, verified Colab GPU | codex/qlora-pilot | Train and resume a small CUDA QLoRA run with sealed test data and measured validation loss | 2026-12-31 |
| [AUC-106](https://github.com/gabeldev/aucternis/issues/2) | Dotti | Pending | P2 | AUC-102, approved external submission | dotti/detector-audit | Report Pangram class error counts and uncertainty by provenance strata and version | 2026-12-31 |

### AUC-102 intake checkpoint (2026-12-31)

The metadata-only source review and candidate allocation are ready for PR
review; source rights, genuine human-edit provenance, privacy and PT-BR
coverage are still blocked. The AUC-102 "Ready" row refers to review work only,
not an approved corpus release. AUC-105 remains blocked; zero records are
admitted for training. See [source review](data/candidates/auc102/SOURCE_REVIEW.md).
