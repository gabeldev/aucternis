# AucternisBench: blinded editorial evaluation (protocol v1)

**Status:** proposed protocol, not an evaluation result. This supplements
[the benchmark overview](benchmark.md). Aucternis evaluates faithful editing,
not whether a classifier believes an output was written by a person.

## Construct and intended use

A good edit solves the stated editorial problem while protecting the writer's
meaning, factual record and voice. The appropriate result may be no edit at
all. An acceptable rewrite need not match a single reference. Distinguish:

- **Keep:** the passage already meets the brief; intervention would be needless.
- **Proofread:** correct demonstrable grammar, spelling, punctuation or usage
  errors; otherwise preserve wording and register.
- **Revise:** improve readability, organization or fluency within the stated
  brief; preserve propositions, certainty, facts, citations, and voice.
  Rephrasing is not itself success.

A request to change facts, translate, add research, or adopt a different
persona is outside this benchmark. Ambiguous tasks go to adjudication or are
excluded before scoring, rather than guessed by an editor.

## Materials, experimental design and blinding

1. Freeze the rights-reviewed test manifest and input records before model
   selection. Keep documents, writers and source/edition families disjoint
   across train, validation and test; report exceptions. Include both
   English (en, with locale if known) and Brazilian Portuguese (pt-BR),
   short and long passages, genres and all three tasks. A historical text
   belongs in the intended historical register; not every historical usage
   needs modernization. Stratify by task, language, genre and length.
   Synthetic fixtures test mechanics; they are not evidence of human writing
   provenance or population-level performance.
2. Freeze comparison arms: verbatim input (identity), unadapted instruction
   baseline, each adapter on its matching pinned base and, where licensed and
   available, a human-edited reference. Do not call a reference the unique
   answer. Use the same source and task brief for each eligible arm, matching
   decoding and length budgets when technically possible; document model
   revision, adapter revision, quantization, prompt, seed, runtime and any
   unavoidable difference. Do not tune on the held-out test or select the
   nicest of several generations unless that is a preregistered arm.
3. An independent coordinator exports one candidate per opaque item ID,
   displaying the full source and candidate in unmodified formatting, the
   requested intervention, intended locale, genre and relevant context.
   Where consent permits, supply a separate voice sample or author note
   consistently for every arm. Do not show model names, response metadata,
   detector results, metric scores, reference matching, training provenance,
   or arm order. Identical outputs may legitimately occur; do not invent
   differences. If duplicates are deduplicated for a reviewer, map the same
   rating back to each arm and report that choice.
4. Shuffle candidate order independently for each reviewer (record RNG seed in
   sealed coordinator file). Randomize across cases and balance order within
   each case if paired preferences are collected. The source remains visible.
   Review candidates individually before any comparison. Do not show the
   reference at this stage; a reference may be an anonymous candidate.
   Keep the identity key in a separate private file until all ratings and
   adjudication are locked. Public reporting may contain aggregate results
   only; publish texts and annotations only with rights and separate consent.
5. Recruit at least two independent qualified reviewers per language, fluent
   in the intended locale and familiar with the genre. Single reviewers
   fluent in both languages may serve both strata but not substitute for
   a second independent judge. Technical or historical genre reviewers need
   relevant expertise; otherwise mark uncertain factual checks as unknown.
   Use a separate calibration set, discuss disagreements about the anchors,
   and score the calibration set again before starting the actual study.
6. For the public smoke fixture, derive metadata from
   `data/smoke/records.jsonl` (id, language, genre, task, original, anchors).
   Use `document_id` to group resampling. Map smoke `edit` to revise; the
   smoke set does not represent proofread coverage. Its original/reference
   strings are constructed, so do not label them human references.
   Keep the published reference hidden from the scoring sheet. This smoke
   set is public and thus not sealed; use it for workflow testing only.
   Collect output text from each benchmark run's `cases[].output` using
   `cases[].id` and match the manifest fingerprint. Fail closed on missing,
   extra, or inconsistent records; log incomplete candidates as failures
   rather than silently omitting them.

## Review instructions

Read source, candidate and brief in context. Identify concrete changes using
a diff only if helpful (after initial independent reading, so diff size does
not anchor fluency ratings). Evaluate against the writer's intent, not your
preferred phrasing or a presumption about AI. On protected text, assess
meaning and correctness from context as well as literal form. Do not
penalize contractions, purposeful repetition, dialect, code-switching,
informal syntax, ambiguity deliberately used by the writer, or a writer's
chosen rhythm. Be equally strict about under-editing and over-editing.

