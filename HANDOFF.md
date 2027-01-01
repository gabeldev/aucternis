# Handoff

Fetch the GitHub repository and check TASK_QUEUE.md before taking a task. The
corpus provenance and blind rubric tasks were authorized for Dotti without
GPU use and can proceed in separate branches. Review prior experiments
privately during the corpus audit to avoid repeating a training setup.
See AGENT_SYNC.md for task claims.

## AUC-102 candidate intake

The [source review](data/candidates/auc102/SOURCE_REVIEW.md) is metadata-only.
Run `PYTHONPATH=src python data/candidates/auc102/check_candidate.py` to verify
its deliberately closed gates. Collect rights-cleared genuine bilingual edit
pairs and independently review source, author, document and locale separation
before constructing any training release. Private candidate test locators
stay sealed; no new GPU work or changes to previous checkpoints.

Use the [pilot intake protocol](docs/pilot-intake.md) to validate the private
review ledger against the corpus and export just the train/validation bundle
for Colab before launching AUC-105.

The [individual-pair follow-up](data/candidates/auc102/followup/INTAKE_STATUS.md)
contains aggregate findings, a scope/rights protocol and a blank review ledger.
A private owner-review English candidate bundle is available for authorized
coordination only; not a frozen training release. No new GPU launch, Colab
transfer or corpus publication; obtain rights-cleared PT-BR pairs and disjoint
author/editor/document/source-family components in both languages first.

The [technical PT-BR intake](data/candidates/auc102/technical/INTAKE_STATUS.md)
now has eleven genuine candidates across three prospective source groups.
The local private review bundle is not a dataset release or Colab export.
Audit English provenance, cross-family independence, SA conditions and
per-record decisions before grouping the final bilingual pilot; preserve
sealed records and avoid any upload by Dotti.

The identity and 9B smoke results are in results/smoke-1. Use the commands in
docs/reproduce.md to repeat them. The private technical feasibility corpus
now contains 15 approved pairs, with 9 for training, 4 for validation and 2
sealed locally for evaluation. Local intake and CPU preflight passed. The
Colab bundle includes the attribution and license notices. The private
Drive upload and Colab CPU preflight passed. The 12-step L4 run completed
and the runtime was disconnected. See [observed results](results/qlora-pilot-1/README.md).
The checkpoint continuation reached step 16 and the matched comparison against
the original base completed on the two sealed examples. See the
[continuation and evaluation](results/qlora-pilot-1/CONTINUATION.md).

AUC-111 evaluated the same checkpoint and base on 13 new sealed pairs and
reproduced the two original cases. The reports are in private Drive and the
L4 runtime is disconnected. The Pangram dashboard measured a separate control
set of known provenance. See [expanded results](results/qlora-pilot-1/EXPANDED_EVALUATION.md).

## AUC-103 editorial evaluation

Review the [rubric v1](docs/editorial-rubric.md) and
[annotation template](docs/editorial-annotations.csv). Before inference or
training, prepare a new sealed, rights-reviewed PT/EN split, recruit two
independent qualified reviewers per language and calibrate on disjoint cases.
The historical Qwen3-8B sample is development evidence only. No GPU or
new generation was used for this task.

The `aucternis blind-review` exporter can prepare and validate a reviewer
packet from recorded runs. See [the protocol](docs/benchmark.md) for its
smoke command and coordinator key handling.

## AUC-112 handoff

Keep step 16 for comparison. The new run is separate and ended at step 28.
See [results and scope](results/qlora-pilot-1/BILINGUAL.md). Reconcile Dotti's
candidate queue with the frozen allocations and legacy artifacts before use.
Reserve fresh independent prose for the next blinded assessment.

## AUC-113 handoff

The private step 32 run and prose controls are saved. GPU disconnected.
See [prose pilot](results/qlora-pilot-1/PROSE.md) for admission caveats.
Reconcile the remaining Dotti candidates and verify regional variety,
legacy overlap and historical license evidence before expanding further.

AUC-106 follow-up saved both six-case inference panels privately and
disconnected the runtime. Use the paired summary helper for future reviews.
Check modality and scope independently of digit agreement.

[AUC-114](docs/revision-briefs.md) reused the six controls. The L4 session
ended after saving four private panels. Only one base edit met both
criteria. For replication, freeze a single brief and reserve fresh prose.

AUC-115 completed the [100-case evaluation](docs/adapter-panel.md).
The L4 was released. Preserve the private adapter, blind judgments and
15 sealed records. Review the Lobato and James edition candidates before
admission. Use fresh independent cases for any future confirmation.

The AUC-115 follow-up adds two opt-in supervision modes. The local
tokenization and label checks passed. Keep evaluation on the full
reference and do not mix modes within a checkpoint lineage.

The [paired development run](docs/adapter-panel.md#observed-outcomes)
finished and the L4 was released. Both checkpoints and outputs are
private. The 41-pair candidate passed local intake and tokenization.
The prior four JSONL files were unavailable for the legacy overlap
screen. Retain the 15 sealed examples and reserve 100 new scenarios
before another confirmation. No new model has met the target.

The [second frozen panel](docs/adapter-panel.md#second-frozen-panel) is
complete. The L4 is disconnected. Keep the 15 sealed records separate.
Retain the blind ratings and dashboard classes privately. Check modality,
temporal scope and action verbs before another independent evaluation.

See [historical alignment](docs/historical-alignment.md). The private
42-pair export passed intake and tokenization. Do not treat OCR matches
as approved pairs. Keep the 15 sealed cases and both panels excluded.

The PHP Brasil pair is a light edit only. Keep it outside the substantial
revision pool. The shared end phrase also occurs in another item, so
verify source lines before extracting text. See the historical screen.

## Issue #34 paired development

See docs/historical-alignment.md for the frozen 42 vs 54 training inputs. CPU preflight passed. Compare both on development only. The 95 of 100 goal remains open.

Paired L4 runs completed at b8c3076. Fresh development produced 6 vs 4 faithful lexical edits and 0 vs 0 qualifying out of 12. See docs/historical-alignment.md. No active GPU. Seek contemporary structural revisions and protect attribution and modality. Keep confirmation separate.

## Contiguous revisions on issue #34

The private 44-pair candidate passed CPU preflight with two English additions. See docs/historical-alignment.md. Seek Brazilian revisions with unchanged scope and attribution. No new panel result.

## Issue #34 bilingual guide additions

Use the 46-pair candidate in docs/historical-alignment.md for future development. The 42-pair model-draft sidecar is incompatible and must not be silently reused. Preserve the 15 sealed cases. New independent confirmation remains outstanding.

## Issue #34 structural comparison

The 46-pair L4 run finished and disconnected. Both models qualified only on the same already-high source among 24 development cases. See docs/adapter-panel.md. No new confirmation. Keep all 24 cases out of training and future panels.
