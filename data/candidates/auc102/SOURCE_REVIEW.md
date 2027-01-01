# AUC-102 — provenance review and independent bilingual candidate allocation

**Status: gated / NOT a corpus release.** 2026-12-31. No third-party text, private document paths, personal identifiers, trained weights, or external test passages are included in this public report. No new training run is authorized by this review. All source approval flags are false; zero records were admitted for training or redistribution. Candidate source metadata can be committed on its own.

## 1. Legacy material inventory (metadata only)

| Artifact class | Rows | Train / validation / test | Notes |
| --- | ---: | --- | --- |
| V4 editorial pairs | 3,687 | 3,167 / 260 / 260 | 2,077 CoEdIT, 1,477 PorSimplesSent, 133 constructed by AI (109 revisions + 24 identity). EN 2,132, PT 1,555. No explicit original document/author/source identifier in these rows; not release-ready. |
| V5 primary editorial pairs | 2,308 | 1,900 / 180 / 228 | 1,154 each language; 2,192 constructed drafts against historical references and 116 keep controls; not 2,308 independently human-edited drafts. |
| V5 pilot | 504 | 434 / 24 / 46 | 252 each language; overlaps other V5 versions, not additive. |
| V5 exploratory batch | 574 | 504 / 24 / 46 | 287 each language; includes pilot plus constructed additions, not additive. |
| V5 reversible proofread supplement | 368 | 368 / 0 / 0 | 184 each language, constructed mechanical errors against historical references. |
| V5 English passage pool | 18,125 | 12,684 / 2,377 / 3,064 | passages, not human edit pairs |
| V5 Portuguese passage pool | 15,277 | 12,176 / 1,404 / 1,697 | passages, not human edit pairs |
| Legacy bilingual references | 1,666 | 1,396 / 80 / 190 | 833 each language, references rather than human revision pairs |
| Legacy CoEdIT raw subsets | 70,783 | 69,071 / 1,712 / — | lineage and usage rights not established at row level |

English and Portuguese V5 passage pools total **33,402**, not 38,000 verified editorial pairs. Do not sum overlapping experiment copies. Metadata has no cross-split equality of the recorded author/group/work/source URL labels within each V5 artifact (main: 56 author labels, 67 groups, 91 work labels, 93 URL labels); V4 records 2,274 group labels without observed crossing. This does not establish global identity or text-level deduplication, and V4 lacks explicit author and source labels. These observations do not certify rights, human edit provenance, privacy, or independence from pretrained model data.

## 2. Source-by-source rights and provenance

