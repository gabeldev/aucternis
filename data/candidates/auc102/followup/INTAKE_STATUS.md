# AUC-102 follow-up: evidence from individual candidate intake

**Result: AUC-105 remains blocked.** CPU evidence review completed; no GPU,
Colab upload, external detector request, checkpoint change, or training
occurred. This directory contains only aggregated evidence, source-level
rights references, and a blank ledger template. No raw candidate passages,
private identifiers, individual test hashes, or test locators are published.

| Lane | Measured result | Disposition |
| --- | --- | --- |
| English human revision | 3 independently reconstructed historical local author revisions, 2 documents, 1 connected author/editor/source family | Rights supported for local research with documented attribution; unassigned candidates, no training release, Colab and public release remain unapproved operationally. |
| Brazilian Portuguese human revision | 16 historical multiword substitution locators; 3 localized variants visually compared, of which one additional number correction matches the manuscript, one needs semantic review, one rejected for changed information | 0 cleared PT-BR genuine pairs; exact manuscript/modern apparatus rights, full sentence context, hand attribution and bilingual review unresolved. |
| Historical keep controls | 4 source hashes matched, 3 provisional controls (1 historical EN-US, 2 historical PT-PT) | Copyright basis supported in US/BR for private control review only. One source withheld for edition lineage; all controls remain unassigned, none substitutes for PT-BR or genuine edits. |
| Legacy identity controls | 116 rows across 61 distinct recorded author/work/source tuples | 0 admitted; original edition, rights and component lineage incomplete. |
| Sealed prior revision-event candidates | 2 metadata events | Both rejected for training and Colab: registered/anonymous account evidence cannot establish verified human identity or both states' rights/privacy. No locators disclosed. |
| Darwin source | 15 revision descriptions screened | 0 verified non-substantive before/after pairs; old dataset includes Darwin author labels. |

The EN candidates are genuine historical author revisions, not merely
public-account edits. Two pinned source XML hashes and six exact piece-of-text
hashes were independently rechecked. A separate legacy screen compared six
candidate texts against 39,397 records (45,392 text fields) across V4 pairs,
V5 primary pairs and the two passage pools: zero normalized exact matches,
zero complete-candidate substring matches and zero word-trigram containment
scores at or above 0.8 (max 0.3333). This is a bounded overlap check, not
proof against all legacy variants, semantic duplicates or base pretraining.
See [overlap aggregate](en-legacy-overlap-aggregate.json).

The prior proposed allocation assigned Project Gutenberg works to train
and validation. Under this stricter follow-up, the whole source family
must occupy one split, so all three controls are now unassigned; the prior
allocation is metadata only and cannot be used as a frozen release. The
three EN revisions also must remain together. Historical PT-PT does not
meet the PT-BR gate, and no fresh human test family is admitted. Separate
private, item-level evidence records and a restricted review-only English
bundle are preserved for the owner's audit; nothing is enabled for training.
The original AUC-102 manifest correctly remains unapproved.

## Next work for rights and coverage

1. For PT-BR, secure source-text and contributor rights for manually revised
   contemporary text (including original and revision, local research,
   hosted processing, privacy and separate publication terms). In parallel,
   confirm manuscript-specific reuse rights and independent full passage
   transcriptions for historical variants, with individual author/editor
   attribution; do not republish scans or modern apparatus.
2. Extend English sourcing to genuinely independent author/editor and
   archive/dataset components with similarly clear item-level rights.
   Include contemporary English and rights-reviewed controls as well as
   literary sources. A single author is not sufficient.
3. Independently review editorial/semantic quality and all scope
   permissions for every candidate, assign connected components together,
   freeze a fresh balanced bilingual test without revealing its locators,
   and document all counts. Only then may Codex perform the CPU data
   preflight and seek authorization for a GPU run. The current count of
   training-release records is **zero**.

## Evidence and reproducibility

- [Intake review protocol](REVIEW_PROTOCOL.md) and
  [blank per-pair ledger](intake-ledger-template.csv).
- [English historical source review](EN-revision-intake-summary.md).
- [Portuguese rights and manuscript review](PT_RIGHTS_REVIEW.md) and
  [aggregate genetic markers](genetic-aggregate.json).
- [Historical keep controls aggregate](controls-aggregate.json).
- [Darwin source screen](DARWIN_SOURCE_NOTE.md).

The assessed texts and evidence ledgers stay in private coordination
storage. Start with `PYTHONPATH=src python data/candidates/auc102/check_candidate.py`
to verify the original fail-closed candidate manifest; the follow-up
aggregates document observed screening results, not admitted records.

The [pilot intake check](../../../../docs/pilot-intake.md) on current main
is reserved for a frozen, approved release. The candidate ledgers are not
that schema or a manufactured passing package; no corpus preflight success
is claimed.
