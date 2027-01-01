# AUC-102 technical source intake — Curso-R (PT-BR)

**Outcome: eight rights- and provenance-eligible original human edits, private and unassigned.** No GPU run, no external submission, and no publication. This is a data-rights and provenance decision, not execution approval. The public report intentionally excludes original/revised prose, per-pair histories, locations, author-by-pair assignments and line hashes.

## Source and authorization evidence

- [Original book source repository](https://github.com/curso-r/livro-material): `livro-material` contains the R Markdown authored chapters and generated book. This is the canonical source of the original works, not a downloaded copy of other people's tutorials.
- [Published book, Ciência de Dados em R](https://curso-r.github.io/livro-material/): explicitly describes all book content as open and free, in ongoing open revision, and names its nine human authors. It identifies the Brazilian educational group and the material as original courses/tutorials. The [2021 UNICAMP syllabus](https://www.nepo.unicamp.br/eventos/2021/ementa.pdf) independently cites the book and its author team.
- [MIT license](https://github.com/curso-r/livro-material/blob/master/LICENSE): copyright 2020 Curso-R and explicit grant covering both software and associated documentation files, including copying, modification, distribution and commercial use with the copyright and permission notice. The actual authored `.Rmd` book chapters are the documentation material within this repository. At each of the four selected 2021 commit transitions, both parent and child had the exact same license blob `e673df62c3083aa4e1aa4e556f19e68406f5415b` (license bytes SHA-256 `3f7cbe1d84dee09c771df0a22182754e6af2d8b7bb0b6e5b9a79fc0c5bfe125f`). The license was read at both historical states; no conflicting text-specific license was observed for the selected original instructional prose. Keep notices and source attribution with data. Exclude quotations, external figures, linked third-party content, snippets of other authors' code, references, people/contact details, and anything separately licensed. This review does not claim a blanket grant for every repository asset.
- [USP Extension course roster](https://cursosextensao.usp.br/enrol/index.php?id=2991) corroborates the real human teachers Beatriz Milz and Tereza Cristina de Oliveira Lacerda; [IME-USP's 2021 event](https://www.ime.usp.br/feira-usp-e-as-profissoes-2021/) independently identifies Tereza and Julio Trecenti. [CONRE-3 course roster](https://www.conre3.org.br/portal/intro_r/) corroborates William Amorim. [Julio Trecenti's own research/software bibliography](https://jtrecenti.com/software.html) explicitly lists the coauthors of the book. Identity evidence goes beyond a GitHub handle.
- At each selected parent state, GitHub's public blame data was queried and the returned raw source line digest compared against the exact local git object. The original blame commit's author identity was separately verified using the history metadata. Original authors and editors were mapped to named credited coauthors supported by the external institutional sources; no personal email addresses, usernames of unrelated contributors, or user identifiers are retained in the ledger. These are historical human authorship attributions, not a claim of cryptographic identity proof.

## Results and checks

| Item | Count |
| --- | ---: |
| Pre-2022 commits available in source history | 175 |
| Selected parent/child revision transitions | 4 |
| Selected authored source chapters | 3 |
| Distinct source families | 1 |
| Selected, reviewed, exact human-before/human-after pairs | **8** |
| Exact original-line hash + historical blame verification | 8 / 8 |
| Parent and revision license checked independently | 8 / 8 |
| Material semantic/factual changes in selected pairs | 0 observed |
| Personal or private text in selected pairs | 0 observed |
| Eligible private pairs with exact source states and preserved MIT notice | **8** |
| Assigned to train/validation/test | 0 |
| Training, hosted transfer or public release performed | 0 |

The editorial changes are deliberately small: spelling/typing corrections, grammatical agreement and article/preposition correction, and one local clarity/contrast phrasing adjustment. Unrelated changes in the same commits (software version updates, instructions added/deleted, code values, filename changes, third-party examples) were excluded. The chosen paragraphs/bullet sentences address technical concepts without sensitive personal facts, addresses or identifiers. Current software behavior may evolve; these are historical language-edit pairs, not authoritative current installation advice.

The private ledger contains exact source blobs, parent/revision commit IDs, raw and extracted line hashes, original-line blame commits, original human author and human editor IDs, document and family IDs, rights analysis and review decision. Exact parent and child source lines were preserved locally only after the rights and human authorship checks. Extraction removes only the presentation list/blockquote prefix and outer whitespace while preserving inline Markdown; both exact source lines and extracted text hashes are retained. All eight extracted original/reference hash pairs are distinct; source bytes and MIT license hash verified. No generated "humanized" text or detector-driven variant selection is involved.

## Scope, split isolation and next step

For these eight original documentation prose pairs, the source MIT grant supports **local research training** and **hosted computational processing such as Colab**, subject to preserving license notices/attribution where relevant and the platform's applicable terms. Redistribution of source excerpts and derivatives is also conditionally supported when the MIT copyright/permission notice is retained. These are rights eligibility findings, not authorization to initiate a run, transmit to another service or publish. Actual transfer or publishing is not performed, and all execution/publication flags remain false. The trained model artifact's license and downstream obligations need their own review.

All Curso-R materials belong to **one** source family and one shared author-group component (including credited coauthors). The three chapters and differing original/editor names are not independent source families. The eight pairs have no split assignment; retain them privately, and reserve the entire family in a single eventual role. Exact text should not reach other training/evaluation tasks until the parent project seals independent test data. No raw excerpts or pair locators in public reports; preserve independent holdout isolation and run exact/near-duplicate cross-source checks before actual admission. Count eight qualifying pairs, not 175 commits, and do not extrapolate this small technical dataset to general literary editing.
