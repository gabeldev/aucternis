# Project state

The repository contains the Python package, corpus audit, bilingual smoke suite,
identity and Qwen3.5-9B CPU results, and a CUDA SFT entry point. The first smoke
run exposed both unnecessary rewriting and missed edits. AucternisCorpus
has a private technical feasibility release and a private QLoRA pilot adapter.

AUC-102 source inventory and candidate allocation have been prepared without
training. The public artifact is metadata only: four historical works and
two sealed historical revision-event candidates, zero admitted records.
Human-edit provenance, rights, privacy and PT-BR coverage remain open gates.
The later technical-source rounds produced a separate private feasibility
release with 11 PT-BR and 4 English human edits in six source families. The
legacy comparison returned zero exact, substring or high-trigram-containment
matches across 39,397 rows in four checked artifacts. The local review ledger
and intake passed and the local CPU preflight validated the training bundle.
The approved scope is private training, validation and sealed evaluation.
The sample is sized for engineering feasibility.

Local verification identified Python 3.11, 15.8 GiB installed RAM, and an NVIDIA
RTX 3050 Laptop GPU with 6 GiB VRAM. GitHub write access and public Hugging Face
reads are available. Hugging Face publishing requires account authentication.
The RunPod balance was checked in the console and no pod was provisioned.
The private Drive upload and Colab CPU preflight passed. The first pilot
completed 12 optimizer steps on an NVIDIA L4 with checkpoints and an adapter
saved privately. See [observed results](results/qlora-pilot-1/README.md).
The continuation restored checkpoint 12, completed step 16 and evaluated
the resulting adapter and the base on the two sealed pairs under identical
generation settings. See [paired results](results/qlora-pilot-1/CONTINUATION.md).
The expanded sealed comparison measured 15 pairs, including 13 additions
across six new source families. The adapter improved mean reference
similarity in both languages on the new cases. Pangram 4.2 was evaluated
separately on pure and constructed mixed controls. See
[expanded results](results/qlora-pilot-1/EXPANDED_EVALUATION.md).
Dotti received the repository and the
owner authorized the corpus provenance and editorial rubric tasks without GPU.

The bilingual editorial rubric and packet exporter support six anchored
ordinal dimensions, independent blinded raters, critical-error adjudication,
and an annotation template. The public smoke workflow produced two packets
with eight candidates each. Human ratings are pending. Historical Qwen3-8B
comparisons remain exploratory machine diagnostics.

## AUC-112

Step 28 completed on the expanded 26-pair training set. Step 16 remains
the reference adapter after the [three-way comparison](results/qlora-pilot-1/BILINGUAL.md).

## AUC-113

The [prose pilot](results/qlora-pilot-1/PROSE.md) restored step 16 and
ended at step 32 with 37 training pairs. Keep step 16 as reference.

The AUC-106 rough-draft follow-up on step 32 is complete. Both editing
instructions changed 2/6 drafts. See [controls](results/qlora-pilot-1/PANGRAM_CONTROLS.md).

The [matched comparison](docs/revision-briefs.md) found one qualifying
base copyedit and none with step 32 across the same six drafts.

## AUC-115

The [100-case evaluation](docs/adapter-panel.md) found 10 qualifying
edits from step 36, including three new crossings. Keep step 16 as reference.

The [paired follow-up](docs/adapter-panel.md#observed-outcomes) completed
both 20-step runs. Full supervision copied 12/12 and focused supervision
made eight lexical edits, seven provisionally faithful. No new detector
crossings. The subsequent 41-pair candidate has not been trained.

[Second panel](docs/adapter-panel.md#second-frozen-panel) completed with
the 41-pair focused adapter. One of 100 qualified and no new case crossed
the threshold. The goal remains open.

The [historical screen](docs/historical-alignment.md) added one English
training candidate after panel two. The 42-pair bundle is untrained.

[Contemporary Brazilian prose](docs/historical-alignment.md#contemporary-brazilian-prose)
added a verified light-edit candidate outside the 42-pair export.

## Issue #34 paired development

See docs/historical-alignment.md for the frozen 42 vs 54 training inputs. CPU preflight passed. Compare both on development only. The 95 of 100 goal remains open.

Paired L4 runs completed at b8c3076. Fresh development produced 6 vs 4 faithful lexical edits and 0 vs 0 qualifying out of 12. See docs/historical-alignment.md. No active GPU. Seek contemporary structural revisions and protect attribution and modality. Keep confirmation separate.

## Contiguous revisions on issue #34

The private 44-pair candidate passed CPU preflight with two English additions. See docs/historical-alignment.md. Seek Brazilian revisions with unchanged scope and attribution. No new panel result.

## Issue #34 bilingual guide additions

Use the 46-pair candidate in docs/historical-alignment.md for future development. The 42-pair model-draft sidecar is incompatible and must not be silently reused. Preserve the 15 sealed cases. New independent confirmation remains outstanding.

## Issue #34 structural comparison

The 46-pair L4 run finished and disconnected. Both models qualified only on the same already-high source among 24 development cases. See docs/adapter-panel.md. No new confirmation. Keep all 24 cases out of training and future panels.