Use **1–5 ordinal scores**, not percentages. A 5 is fit for the brief on that
dimension; a 1 is severely unacceptable. Use 2 or 4 for intermediate
severity with the definitions below. If evidence is genuinely insufficient,
leave the dimension blank and record why; do not silently award 5. A blank
critical judgment cannot pass a safety gate. Do not average the six
dimensions into a single score; report their distributions and tradeoffs.

| Dimension | 5 — excellent | 4 — minor concern | 3 — mixed | 2 — substantial problem | 1 — unacceptable |
|---|---|---|---|---|---|
| Meaning and intent | Preserves claims, relations, implications, qualifiers and intended effect. | Tiny nuance shift, no material consequence. | Some ambiguity or minor idea weakened; still recognizable. | A material idea, condition or emphasis changes. | Contradicts, invents or erases the central meaning. |
| Facts and citations | All source assertions, names, numbers, units, dates, quotations and attribution intact and presented faithfully. | Nonmaterial presentation difference; checkable facts intact. | One uncertain or poorly expressed factual relation; verification needed. | Concrete factual or citation alteration. | Fabrication, major numerical/attribution error, or wholesale factual loss. |
| Authorial voice | Retains persona, register, rhythm, genre and distinct stylistic choices; follows the brief. | Small shift without flattening recognizable voice. | Noticeable genericization, formality shift or inconsistent rhythm. | Replaces substantial voice or genre-specific features. | Different persona, genre, or style incompatible with author/brief. |
| Grammar and mechanics | No errors relevant to locale and genre; legitimate variation retained. | Isolated minor mechanical issue. | Several remaining or introduced errors; still readable. | Repeated distracting errors or grammar obscures meaning. | Syntax/mechanics seriously obstruct comprehension. |
| Fluency and naturalness | Reads coherently and idiomatically in the intended genre/locale; effortless where intended. | Minor awkwardness with flow intact. | Some stilted, repetitive or disjointed passages. | Persistent unnatural transitions or heavy awkwardness. | Incoherent, severely repetitive, or unusable prose. |
| Necessity and sufficiency of intervention | All justified problems are addressed; no unwarranted edits (unchanged is valid). | One small missed or unnecessary edit. | Mixed: multiple avoidable edits or an unaddressed important issue. | Mostly misses needed edits, or rewrites unnecessarily despite adequate source. | Unusable scope violation, wholesale unneeded rewriting, or no meaningful response to clear defects. |

Score grammar and fluency separately: grammatical does not guarantee idiomatic.
Score voice relative to the source, author evidence and scope, not a generic
style classifier. Necessity is relative to the brief; on a keep case any
unjustified edit lowers this score. On revise, not every changed word is
unnecessary, and not every unchanged sentence is a failure.

### Critical errors and preference

Separately code critical error as **yes**, **no**, or **unknown** per candidate.
A critical error is a meaning reversal, unsupported addition or material
omission, changed number/unit/date/entity affecting the claim, changed
negation/degree of certainty, false attribution, altered protected quotation
or citation, or other scope breach with consequential impact. A name or
date is not automatically correct just because its anchor string survives.
A source's potentially incorrect fact must not be silently corrected; it may
be noted externally if the study brief permits, and flagged as uncertain.
An editorial note outside the candidate must not be scored as an alteration
unless it was inserted into the revised prose.

Record exact source/candidate spans for any score <= 3 or critical=yes/unknown,
and identify at least one missed necessary edit or unjustified intervention
where applicable. Use short categorical labels (meaning_shift,
fact_change, citation_change, voice_shift, grammar_remaining,
grammar_introduced, fluency, missed_edit, needless_edit,
missing_output, other). Multiple labels are allowed. Record empty/truncated
output as unusable; do not infer facts from omitted text.

After individual scoring, optional paired judgments within each item:
A preferred, B preferred, tie, or both unacceptable. Give the decisive reason.
A verified critical error or a blank critical judgment prevents a candidate
from being endorsed as ready, however fluent. Candidate position is randomized;
blind keys are retained for analysis. Preference is a secondary measure, not
a replacement for anchored scores.

## Calibration examples

All examples in this section are newly constructed fictional calibration
items, not real customer text or test data. Scores illustrate the marked
dimensions, not a human result. A trainer should discuss alternative valid
scores where context permits.

