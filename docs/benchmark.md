# AucternisBench protocol

The first public smoke run evaluates an unchanged-copy control and an
unadapted 9B candidate on the same four constructed test cases. The split
includes one edit and one keep case per language. Compare case outputs and
keep interventions directly. The number of examples precludes population
estimates. A single reference is one acceptable revision.

## Measurements

The runner records exact reference matches, protected literal anchors lost,
empty or length-truncated outputs, token edit fraction, repeated trigrams,
latency and token throughput when supported. Throughput includes local HTTP
and prompt processing time. Literal anchors catch selected regressions in
amounts, negation and citations. Semantic correctness and voice preservation
require review in context.

For the human pilot, have bilingual reviewers score meaning, factual
integrity, authorial voice, naturalness, grammar, and necessity of edits.
Withhold model identity and randomize output order within each item.
Provide the original, genre, and author notes or independent voice samples
when consent permits. Score fact or citation changes with a separate
critical-error flag. Record inter-rater agreement and report results by
language, task, and genre. Use paired confidence intervals grouped by
source document once enough independent documents are available.

For the full ordinal scoring guide, blind review workflow, calibration cases,
annotation schema and limitations of the earlier adapter screen, see
[Editorial rubric v1](editorial-rubric.md) and the
[annotation template](editorial-annotations.csv).

### Export review packets

The following command exercises the workflow on the public smoke results.
For research use, substitute reviewed corpus and report files from the same
frozen split. Choose a fresh output directory under `private/`.

```sh
aucternis blind-review --manifest data/smoke/manifest.json --records data/smoke/records.jsonl --report results/smoke-1/identity.json --report results/smoke-1/qwen35-9b.json --output private/smoke-review
```

Give each authorized reviewer their own numbered JSON file from `packets/`
and the rubric and annotation CSV. Keep `coordinator/key.json` private until
ratings and adjudication are locked. The key links opaque IDs to runs and
records whether generation was empty or truncated. The exporter includes
every candidate in each packet and uses separate randomized orderings.
Repeated executions create fresh opaque IDs. The current corpus's `edit`
cases export as `revise`. Define and validate the intended editorial
brief separately before a study that includes proofreading or author notes.

## Detector study

Evaluate Pangram on an independently frozen, rights-cleared subset with known
human, hybrid and generated provenance, with documented permission for external
submission. Record the detector version, endpoint, date, threshold, raw
classes, and refused/invalid responses. Predefine how hybrid classes are
reported before viewing scores. Report document-level false positive counts on
known human texts, including rates by language and genre where sample sizes
permit, and report mixed-text classifications separately. Use scorer outputs
as observations of classifier behavior. [Pangram 4 technical report](https://arxiv.org/abs/2607.27183).
