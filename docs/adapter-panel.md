# AUC-115 bilingual adapter evaluation

## Fixed design

Evaluate a single trained adapter on 100 new, privately held GPT scenarios.
Each language has 17 narratives, 17 simulated news reports and 16 arguments.
The primary outcome requires at least 95 of 100 outputs with a substantive
edit, preserved facts and Pangram Human share of at least 90% each.
The dashboard is a measurement against known machine provenance. It provides
no evidence of actual human authorship. Do not use scores as training data.

Use the first generation for each case. Keep the original denominator for
missing, truncated, copied, repeated, uncertain and unmeasured outputs.
Review the prose before revealing detector labels. Compare actors, actions,
negation, order, quantities, attributions, qualifications, voice and
conditions against each draft. Record the reason for each judgment. Mark
unsupported claims or lost facts as changed and ambiguous scope as uncertain.
A normalized token comparison filters superficial copies before counting.
Report successes and failures by language and genre. Keep private case notes
separate from aggregates. Report original draft scores separately so a high
initial score cannot be attributed to editing.

## Data and setup

The [reservation](https://github.com/gabeldev/aucternis/issues/34#issuecomment-8275306603)
predates training. The panel SHA-256 is
`765a82dc33fc2399cf3b6e1984c66db5231fe6f0e80361f2a1b394df2e6aa647`.
The maximum trigram containment was 0.067 against the release, expanded
comparison, rough controls and other new cases. An additional check against
the earlier six prose controls raised the overall maximum to 0.075.

Two new historical edits bring the private pilot to 39 training pairs
(26 Portuguese, 13 English). Four validation pairs and 15 sealed cases
remain separate. Dotti checked consecutive revisions and Codex checked
the selected passages and context. Registered accounts and dates support
historical editorial activity with incomplete individual attribution.
Attribution and revision links accompany the private training bundle.

- [Portuguese plot synopsis](https://pt.wikipedia.org/w/index.php?diff=63644841&oldid=62631215)
  revises pronouns and syntax in the paragraph about the trip to Recife.
- [English editorial essay](https://en.wikipedia.org/w/index.php?diff=410049834&oldid=354758842)
  keeps the case-by-case judgment in the last paragraph while dropping a
  rhetorical appeal to common sense. Exclude neighboring scope changes.

Exclude the previously reviewed lexical substitution and the football edit
that imposes an unstated shot order. No further redistribution is approved.

The training bundle SHA-256 is
`94d29cc25a4a27d6dcafb7e39ee929be749da802f70a79878c379d0a83014b07`.
Continue from step 16 to 36 on Colab L4 using the original software pins
and training code at `26f340f2b2f1a03d50c3f5f4cfc911dd901dcd5f`.
Use one direct editing instruction per language with fixed order, left
padding, batches of five, greedy decoding, seed 42, thinking off, KV cache
on and a 384-token output limit. Preserve exact instructions and hashes
alongside the outputs in private storage.

## Observed results

The L4 completed step 36 after 20 additional optimizer steps, 19 with
positive learning rates. Validation loss was 0.081520 on the same four
examples (previously 0.076574 at step 32). The first evaluation invocation
failed a stale path assertion before generation. After correcting the run
directory and checkpoint number, all 100 first generations reached EOS.

- Adapter SHA-256 `91dc50639dc22e08ada622dfc987485ba8a0382506f252a765280ba9f0612efc`
- Settings SHA-256 `9ff9f380ab740ea72976a52f08291a0945e1ea7917509306ebb4c7873c6b779b`

Pangram 4.2 classified 11 original GPT drafts and 16 outputs as entirely
human. One output was entirely AI-assisted and 81 were entirely AI.
Two revisions fell below the 50-word minimum and stayed unmeasured.
The dashboard used 168 credits (2557 to 2389), reusing the original
measurements for exact copies. The service warns of reduced accuracy
on short texts. Dotti, an AI reviewer, assessed all 70 altered pairs
without detector labels. No human adjudication was performed.

| Group | Cases | Exact copies | Original ≥90% | Output ≥90% | Qualified |
|---|---:|---:|---:|---:|---:|
| EN argument | 16 | 9 | 0 | 1 | 1 |
| EN narrative | 17 | 8 | 0 | 0 | 0 |
| EN news | 17 | 7 | 0 | 0 | 0 |
| PT-BR argument | 16 | 3 | 0 | 2 | 1 |
| PT-BR narrative | 17 | 2 | 3 | 4 | 1 |
| PT-BR news | 17 | 1 | 8 | 9 | 7 |
| Total | 100 | 30 | 11 | 16 | 10 |

The adapter failed the 95/100 requirement. Of 70 alterations, eight
changed punctuation alone, ten changed meaning and eleven were uncertain.
Of the 41 remaining edits, 30 fell below the cutoff and one was too short.
Seven qualifying edits already met the detector cutoff before editing.
Only three newly crossed it. One of these involved just one lexical
substitution and punctuation. Excluding this borderline case leaves at
most nine qualifying outputs. No case selection or retry was used.

The two clearer new crossings condensed a concession without dropping the
weekly rehearsal frequency and joined clauses while retaining a sports
report's sequence. High detector scores also occurred with an unsupported
change from collective to individual action. Other failures converted an
offer into a guarantee and availability into actual use. Digit matching
missed all ten meaning changes. Median word sequence similarity to the
draft was 0.928 among faithful lexical edits, 0.901 among changed-meaning
edits and 0.807 among uncertain edits. Similarity alone cannot resolve
these distinctions. Counts by genre are descriptive and scenarios are
short. No causal inference about training follows from this single arm.

Keep step 16 as reference. Prioritize verified substantial rewrites and
independent checks of modality and attribution before another full test.
Treat these 100 drafts as spent for prospective validation. Keep all
detector observations outside training and model selection.

## Follow-up on training supervision

Tokenize the original and reference separately without special tokens.
Align token IDs using Python SequenceMatcher with autojunk disabled.
Of 1,950 reference tokens in the 39 training pairs, 1,781 matched an
ordered source span (91.3%). The corresponding totals were 1,161/1,241
for Portuguese and 620/709 for English. In 27 of 39 pairs, at least 90%
of reference tokens matched. The previous training prompt also allowed
unchanged output. These observations motivate a controlled comparison.
They do not establish the cause of the generation failures.

Use two fresh runs with the same data, seed, optimizer and number of
steps. Both use the publication instruction from the 100-case panel.

- `--supervision publication` trains on the full assistant completion.
- `--supervision focused` keeps insertions, replacements, the next token
  after each change, every eighth token of each matched span and the
  assistant suffix. For a trailing deletion the suffix teaches the stop.
  A target with no selected content retains its final token.
- The default `copyedit` keeps the previous instruction and format.
  Checkpoints cannot be resumed across supervision modes.

The local tokenizer check used Transformers 5.24.1, the Qwen template
and the label-building function from TRL 1.21.0. The longest sequence
was 395 tokens. Across the training split, full supervision retained
2,028 positions including suffixes and focused supervision retained 510.
Both modes retained 298 validation positions with identical inputs.
The CUDA entry point checks prepared labels against the intended mask
before training. Compare full validation loss and independently judged
edits, since training losses have different denominators. A possible
failure is over-editing through loss of useful copying behavior.

## Matched development experiment

The 12 GPT scenarios were frozen before training, two per language and
genre. Their maximum trigram containment against the checked pools was
0.058. The UTF-8 file digest is
`962ee93aa0305e3aaab64a2fe91da59743d941ecffb40b14d970d474d609c320`.
They are development data. Do not reuse them for confirmation.

Both arms started from the same Qwen3.5-9B base with code at
`644789b14f5ef4f324e1898c6dd15b3474ed7387`, seed 42, 39 training
and four validation records, NF4 QLoRA and 20 optimizer steps on an L4.
Neither arm resumed step 36. The two training losses use different
target positions. Compare validation on all 298 positions instead.

### Source screening in parallel

Two historical searches produced 122 candidate paragraph alignments
before deduplication, including 38 in Portuguese and 84 in English.
This is a discovery count, not an increase in approved training pairs.
The screen used adjacent registered-account revisions before 2020,
40–150 words on each side, matching digit sequences and a character
similarity window. Account history alone cannot establish human authorship.

Independent review with Dotti kept three shortlisted revisions out of training.

- Portuguese history, revision 53696598. The rewrite strengthens temporal
  ordering and an earlier publication raises an unresolved copying concern.
- English debate coverage, revision 1061684. The revised syntax preserves
  an uncertain institutional attribution. Hold until verified.
- English cricket coverage, revision 559096. The numbers survive but the
  new word order is awkward and external source overlap remains unresolved.

The [historical Wikinews terms](https://en.wikinews.org/wiki/Wikinews:Copyright)
place those two English revisions under CC BY 2.5. That does not establish
rights to imported passages. Keep source evidence and text private.

### Observed outcomes

Both adapters and step-20 checkpoints were saved privately. Both generated
12 complete outputs with greedy decoding, thinking disabled, left padding,
batches of six and a 384-token limit. The L4 was released after verifying
both output files. The account showed zero active sessions.

| Training target | Seconds | Validation loss | Exact copies | Punctuation only | Lexical edits PT / EN | Preserved edits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | 108.25 | 0.08371 | 12 | 0 | 0 / 0 | 0 |
| Focused | 104.11 | 0.16638 | 3 | 1 | 6 / 2 | 7 |

The full target produced the lower loss but no edits. The focused model
edited all six Portuguese drafts and two English drafts. In blind AI
review Dotti judged seven edits faithful, one uncertain and none clearly
changed. The uncertain case recast a current intention as a hypothetical
future choice. Some changes reduced the narrator's informality. None
was judged a substantial editorial improvement. These judgments are
provisional, with no independent human ratings.

Pangram 4.2 measured 21 unique synthetic strings on the dashboard for
21 credits. Exactly one of 12 originals and one of nine distinct
rewrites received the Human label. These were the same Portuguese news
case, with 100% Human on both sides and confidence falling from medium to
low after expansion of a weekday name. The other 19 were classified AI.
This gives 0/12 qualifying full outputs and 1/12 focused, with no new
crossings. The known source was GPT in every case. A Human label here
is a detector false positive. Do not combine these counts with the
100-case panel or select a checkpoint on this measurement.

### Subsequent private candidate bundle

After evaluation, Dotti and Codex reviewed two historical literary
revisions. The Portuguese pair compares printed pages 166 and 118 of
[1918](https://commons.wikimedia.org/?curid=132103015) and
[1919](https://commons.wikimedia.org/?curid=75480459) editions of Urupês.
The English pair compares [1877](https://archive.org/details/jamesamerican/page/10/mode/2up)
and [1907](https://en.wikisource.org/w/index.php?oldid=13896415)
versions of The American. Use only the historical prose for private
research. Retain edition attribution and exclude modern apparatus.

The resulting candidate has 41 training records (27 PT-BR and 14 EN)
and four validation records. Neither of the two additions was used by
the runs above. The private intake check passed. Maximum word-trigram
containment was zero against checked current corpus, sealed and panel
material. The four older JSONL artifacts with 39,397 rows were unavailable
to both reviewers, so overlap with those files remains unknown.
The tokenizer preflight counted 2,161 full and 550 focused training
positions with a maximum length of 395. The 15 sealed cases remain
outside the training export. The local corpus digest is
`78cfe0d2b26ae292f3119afd319f66a1f4e5602d13566f6b74083244351e64b8`.

## Second frozen panel

[Reservation and protocol](https://github.com/gabeldev/aucternis/issues/34#issuecomment-8280763197)
preceded GPU allocation. The SHA-256 of the 100 GPT scenarios was
`56e9a063de93e57b9c42a4fde3dd24458951d552987f44e96c1dbf286cd46af2`.
There were 17 narratives, 17 news items and 16 arguments per language.
Maximum trigram containment was 0.1373 against 313 prior strings and
0.0567 internally. Earlier legacy files remained unavailable. Portuguese
drafts were 51–59 words and English drafts 56–64, so do not infer a
language effect or compare rates across panels as matched estimates.

The L4 run used the 41+4 private candidate above, focused supervision,
a fresh Qwen3.5-9B NF4 QLoRA adapter at code 644789b, seed 42 and 20 steps.
Training took 108.19 seconds. Full validation loss was 0.16922. The
publication brief, greedy generation, left padding, no thinking, batches
of five and 384-token cap were unchanged. All 100 generations finished.
Adapter SHA-256 was
`9a95212d619c776cce337a13b8f2635e322ed32e6f51f1f2bbf5b25838b2d2bb`.
Settings SHA-256 was
`9ff9f380ab740ea72976a52f08291a0945e1ea7917509306ebb4c7873c6b779b`.

| Language | Exact copies | Punctuation only | Lexical | Preserved lexical | Uncertain | Changed | Qualifying |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English | 19 | 6 | 25 | 21 | 4 | 0 | 0 |
| PT-BR | 17 | 2 | 31 | 25 | 4 | 2 | 1 |

Dotti reviewed all 64 distinct edits blind to condition and detector
results. This is an AI review. Of 56 lexical edits, 33 were superficial
improvements, 14 neutral and nine worse. None was judged a substantial
improvement. Fifteen changed just one word by token alignment. Case 53
shifted the time scope of a negative statement. Case 74 substituted an
inappropriate action for answering a doorbell. Case 66 inferred a time
of day that the input did not specify and was counted as uncertain.

Pangram 4.2 took 164 dashboard credits for 100 originals and 64 revisions.
Reuse the original reading only for an exact copy. The originals received
98 AI and two Human labels. The revisions received 63 AI and one Human.
The only qualifying case, a Portuguese news item, expanded a verb about
publication of a list. It already had 100% Human and stayed at 100%.
Case 59 went from 97% Human to AI. No case newly reached the threshold.
The audit records categorical AI separately from numerical percentages.
The result is **1/100 with 99 failures**. No training or selection used
detector feedback. Preserve these cases for diagnosis only.

## Structural brief on the 46-pair candidate

Issue #34, development only. Code 4594250, fresh focused Qwen3.5-9B
NF4 QLoRA, seed 42, 20 steps, accumulation 4, rank 8, learning rate
0.0001, length 512 on an L4. The run took 106.32 training seconds.
Full validation loss was 0.171285. The labels matched preflight (682
training, 298 validation). The adapter SHA256 was
e60d7137ebcbd1d9ed83a2d78cc81e1fe8fd06c0762909ee603b098d36606f57.

The paired evaluation disabled and then enabled the same adapter.
Greedy batches of six used left padding, no thinking, 384 new tokens,
and the same language-specific request to open concretely, recast at
least two sentences and preserve voice, attribution, uncertainty, scope,
quantities and sequence. Evaluation cell SHA256
47b55d7b417563f9b04753c755f0c9e8f70e02b5631587bf724cc174a8d4690a.
Cases 1–12 reuse the previous fresh controls. Cases 13–24 are new
synthetic scenarios frozen at SHA256
6abbaa278307a071aa301df7c636483dd1f9fe8c2fed66fbd25bb901b318bb26.
There were two per genre per language in each group. Maximum trigram
containment was below 0.106 against 526 available strings and within
the new group. Previous archive gaps remain.

All 48 outputs finished. Dotti reviewed the 34 distinct changes in
random order without arm or detector labels. This was an AI review.
It found no substantial structural improvement. Flags in diagnostics.py
only highlight possible issues. For example, case 15 moves a source
into subject position and preserves the attribution despite a flag.

| Group | Model | Copies | Lexical edits | Preserved | Uncertain | Changed | Qualified |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | Base | 0 | 12 | 1 | 2 | 9 | 0 |
| Previous | Focused | 6 | 6 | 3 | 2 | 1 | 0 |
| New | Base | 1 | 11 | 4 | 2 | 5 | 1 |
| New | Focused | 7 | 5 | 4 | 1 | 0 | 1 |

The adapter preserved four edits in Portuguese and three in English.
Base preserved one in Portuguese and four in English. Median normalized
word sequence distance on the new set was 0.271 for base and zero for
focused. The adapter traded editing coverage for fewer observed errors.
These small groups cannot establish a population rate.

Pangram web measured 12 new originals and 31 distinct edits. The
12 previous controls reused their prior measurements. Three base edits
(14, 17, 23) were under 50 words and count as failures. Exact copies
inherit the source label only for display. Both arms qualified solely
on case 15, already 100% Human before editing. Base case 6 reached
100% but changed a hypothetical intention and added a causal relation.
Focused case 3 lost explicit attribution. No verified new crossings.
Neither arm establishes the requested 95 of 100. Keep these inputs out
of future confirmation. Prioritize fidelity of substantive revisions
over further increases in editing pressure on the same micro-edits.
