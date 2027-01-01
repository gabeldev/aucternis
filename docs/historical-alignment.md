# Historical revision alignment

Only five training pairs combined a source of at least 50 words and
five or more word edits. This screen searches for longer revisions.

Pass two mappings of location IDs to private excerpts to
`aucternis.alignment.align`. Each later excerpt proposes the earlier
location with the most distinct shared word trigrams. Ignore trigrams
in more than five earlier excerpts. Require six anchors. Resolve
collisions by retaining the strongest proposal per earlier location.
Reject ties at both stages.

Require 50–105 normalized words per side, a length difference of at
most nine, SequenceMatcher similarity strictly between 0.68 and 0.94
with autojunk disabled, and five or more edits. Each changed span
counts the larger side. Spelling, contractions and OCR errors can all
inflate this count. Never infer authorship or fidelity from similarity.

- Portuguese. Overlapping OCR windows from the [1909](https://digital.bbm.usp.br/handle/bbm/4799)
  and [1917](https://digital.bbm.usp.br/handle/bbm/4808) editions of
  Lima Barreto yielded 94 alignments. Two additional preliminary matches
  raised concerns about causal inference (printed pages 116 and 90)
  and exclusivity (179 and 139) during visual inspection.
- English. [Gutenberg 177](https://www.gutenberg.org/ebooks/177)
  compared with chapters 2–18 of the 1907 New York edition of The American
  on Wikisource yielded 100 alignments. A chapter IV passage replaced a
  full name with a pronoun, reducing specificity in isolation.

These counts include overlapping windows. Both authors already occur
in training. Do not count these works as independent test families.
Keep attribution, text hashes and locations privately. Check rights,
provenance, privacy, factual equivalence and overlap before admission.

## Candidate intake

One [chapter XII paragraph](https://en.wikisource.org/w/index.php?oldid=13895617)
passed independent review with Dotti. The paraphrase changes the grammatical
subject but preserves the listener's lack of comprehension. Keep only this
paragraph. The adjacent text changes a family relationship. The match
shared 47 anchors and involved 11 word edits. Maximum trigram containment
was zero against the available current corpus, sealed material and previous
panels. The four historical legacy exports remain unavailable.

The private candidate now has 27 PT-BR and 15 English training pairs.
The export includes only these and four validation pairs. Local intake
and CPU tokenizer checks passed with 2,253 full and 575 focused training
labels and maximum sequence length 395. No new GPU run or detector scores.
Corpus fingerprint
`c8d6672ad67b2d7fe2c188d97e2b5ffc7caebba9184c39487873026775bb343f`.

## Contemporary Brazilian prose

The [PHP Brasil edit](https://github.com/php-brasil/Documentos/pull/33)
provides a useful boundary test. Comparing full changed lines gave 76
and 66 words with 12 edits. The first sentence of the earlier line was
outside the shared argument. The closing phrase also occurred in a
different list item. Restrict extraction to the independently verified
[original line 19](https://github.com/php-brasil/Documentos/blob/2d52b597b653345bdc2c739be7e84e885c4dfd76/_posts/14-08-01-2-3-Rules-About-Code.md#L19)
and [revised line 29](https://github.com/php-brasil/Documentos/blob/3a30456de5fef9876a4d0a51bb1cbefce63697c7/_posts/14-08-01-2-3-Rules-About-Code.md#L29)
before applying `bounded_excerpt`. Both span hashes agreed with Dotti.
The resulting `extent` was 68 and 66 words with only four edits.

Dotti rated the argument preserved with superficial improvement.
Both snapshots carry the same [CC BY 4.0 notice](https://github.com/php-brasil/Documentos/blob/3a30456de5fef9876a4d0a51bb1cbefce63697c7/LICENSE).
The excerpt contains no personal identifiers. Recorded attribution and
version URLs privately. Maximum trigram containment against available
splits and panels was zero. The four legacy exports were unavailable.
Retain as a light-edit candidate only. The 42-pair bundle is unchanged.
No detector or GPU was used.

## Reverse drafts, development only

Issue #34. A private sidecar adds 12 GPT inputs (5 pt-BR, 7 en)
to 42 train pairs with four unchanged validation pairs. All six
language and genre cells are represented. The targets are reused
human texts. No human is claimed to have edited these inputs.
The source IDs and notices remain in the private bundle.

Codex checked drafts against full references. Dotti checked six
proposition summaries, flagged medal scope and a possible inferred
motive. Omit the medal example and an ambiguous narrative, narrow the
telecom wording to the stated offer. Historical spelling and short
passages remain domain risks. No blanket clearance of unseen archives.
The maximum normalized trigram Jaccard was 0.00991 rounded up against
152 comparison strings including sealed texts, validation, development
and serialized panel rows. This cannot detect all semantic overlap.

Pass --drafts and --drafts-sha256 together with a verified intake receipt.
Private sidecar SHA256 a56aa3262bfe5cc8326a2334511540908429f10a211391d264d660cf5d770547.
The receipt covers the parents only. Review of derivative rights, meaning,
privacy and external holdouts must precede signing off the sidecar.
The loader rejects changes to the target, repeated parents, held-out
parents, unapproved sources, digest mismatch and lost anchors.

Compare fresh focused QLoRA runs, 20 steps each, seed 42, same model,
greedy decoding and 12 development drafts. CPU tokenizer preflight
found 575 vs 1192 focused labels per pass, 298 validation labels,
maximum length 395 of 512. Fixed steps do not equate supervised tokens.
Report copies, structural change and factual errors before any new panel.

### Matched development results

Both fresh Qwen3.5-9B NF4 runs completed on L4 with code b8c3076.
The unchanged publication prompt, greedy decoding, no thinking, seed 42,
left padding, six per batch and 384 new tokens were used in both arms.
The earlier 12 development inputs yielded 6 vs 10 lexical edits.
An additional development set was frozen before output inspection
(SHA256 c6ccabfffd40fbe3608bc3ce167e46d51e7be8801297061542a5239b34c20241).
It includes two fresh GPT scenarios per genre per language, 56–61 words,
maximum trigram containment 0.0878 rounded up across 491 prior strings
and within the set. Legacy gaps still apply. All 24 fresh outputs finished.

| Inputs | Seconds | Validation loss | Exact | Punctuation | Lexical | Preserved lexical | Changed | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 108.06 | 0.16563 | 5 | 0 | 7 | 6 | 1 | 0 |
| 54 | 104.62 | 0.21334 | 3 | 1 | 8 | 4 | 3 | 1 |

Adapter SHA256 in table order

- ef7f224c9f4e1241f9990d8a13ad29060c527c752be6b8d2fb0e3c1970addbc8
- 0d93215272372072fe92a56562f4d3e83a8af2ea75d45ac54c5a285b54e21d1a

Dotti reviewed the 15 unique changes blind to condition and detector.
This AI review found no substantial improvements. In Portuguese both
edited five lexically, with five versus three preserved. In English
two versus three were lexical and only one each was preserved.
In case 10 the control moved attribution intact while the augmented
model converted possible survey membership to a possible production
date. Both lost tentative wording and placement in case 12. Augmented
case 5 narrowed distribution to sending, judged uncertain.

Pangram web measured 12 original texts and 15 unique edits, 27 credits.
Only case 3 received Human, with 100% in both original and augmented
segments. Control copied it. Augmented dropped explicit attribution
to a notice, so neither qualifies. All other measured labels were AI.
Zero new crossings and zero qualifying edits in either arm. Do not
promote either to confirmation. Additional edit coverage did not
produce additional faithful edits here. Test longer contemporary
aligned inputs with explicit preservation of attribution, scope and
uncertainty before a new independent panel. Never select on detector output.

## Contiguous revision retrieval

Issue #34. The private scan used up to 35 page revisions per title
through October 2022, including registered adjacent contributors,
excluding obvious bots and revert tags. The 301 cached page queries
covered 191 Portuguese and 90 English Wikinews titles and 20 Portuguese
Wikipedia titles. There were 55 candidate hunks, 27 Portuguese and 28
English. Fourteen changed paragraph counts. These are retrieval counts,
not independent human endorsements or evidence of equivalent meaning.

The new changed_spans helper aligns changed blocks of one to four
paragraphs per side. It skips excluded material, requires matching
decimal token counts, 60–180 normalized words per side, at least eight
word edits and sequence similarity in [0.52, 0.94]. Review exact excerpts
separately. Numbers can change roles even with matching counts.

Two English news excerpts entered the private candidate. Both predate
the modern license transition and carry Wikinews attribution under
[CC BY 2.5](https://en.wikinews.org/wiki/Wikinews:Copyright).
Original revision identifiers and notices are in the private evidence.
One two-paragraph edit tightened a sports report. The excerpt ends
before a repeated word in the last sentence and measures 60 to 54 words
with 19 edits. The other combines a distance with the event it describes,
retaining a police attribution, 70 to 66 words with 10 edits. It is
a self-edit with a residual ambiguous modifier. Neither is a split or
merge of paragraphs. Historical edit summaries and contiguous versions
support human attribution without proving authorship independently.
Portuguese leads included changed geographic scope and removed alternatives.
No Portuguese addition from this scan. Prior archive gaps remain.

Private candidate SHA256 bed1243894dbd2ab8507d7c7902bec332cedff0f13d92a275564394227d18bbb.
The two additions had maximum trigram containment below 0.018 against
available comparisons. Export includes 27 pt-BR and 17 English training
pairs plus four validation pairs. No sealed data or model drafts exported.
ZIP SHA256 8182524ebd65a61a1f502305efef2f1914dc7bcc7fb7df24e44e2274e8055bed.
Local Qwen tokenizer check yielded 2407 full and 615 focused training
labels, 298 validation labels, maximum length 395. No GPU run.

## Open Source Guides review

Codex verified Dotti's English lead against both Git blobs and the
[public review](https://github.com/github/opensource.guide/pull/572).
The English pair uses the immediate parent and intermediate revision
4fba8232. The merge changed the contact wording again. Never identify
this target as the final merged passage. The excerpt has 95 and 104
normalized words and 44 aligned word edits. A separate fair report
was withheld because its proposed endpoints were nonadjacent and the
English representation of a quantity was ambiguous.

Screening 60 Brazilian narrative page histories yielded no accepted
pair. A separate Portuguese guide history scan had 163 non-merge
diff sections before November 2022. There were 29 candidate line
pairs, including formatting changes. Dotti independently reviewed two
shortlisted edits. A quantifier change remained uncertain. The accepted
instruction preserves the requirement to prepare before requesting
help, with 60 and 59 normalized words and four edits. It is a light
correction. Both guide excerpts carry collective Open Source Guides
attribution and [CC BY 4.0 notices](https://github.com/github/opensource.guide/blob/4fba8232b3949a9e8474005bd8055716ca90320e/notices.md).
Historical review activity and line origins were checked. Git identities
are not independently authenticated. Both languages share a training
source family. No additional independent evaluation data are claimed.

Maximum trigram containment against available comparisons was 0.02.
The private 46-pair candidate includes 28 pt-BR and 18 English training
pairs. Four validation pairs are unchanged. The export excludes all
test records. Full corpus fingerprint
7236c96c440c8794c2e90825c2f6fd25e9f7bf33370b96899adedbd158742dac.
Private ZIP SHA256
dc0dee85b88b90ddaad99f943414202f4b0536fd47df43f05d961c9b8a3b57c1.
Qwen tokenizer preflight measured 2605 full and 682 focused labels,
298 validation labels, maximum sequence length 395. No training,
detector measurement or new panel is implied by this intake.
