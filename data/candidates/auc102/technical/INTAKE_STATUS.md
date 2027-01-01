# AUC-102: original technical PT-BR revision intake (2027-01-01 UTC)

**Eleven genuine, rights-supported PT-BR revision candidates in three
independent candidate source families.** This is a meaningful advance over
the previous round, when no original PT-BR revision had passed source
rights and provenance review. It is not a frozen bilingual release, and
the model training gate remains closed pending Codex's independent
verification and role allocation.

| Source family | Actual editorial pairs | Rights of selected text states |
| --- | ---: | --- |
| [Curso-R](CURSO_R_REVIEW.md) | 8 | MIT licenses including associated documentation, exact parent and child license bytes checked; preserve notice. |
| [REAMAT](REAMAT-technical-intake.md) | 2 | CC BY-SA 3.0, exact parent, child and origin states checked; retain credit and license; downstream share-alike review. |
| [Storopoli course material](STOROPOLI.md) | 1 | CC BY-SA 4.0, both selected 2021 states checked; earlier unlicensed origin used only as provenance. Retain attribution, changes and license; downstream share-alike review. |

All eleven are observed before/after prose changes from human editorial
history dated 2016–2021, not generated corruptions or unchanged controls.
The 8 Curso-R rows include spelling, grammar and local clarity revisions.
The other three are typo corrections with technical meaning preserved.
One source family can contain several authors, chapters, notebooks, or
editions, but must never be split across roles. The selected contributors
are supported by named book/course attributions, exact Git origin/editor
records, and independent institutional or author evidence. This is
historical evidence, not a cryptographic assertion for every original
line/author.

For all three eligible-candidate lanes, the actual text grants cover
copying/adaptation and provide a documentary rights basis for local and
hosted research subject to the license conditions, private operational
authorization, and provider terms. In particular the BY-SA terms are not
NonCommercial; do not ignore share-alike, attribution or notice
requirements. Any downstream model publication requires separate review;
no public release or upload was authorized or performed.

## Evidence checks and coverage

- Exact text/source hashes independently verified in the private ledgers.
  Cross-family normalized selected contributor IDs have no observed shared
  IDs; normalized exact pair-state overlap across the three source
  families was zero; zero cross-family trigram Jaccard scores at or above
  0.8 (maximum 0.027). See [family isolation proxy](family-isolation-aggregate.json).
- All 22 candidate states were screened against 39,397 legacy rows
  (45,392 text fields across four prior V4/V5 artifacts). Zero normalized
  exact matches, zero complete normalized candidate substrings and zero
  word-trigram containment scores at or above 0.8 (maximum 0.125).
  [Aggregate](ptbr-overlap-aggregate.json). This is a bounded screen and
  does not establish independence from unseen legacy material, aliases,
  semantic duplication or base-model pretraining.
- Three distinct candidate Portuguese families are enough to propose one
  whole source family in each of train, validation and test, subject to
  independent verification of the full credited contributor groups and
  corpus-wide source lineage. No family role or per-item locator for
  potential test material is disclosed here. The candidates are currently
  **unassigned**; no test set has been frozen. Do not treat 11 pairs as
  a balanced or statistically adequate evaluation.
- [Other sources](BLOCKED_SOURCES.md) were screened and excluded or held:
  no permissive historical text license for AER/Manual, no original
  pre-2022 PT-BR lessons in Programming Historian, and exact passage
  authorship unresolved in Para Todxs despite named suggested corrections
  and permissive license. None of these contributes to the 11.
- Codex's [independent source screen](../INDEPENDENT_SOURCES.md) reports
  English CPython, Software Carpentry and The Turing Way development
  candidates. Verify original individual author/editor evidence and all
  scope approvals independently; account resolution alone is not sufficient.
  Do not recycle Whitman as an independent new test or assume a pending
  English family is cleared. Three eligible bilingual source components per
  language and cross-language identity/translation/source-family isolation
  must be satisfied across the final corpus.

## Handoff and next gate

An access-controlled local owner-review bundle holds the 11 exact
before/after states, source/revision/origin evidence, license snapshots,
rights decisions, group IDs and checksums. Nothing has been uploaded,
including no Library/Drive upload of this round's text bundle. Only
aggregate research files go into this PR. Codex should access the private
workspace through the authorized local handoff, independently verify rights,
identity, aliases, overlap and the prospective split, convert approved
records into the [intake schema](../../../../docs/pilot-intake.md), freeze
the corpus and withhold its sealed test from the exported train/validation
bundle. No actual test locator or candidate source hash is published here.

AUC-105 remains blocked until the complete bilingual intake passes.
If the small Portuguese families and independent English families pass
the private gate, they may support a tiny engineering feasibility pilot;
they cannot support a statistically reliable bilingual literary quality
claim. No GPU, training, hosted transfer, detector call, or checkpoint
modification was performed. There are zero frozen/admitted records.
