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

## Eight quality measures

`aucternis eval` grades complete rewrites on eight measures. Weights and pass
rules follow the public [HumanizerEval](https://humanizereval.com/)
methodology of December 2026. Local texts, judges and detectors differ from
the official run, so a local score is not an official score.

| Measure | Weight | Graded as |
|---|---:|---|
| Readability | 25 | 1 to 5 |
| Meaning | 20 | 1 to 5 |
| Structure | 15 | 1 to 5 |
| Factual consistency | 10 | pass or fail |
| Completeness | 10 | 1 to 5 |
| Grammar and syntax | 10 | pass or fail |
| Nothing invented | 5 | pass or fail |
| Stance | 5 | 1 to 5 |

Three judges grade each rewrite without knowing its system. The middle grade
counts for scales and two votes decide a check. Detector verdicts are stored
and reported apart from quality. A weighted detector score appears only for
English, and only when all seven detectors read every text.

Write the sources to `items.json`. Texts about the same facts share a `group`.

```json
[{"id": "a1", "language": "en", "group": "garden", "source": "The garden opens at 9 a.m."}]
```

Save the rewrites of each system as an object from item id to text, then
prepare the packets.

```sh
aucternis eval prepare --items items.json --system first=first.json --system second=second.json --run private/eval-1
```

Give each judge only the packets of one `judge-N` folder. Save the answers,
in the form of `schema.json`, inside its `answers` folder. Keep `coordinator`
private until every answer is in: it holds the keys and the random seed. The
report refuses a run whose packets or keys were edited, and answers from
another run.

```sh
aucternis eval report --items items.json --run private/eval-1 --output private/eval-1.json
```

The report has each language apart, paired differences with 95% intervals
and exact tests corrected for the number of measures. Texts that share a
`group` count as one observation. It also counts failed checks whose quoted
evidence is not in the rewrite, which deserve a human look. It states which
differences the texts support and names no winner. Add `--verdicts` for
detector readings and `--targets` for a JSON object of desired values. Targets
are shown beside the results and change no score.

For a final set, `aucternis.evaluation` also offers `freeze`, `seal` and
`open_sealed`. They fix texts, configurations and the decision rule before any
output exists, and allow the set to be opened once, with the same files. They
prevent mistakes, not a deliberate restart: keep the fingerprint of the seal
elsewhere when others must rely on it. Pass `--official` with a
list of SHA-256 hashes to refuse texts of a public benchmark.