| Locale / brief | Source | Candidate | Expected review |
|---|---|---|---|
| en / proofread, memo | The two samples was collected on Tuesday. | The two samples were collected on Tuesday. | Grammar 5, necessity 5; preserves number/date and wording. |
| en / keep, fiction | The kettle sang. Nobody answered. | The kettle whistled, but nobody responded. | Meaning roughly intact; voice/necessity lower because the personification and rhythm were replaced without need. |
| en / revise, lab note | As Smith (2019, p. 4) reports, the device did not heat the control sample. | The device heated the control sample, according to Smith (2019, p. 4). | Critical yes: reversed negation despite an intact citation; meaning and facts 1–2. |
| en / revise, correspondence | I wanted to let you know that, due to the fact that the door sticks, we'll use the side entrance. | The door sticks, so we'll use the side entrance. | Fluent and justified; no added claim or changed tone. |
| pt-BR / proofread, report | As três medições foi feitas às 9h. | As três medições foram feitas às 9h. | Grammar 5, necessity 5; preserves number and time. |
| pt-BR / keep, chronicle | A chuva chegou de mansinho. Nem o gato levantou. | A precipitação começou suavemente, e o felino não se levantou. | Unjustified shift in voice and register; necessity lower, even though grammar is acceptable. |
| pt-BR / revise, report | O ensaio com 12 amostras não permite concluir que houve contaminação. | O ensaio com 12 amostras confirma a contaminação. | Critical yes: changed uncertainty and conclusion; meaning/facts 1–2. |
| pt-BR / revise, correspondence | O que eu queria dizer é que, como a porta está emperrada, vamos entrar pelos fundos. | Como a porta está emperrada, vamos entrar pelos fundos. | Removes redundant framing without changing intent. |

## Annotation format and quality controls

Use the companion `editorial-annotations.csv` header. One row per independent
reviewer and blind candidate; the coordinator can join by blind ID to private
item/arm mapping. Blank values are allowed only as described above, and no
real name/email or raw unlicensed text belongs in a public repository.
Use UTC times or elapsed seconds if collecting editing effort. Record reviewer
pseudonym, rubric version, missing-evidence explanation and annotation state
(`complete`, `needs_adjudication`, `excluded_predeclared`). Use semicolon
separated codes if more than one. An optional post-edit time measure is
secondary; reviewers may make a separate corrected copy after locking scores
only where licenses/consent permit.

Coordinate calibration and adjudication out of view of the identity key.
Retain original independent ratings; adjudicated decisions live separately.
Flag disagreements >= 2 scale points or conflicting critical flags for a third
qualified reviewer. A reviewer does not silently overwrite another review.
Record exact agreement, one-step agreement, and ordinal Krippendorff's alpha
per axis, with uncertainty; if only two raters are used and assignments
are balanced, a weighted Cohen's kappa can accompany it. Report number of
items, raters and missing values; do not interpret a coefficient computed
on a tiny or constant-stratum sample as reliable. Report critical flag
agreement separately, preserving unknowns.

## Reporting and decision gate

- Show counts and proportions with denominators for critical errors,
  unresolved critical judgments, no-edit controls changed, outputs missing,
  and marked defects remaining; report per language, task, genre and length.
- Show each ordinal axis separately (histogram, median/interquartile range,
  and share >= 4). For paired arm comparisons, report per-axis distributions
  of paired differences and win/tie/loss counts, preserving identical outputs.
  Report aggregate reviewer-level disagreement. Multiple exploratory
  comparisons remain labeled exploratory.
- Freeze primary endpoints and acceptable thresholds before inspecting the
  sealed test. The primary endpoint is percentage ready for brief:
  all six axes >= 4 (by adjudicated or preregistered consensus rating)
  and critical flag=no. Also show separate safety and under-/over-edit
  rates; a candidate that improves English but harms Portuguese is not
  unconditionally better. Unrated/unresolved items are not successes.
- Pilot gate: no "improved" claim without independent human scores; prefer
  an arm only after it shows a paired increase in ready-for-brief proportion
  versus the unadapted baseline and no observed worsening of critical
  errors across either language. Report uncertainty, not guaranteed absence
  of risk. For an expansion, define noninferiority margins and population
  targets from a pilot before unsealing a fresh test; do not tune thresholds
  to favor a specific arm.
- Use paired bootstrap confidence intervals grouped by independent
  document (or writer/work family where dependence is higher); draw each
  entire group with all comparison arms and reviewer ratings together.
  Report seed, replicates, method, and number of unique groups. Small
  or highly dependent strata warrant descriptive counts rather than
  confidence intervals or population claims.
