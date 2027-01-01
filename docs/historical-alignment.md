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
