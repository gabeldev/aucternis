# Task queue

Last reviewed on 2027-01-01 UTC.

| ID | Owner | Status | Priority | Dependencies | Branch | Acceptance | Updated |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AUC-101 | Codex | Done | P0 | — | main | Public package, workflow, corpus audit and smoke fixtures | 2026-12-31 |
| [AUC-102](https://github.com/gabeldev/aucternis/issues/1) | Dotti | Private pilot corpus approved | P0 | AUC-101 | dotti/ptbr-technical-revisions | Review per-source rights and supply an independent PT/EN candidate split with verifiable human edit provenance | 2027-01-01 |
| [AUC-103](https://github.com/gabeldev/aucternis/issues/3) | Dotti | Done | P1 | AUC-101 | dotti/editorial-rubric | Blind rubric covering meaning, facts, voice, grammar and justified intervention in both languages | 2026-12-31 |
| [AUC-104](https://github.com/gabeldev/aucternis/issues/4) | Codex | Done | P0 | AUC-101 | codex/smoke-baseline | Reproduce identity and original ≥8B inference on frozen smoke fixtures | 2026-12-31 |
| [AUC-105](https://github.com/gabeldev/aucternis/issues/5) | Codex | Done | P0 | AUC-102 | codex/qlora-resume-results | Train and resume a small CUDA QLoRA run with sealed test data and measured validation loss | 2027-01-01 |
| [AUC-106](https://github.com/gabeldev/aucternis/issues/2) | Dotti | Pending | P2 | AUC-102, approved external submission | dotti/detector-audit | Report Pangram class error counts and uncertainty by provenance strata and version | 2026-12-31 |
| [AUC-107](https://github.com/gabeldev/aucternis/issues/9) | Codex | Done | P1 | AUC-103 | codex/blind-review-packets | Export randomized blind packets and a private key from matching smoke runs | 2026-12-31 |
| [AUC-108](https://github.com/gabeldev/aucternis/issues/11) | Codex | Done | P0 | AUC-101 | codex/pilot-intake | Check per-pair admission, corpus fingerprint and split coverage before the Colab pilot | 2026-12-31 |
| [AUC-109](https://github.com/gabeldev/aucternis/issues/13) | Codex | Done | P0 | AUC-108 | codex/colab-training-bundle | Export and verify a Colab training bundle without test records or the ledger | 2026-12-31 |
| [AUC-110](https://github.com/gabeldev/aucternis/issues/16) | Codex | Done | P0 | AUC-102 source inventory | codex/independent-source-families | Verify and document independent bilingual candidate families and outstanding admission evidence | 2026-12-31 |
| [AUC-111](https://github.com/gabeldev/aucternis/issues/25) | Codex and Dotti | Done | P0 | AUC-105 | codex/expanded-sealed-eval | Expand the sealed sample and repeat the fixed checkpoint comparison on Colab | 2027-01-01 |

### [AUC-112](https://github.com/gabeldev/aucternis/issues/27) — Done

Codex and Dotti, codex/bilingual-resume, 2027-01-01. Expanded bilingual
training, restored checkpoint 16 and measured all three frozen conditions.

### AUC-102 intake checkpoint (2026-12-31)

The metadata-only source review and candidate allocation have been merged.
Source rights, genuine human-edit provenance, privacy and PT-BR coverage
remain open under AUC-102. Zero records are approved for AUC-105.
See the [source review](data/candidates/auc102/SOURCE_REVIEW.md).

### AUC-102 follow-up

Three genuine historical English revision candidates were verified in one
author/source family; no PT-BR revision is fully cleared. Controls are
provisional, with zero allocated records. See the
[follow-up status](data/candidates/auc102/followup/INTAKE_STATUS.md).

### AUC-102 technical PT-BR intake (2027-01-01 UTC)

Eleven genuine revision candidates across three candidate source families
with text rights support. All unassigned; final bilingual coverage, source
isolation and permission decisions still require independent intake review.
See [technical-source status](data/candidates/auc102/technical/INTAKE_STATUS.md).

### AUC-105 private feasibility release (2027-01-01 UTC)

The reviewed technical corpus has 9 training, 4 validation and 2 sealed
test pairs. Every split has both languages. Local intake and CPU preflight
passed. The pinned Qwen3.5-9B tokenizer checked all 13 exported examples,
with a maximum of 305 tokens against the 512-token pilot context. The Colab
CPU preflight and the 12-step L4 run completed. See
[observed results](results/qlora-pilot-1/README.md).

### [AUC-113](https://github.com/gabeldev/aucternis/issues/29) — Pilot complete

Codex and Dotti, codex/prose-revisions, 2027-01-01. Private prose continuation
and six generated controls. Broader provenance work remains under AUC-102.

AUC-106 rough-draft panel complete on codex/prose-transfer. Dotti retains
the broader independent detector audit. See the aggregate controls report.

[AUC-114](https://github.com/gabeldev/aucternis/issues/32) completed on
codex/revision-briefs with [blind fidelity review](docs/revision-briefs.md).

[AUC-115](https://github.com/gabeldev/aucternis/issues/34) completed the
[first 100-case panel](docs/adapter-panel.md) on codex/adapter-100.
The 95/100 target remains open.

AUC-115 paired diagnostics completed on codex/paired-diagnostics.
Check legacy overlap for the two literary additions. Keep the 12
development cases separate from future confirmation.

AUC-115 completed a second 100-case panel on codex/new-panel. The next
development work needs substantial fact-preserving revisions in both languages.

AUC-115 historical alignment on codex/long-form added a reviewed English
pair. Long Brazilian and contemporary bilingual revisions remain scarce.

AUC-115 on codex/contemporary-prose verified a Brazilian argument excerpt.
Measure changes on the exact aligned span before counting substantial edits.

## Issue #34 paired development

See docs/historical-alignment.md for the frozen 42 vs 54 training inputs. CPU preflight passed. Compare both on development only. The 95 of 100 goal remains open.

Paired L4 runs completed at b8c3076. Fresh development produced 6 vs 4 faithful lexical edits and 0 vs 0 qualifying out of 12. See docs/historical-alignment.md. No active GPU. Seek contemporary structural revisions and protect attribution and modality. Keep confirmation separate.

## Contiguous revisions on issue #34

The private 44-pair candidate passed CPU preflight with two English additions. See docs/historical-alignment.md. Seek Brazilian revisions with unchanged scope and attribution. No new panel result.

## Issue #34 bilingual guide additions

Use the 46-pair candidate in docs/historical-alignment.md for future development. The 42-pair model-draft sidecar is incompatible and must not be silently reused. Preserve the 15 sealed cases. New independent confirmation remains outstanding.

## Issue #34 structural comparison

The 46-pair L4 run finished and disconnected. Both models qualified only on the same already-high source among 24 development cases. See docs/adapter-panel.md. No new confirmation. Keep all 24 cases out of training and future panels.
