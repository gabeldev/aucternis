# AUC-113 | Prose editing from step 16

## Scope and intake

The private bundle grew from 26 to 37 training pairs (25 Portuguese,
12 English). Four validation records stayed unchanged. The 15 reserved
evaluation pairs remained outside this run. This experiment evaluates
six new GPT drafts, one per language and genre, independently of training.

| Added genre | Portuguese | English |
| --- | ---: | ---: |
| Narrative | 3 | 1 |
| Journalistic | 2 | 2 |
| Argumentative | 1 | 2 |

The narrative lane includes two verified passages from the same Brazilian
novel across editions and two historical or sports accounts. The remaining
material includes news excerpts and editorial arguments. Several changes
are sentence-level clarifications. The Portuguese argument is compatible
with Brazilian usage but its regional origin is unconfirmed. The English
argument lane includes one terminology clarification with a narrower meaning.

Dotti checked historical states and supplied the literary evidence. Codex
checked page images and transcription hashes for the two included passages.
Consecutive public revisions were checked for registered editor activity,
timing, content, privacy and overlap with the local pilot and frozen cases.
No exact or substring collisions were found. Registered accounts and dates
are evidence for human editing, with incomplete real-name corroboration.
The four older external artifacts were unavailable for a fresh overlap check.
The pilot excludes redistribution. Portuguese news contribution notices
support CC BY 2.5 despite a conflicting local GFDL page. The bundle links
current CC BY-SA 4.0 terms for encyclopedia revisions originally under
CC BY-SA 3.0. Neither constitutes individual Colab-specific consent.
Treat this as a private exploratory run pending full provenance review.
Dotti's additional candidate queue is separate. Do not sum audit counts.

## Run

Training revision 26f340f2b2f1a03d50c3f5f4cfc911dd901dcd5f restored
checkpoint 16 directly in a new directory with the reviewed bundle and
a restarted iterator. Qwen3.5-9B, NF4 double quantization, bfloat16, rank 8,
seed 42, accumulation 4, context 512 and the pinned parent software were
retained. Step 17 inherited a zero learning rate and 18 through 32 were
positive. Training took 88.69 s on an NVIDIA L4 with peak allocation
8,462,792,192 bytes. Validation loss increased from 0.057430 to 0.076574.
The new adapter fingerprint differs from its parent.

## Generated-only evaluation

Both adapters received the same language-specific request to edit for
publication while preserving voice, numbers, uncertainty and attribution
and adding no conclusions. Greedy decoding, seed 42, thinking disabled,
320 new tokens maximum. No cap hit. One pass per draft and condition.
The original notebook and private output JSON preserve the exact prompts
and outputs. Aggregate observations were recovered from Drive after the
runtime ended.

| Draft | Step 16 similarity to input | Step 32 similarity to input | Pangram Human, GPT / 16 / 32 |
| --- | ---: | ---: | --- |
| PT narrative | 0.997 | 0.936 | 0 / 0 / 0% |
| PT news | 1.000 | 1.000 | 0 / 0 / 0% |
| PT argument | 1.000 | 1.000 | 0 / 0 / 0% |
| EN narrative | 1.000 | 0.984 | 0 / 0 / 0% |
| EN news | 1.000 | 1.000 | 0 / 0 / 0% |
| EN argument | 1.000 | 1.000 | 0 / 0 / 0% |

Similarity is character SequenceMatcher against the draft. Step 16 changed
one draft and step 32 changed two. Comparing each output to its draft
revealed no new factual claims. All digit checks passed. This is a
non-blind review of synthetic scenarios. Four of six step 32 outputs were
verbatim copies, limiting the evidence about factuality during rewriting.

Pangram 4.2 classified all nine unique inputs across 18 conditions as
100% AI, 0% AI-assisted, 0% Human. Identical strings used one measurement.
The web account spent nine credits (2589 to 2580). Zero of six step 32
outputs reached 90% Human. With constant scores correlation is undefined.
The detector was used solely for measurement against known provenance.
Keep step 16 as reference. Prioritize independent factual review and
more substantial, region-verified editorial pairs before another run.