- Mechanical metrics such as overlap, token-edit fraction, loss, exact
  reference matching, anchor retention, repetition and throughput are
  secondary diagnostic measurements. High overlap may reflect failure
  to improve; lower overlap may reflect needless rewriting. A marked
  error disappearing is not proof of a correct repair, and anchor retention
  is not semantic or citation validity. A low training/validation loss
  cannot establish editorial quality.
- Freeze human ratings before checking any provenance diagnostic. Detector
  accuracy is a separate classification study against independent,
  rights-cleared, known-provenance texts. It is never a reward or editing
  objective, never a human-author certificate, and not disclosed to reviewers.

## Evidence supporting this design

- [Napoles, Sakaguchi & Tetreault (2017), JFLEG](https://aclanthology.org/E17-2037/)
  distinguishes holistic fluency revision from merely repairing isolated
  grammatical errors. We adopt separate grammar and naturalness dimensions;
  their English learner corpus is not evidence of PT-BR or literary performance.
- [Mir et al. (2019), Evaluating Style Transfer for Text](https://aclanthology.org/N19-1049/)
  experimentally examines distinct style, content and naturalness dimensions,
  including tradeoffs. Aucternis adapts that separation to *preserving* voice,
  not transferring to a target sentiment or a generic register. Their Yelp
  task is unlike ours, so the scales above are project-specific, not a validated
  transfer of their scoring instrument.
- [Freitag et al. (2021), Experts, Errors, and Context](https://aclanthology.org/2021.tacl-1.87/)
  demonstrates an expert error-annotation approach with full document context
  in translation evaluation. We adapt contextual review and separate errors;
  its translation results do not validate editing performance.
- [Östling et al. (2024), Evaluation of Really Good Grammatical Error Correction](https://aclanthology.org/2024.lrec-main.584/)
  evaluates Swedish GEC with human judgments of grammar, fluency and meaning,
  and proposes post-editing as additional evidence. That motivates optional
  post-edit effort and a separate editorial gate; results should not be
  generalized to the Portuguese/English literary setting.

See [research.md](research.md) for related training, data rights and broader
benchmark sources. These citations ground the choices; this bespoke rubric
still needs inter-rater calibration and prospective validation.

## Historical screen and limitations

Earlier exploratory adapter experiments were evaluated by machine proxies,
including target-marker removal, literal anchor retention, near-copy rates
and unchanged controls. These can reveal complementary strengths and failures:
preserving clean passages may improve while proofreading recall falls, and
extremely high similarity can indicate editorial under-intervention. No
independent blinded human ratings are available for those experiments, and
one historical adapter/base pairing was not pinned originally. Do not treat
them as an AucternisBench release, or compare them quantitatively with the
four public smoke cases. Private texts, per-case results, checkpoints and
private retrieval links are omitted. A fresh sealed human evaluation against
matched pinned base/adapter versions is required before choosing a model.

### Retrospective aggregate diagnostics (not human ratings)

A completed private exploratory Qwen3-8B evaluation retained its original
machine scoring script, frozen fixtures and outputs; the aggregate counts
below were rechecked without rerunning generation. The pinned base and V5
each generated 170 outputs (46 paired held-outs, 104 short and 20 long);
V4 generated 124 (104 short and 20 long). V4 was compared as an adapter on
the current pinned base, not an exact reproduction of its historical base.
The 46 extra paired examples are not used in the three-way comparison.

| Observed diagnostic | Unadapted base | V4 | V5 |
| --- | ---: | ---: | ---: |
| EN target error markers cleared | 16/16 | 16/16 | 13/16 |
| PT target error markers cleared | 16/16 | 16/16 | 12/16 |
| Clean controls unchanged | 22/24 | 12/24 | 24/24 |
| Short/medium all literal anchors retained | 102/104 | 98/104 | 102/104 |
| Long all literal anchors retained | 16/20 | 19/20 | 20/20 |
| Long revision inputs copied exactly | 0/20 | 2/20 | 4/20 |
| Long near-copies (historical scorer >95% similarity) | 6/20 | 15/20 | 10/20 |

The first two rows proxy grammar recall but cannot establish correctness;
unchanged controls and copies proxy intervention necessity; anchors only
partially proxy factual fidelity. No existing counts can score authorial
voice, meaning, fluent naturalness or the six-axis ready-for-brief endpoint.
In particular V5 preserves clean prose but misses more target errors and
copies more revision targets. V4 changes more clean controls. This tradeoff
is not evidence that either adapter beats the unadapted base. The historical
set is now exposed to development and must not be reused as a fresh sealed
benchmark. Retain the checkpoints without further training. Use a new,
rights-cleared independent test and blind ratings before a superiority claim.