| Source | Evidence and disposition |
| --- | --- |
| Project Gutenberg | [Catalog policy](https://www.gutenberg.org/policy/collection_development.html), [license](https://www.gutenberg.org/policy/license.html), [permission guidance](https://www.gutenberg.org/policy/permission.html). US public-domain status is item-specific; trademark/header/footer terms are distinct. Check work, edition, any introduced editorial material and actual jurisdiction independently. The four proposed works have item-level US public-domain notices and authors who died before 1956. [Brazil Law 9,610 Art. 41](https://planalto.gov.br/ccivil_03/leis/l9610.htm) specifies the ordinary 70-year post-mortem term counted from the following year's January 1; [US Copyright Office](https://www.copyright.gov/what-is-copyright/index.html) explains US terms. This is supportive evidence, not release-wide legal clearance. Attributions and source notices should survive ingestion even where the underlying text is public domain. |
| Wikimedia | [Wikimedia developer guidance](https://foundation.wikimedia.org/wiki/Legal%3ADeveloper_app_guidelines) and [CC BY-SA 4.0 legal code](https://creativecommons.org/licenses/by-sa/4.0/legalcode). Historic revision metadata is accessible via official MediaWiki APIs. Text reuse generally requires attribution, indication of changes, relevant license notice, and ShareAlike on adaptations; imported third-party material may be separately restricted. Do not declare all pages or revisions automatically eligible. Reserve this entire collection for external test; no train/validation input from this family. Pseudonymous or anonymous accounts do not establish human identity. Never publish IPs or editor IDs. |
| PorSimplesSent | [Original author repository](https://github.com/sidleal/porsimplessent), README blob b6f273d47377a891aac41aa60b867fd493435f17 declares CC BY 4.0; [primary paper](https://aclanthology.org/C18-1034/) describes manually constructed aligned simplification corpus and 4,888 pairs in one scenario. The repository-level license is positive evidence for the compilation but cannot alone clear underlying third-party source text and any independent rights. Source-text ID is available in original data; restore original documents, provenance and annotator/editor grouping, check original publication rights before admission. Simplification may legitimately change register or amount of content and must not be labeled generic copyediting. No legacy rows automatically approved. |
| CoEdIT | [Original repository](https://github.com/vipulraheja/coedit), README blob fab5d3ce7cf717057f36c26f7af3892b0979fde9, [paper](https://arxiv.org/abs/2305.09857). Maintainers explicitly excluded approximately 13,000 training and 1,500 validation examples due to licensing restrictions; this does not make every remaining source independently cleared. Existing local schema lacks upstream work and author identities. Identify the actual component datasets and original texts and their terms. Keep blocked. |
| IteraTeR | [Original repository](https://github.com/vipulraheja/iterater), Apache-2.0 LICENSE blob 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64, [paper](https://aclanthology.org/2022.acl-long.250/). Repository code license cannot grant independent rights to source papers or news articles. Screen edit intent, verify upstream revision license and author groups; retain a source-level provenance trail. Blocked pending row-level rights review. |
| CoAuthor | [Project](https://coauthor.stanford.edu/), [paper](https://arxiv.org/abs/2201.06796). Event history can distinguish model suggestions, user acceptance, and human editing. Participant consent and appropriate text rights require separate confirmation for training, public dataset, and evaluation. No data intake in this review. |
| RAID | [Original repository](https://github.com/liamdugan/raid), [primary paper](https://aclanthology.org/2024.acl-long.674/). Benchmark source texts and artifact terms need separate checks; reserve for provenance diagnostics, never use detector scores to select or train editorial outputs. No data intake. |
| arXiv | [Official license choices](https://info.arxiv.org/help/license/index.html). Verify exact paper/revision license and exclusions: access does not imply adaptation or redistribution permission. Exclude revisions that add facts or change scientific conclusions. |
| Private or volunteered material | Explicitly distinguish training, private evaluation, publication and external model/service processing consent; preserve ownership and identity. Existing personal documents and private user-provided texts stay out. No data export or admission. |

## 3. Independent candidate allocation

The accompanying candidate manifest follows Aucternis Manifest schema v1; every approval flag is deliberately false. Four public book editions (retrieved on 2026-12-31 UTC) were identified and independently downloaded in memory from their exact canonical plaintext URLs; their complete source bytes were SHA-256 fingerprinted. Both standard Project Gutenberg start and end markers were present. Four author-name checks against legacy V5 passage/reference author labels and earlier bilingual references found no normalized substring overlap; spelling aliases and text-level leakage still require review. The candidate allocation separates a work/edition and its author into exactly one internal split:

| Internal split | PT source | EN source |
| --- | --- | --- |
| Train | Teófilo Braga, *As theocracias litterarias* | Henry David Thoreau, *Walden, and On The Duty Of Civil Disobedience* |
| Validation | Hemetério Arantes, *Ramalho Ortigão* | Francis Bacon, *The Essays or Counsels, Civil and Moral* |

Locale qualification: Braga is a Portuguese author (PT-PT historical prose); Arantes is a historical Portuguese-language candidate. This is language coverage, not a balanced or verified PT-BR pilot. A separate contemporary PT-BR collection and qualified reviewers are required before claiming Brazilian Portuguese performance.

Collection-level sharing: all four books are from Project Gutenberg. Their work/author/source identities are distinct (not re-labeled fragments of one work), but this is **not collection-level independence**. The external holdout is a distinct family: historical Wikimedia editorial revisions. Exact candidate test revision IDs, parent IDs and content fingerprints were recorded in a separate local holdout locator file not intended for publication. For two candidate source pairs (one per language), the official MediaWiki revisions API confirmed true parent-child relationships and distinct content SHA-1 hashes, historical timestamps before 2020, and one changed line each. The English candidate is a registered-user punctuation change; the Portuguese candidate is an anonymous-account wording change with possible factual nuance requiring review. These are genuinely published historic revision events, not editor outputs fabricated by Aucternis, but **human identity, privacy and license clearance are unproven, and zero pairs are admitted**. Attribution requirements should be met if later lawfully released; don't publish editor IDs or IP addresses.

Historical works are human reference candidates and preserve voice / identity controls. Constructed corruptions of reference passages are not observed human edits: label their inputs constructed and keep references human only after establishing authorship. A genuine human-edit corpus requires original independently verified human-authored draft and revision, provenance records, and rights/consent. PorSimplesSent supplies a serious Portuguese candidate for supervised human revisions, but original-source rights and grouping are still unmet. The English IteraTeR candidate faces analogous conditions. Do not claim contemporary cross-lingual literary performance from historical prose alone.

## 4. Intake, split, and holdout checks to run before AUC-105

1. Resolve work/edition, text rights, all relevant jurisdiction and any required attribution/ShareAlike. Clear training and redistribution separately; retain documentary evidence and perform a privacy review. Keep rights and source terms versioned.
2. Download exact pinned bytes; reject hash changes. Remove only source wrappers/paratext that are explicitly identified; never normalize historical orthography silently. Preserve byte hash and extraction offsets. For public references, keep only legitimate non-sensitive paragraphs; unit of reference is actual passage, not a claimed new authored edit.
3. Use at least author/document/source grouping and a transitive component over contributor, underlying work, translation, edition and original source; group aliases across languages and versions. Entire Wikimedia collection goes to external test. Do not include private test locators in training/code handoff. Audit historical sources against prior V4/V5 text (with permission) plus exact normalized and cross-split near-duplicate detection. Source pinning and candidate allocation alone do not establish independence from the original base model.
4. For revision pairs, inspect before/after privately, screen all material for factual drift, content addition, source injection, undisclosed copied prose, vandalism, bots and AI authorship uncertainty. Keep reviewer decisions and document-level linking; do not rely on edit-summary keywords. Count identity and real human revisions separately. Use dual review of meaning and voice. Never optimize for detector score.
5. Only after these gates set flags for specific approved scope. Keep test texts sealed and used only for fixed evaluation, not prompt development/tuning. The corpus's actual loader rejects unknown/unreviewed sources; audit checks exact and near duplicates on real records when available. Maintain explicit platform-level archive holdout and author/source-component partitions. Add a source-family attribute or external sidecar because schema v1 differentiates work IDs but not collection families.
6. With sufficient cleared real pairs in both languages, run the project CPU preflight, validate the frozen split, then consider credit/GPU authorization. No training launch from this candidate inventory.

## 5. Verification

Offline command (from Aucternis checkout): `PYTHONPATH=src python data/candidates/auc102/check_candidate.py`. Executed with actual repository source and installed Pydantic. Result: PASS for manifest schema, all-gates-false, group allocation and explicit unreviewed-source sentinel rejection. Four unique source/work/author groups, one source per language per internal split, two gated independent-family external test revision candidates. Real corpus audit on actual examples remains intentionally blocked because no data release was authorized and no source is yet cleared. No GPU, external detector submission, or publishing of source texts.

**Recommendation:** AUC-102 provenance review and candidate allocation are complete, but the acceptance requirement for an admitted independent bilingual human-edited corpus has not been met. Keep AUC-105 data dependency blocked. Commit this report/metadata/check only; never copy the separate private holdout locator folder to a public repository.

## Follow-up intake

See [individual-pair intake evidence](followup/INTAKE_STATUS.md) for the stricter
source-family holdout rule, per-pair scope protocol, and measured EN/PT-BR
candidate screening. The manifest remains deliberately unapproved.

A separate [PT-BR technical-source collection](technical/INTAKE_STATUS.md)
reports three distinct rights-supported candidate families and 11 observed
editorial pairs, all unassigned and still outside the frozen release.
