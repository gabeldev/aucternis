# English primary-revision sourcing follow-up

Status: **three manually screened candidate pairs, unallocated, not a sealed set**.
These are historical local manuscript revisions attributed to Walt Whitman and
verified against the Walt Whitman Archive's TEI, not machine-made corruptions.
The three pairs represent two original documents but exactly one author/editor
family. They cannot be divided across splits. No claim of generalization from
these records, and no model training or external transfer occurred.

## Provenance and rights findings

- The [Walt Whitman Archive rights policy](https://whitmanarchive.org/about/conditions-of-use)
  and [encoding guidelines](https://whitmanarchive.org/about/encoding-guidelines)
  identify original texts separately from markup. Each selected item explicitly
  states original text public domain and encoding/notes CC BY 4.0; the
  [license](https://creativecommons.org/licenses/by/4.0/) allows reuse and
  adaptation subject to attribution, license notice and disclosure of changes.
  The archive notes permission for page images is limited; no images are included.
  Manuscript evidence, repository revision, source hashes, responsible hand,
  contributor attribution and both exact local states are retained privately.
  The author died in 1892; the original public-domain assertion is item-specific,
  not inferred solely from date. Brazil life-plus-70 economic-rights term is
  supported by [Law 9.610, art. 41](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm).
- One candidate is a historical fiction sentence. Two are historical aphoristic
  passages in an author's composite manuscript. All use manuscript additions or
  deletions attributed to the documented author hand, preserving the surrounding
  text and historically chosen punctuation. They are not modern grammar labels.
  The scope is a local textual witness, not a reconstruction of an entire draft.
  A machine check reconstructed each local state from the encoded insertion/
  deletion and confirmed both strings. The screening excluded ambiguous choices,
  illegible changes, unknown hands, sensitive political/religious/personal
  material, substantive changed facts and punctuation edits with unclear spacing.
- Source intake and publication permissions remain distinct. Private local
  training/evaluation is supported by the item rights subject to attribution;
  hosted Colab ingestion is a separate operational decision: only the
  rights-cleared text, provenance/attribution manifest and license notices could
  be transferred after root approval; no transfers, GPU runs or artifacts
  published. Do not release raw records, hashes or locators in the public repo
  at this stage, even though the original license allows text reuse.
- For context, the [Shelley-Godwin Archive](https://shelleygodwinarchive.org/about/)
  supplies excellent material provenance of Mary and Percy Shelley manuscript
  revisions. However, the metadata-only CC0 waiver and the broad site
  CC BY-NC-SA notice do not clearly establish an exact permissive license
  for the selected individual surface transcriptions. The unpublished
  manuscript term may also need adjudication. It is blocked pending more
  precise rights evidence; manuscript metadata is not enough.
- [JFLEG](https://github.com/keisks/jfleg) has a documented editorial
  correction process but a CC BY-NC-SA 4.0 restriction. It is not cleared for
  this potentially general-purpose training/public model. Learner consent,
  original-source terms and split independence also require review.
  No JFLEG records ingested.

## Counts and disposition

Metadata and targeted XML screens: 56 distinct Whitman item requests, 42
returned documents; 14 requests did not return a published source file.
Those are discovery counts, not pair counts. Three selected candidate pairs
were checked against the two pinned source XML files. Sixteen Shelley-Godwin
manuscript pages were downloaded privately for source/rights review but
excluded at licensing gate. No synthetic edit is counted here.

Do not allocate these three pairs to any final split yet. Author, source,
editor, document and work-level deduplication against all legacy/future
training material is still required. In particular, no Whitman name match in
old dataset metadata cannot establish no textual overlap: independently
compare text hashes and near-duplicate metrics before using the family.
At maximum this is a tiny historical candidate family, not a balanced EN
corpus; modern English, proofreading, no-edit cases, and diverse independent
human author/editor families remain missing. More rights-reviewed contemporary
editorial data is necessary before a credible train/validation/test split.
