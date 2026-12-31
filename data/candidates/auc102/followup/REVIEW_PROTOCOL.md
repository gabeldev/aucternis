# AUC-102: individual-pair intake and hosted-processing gate

Protocol version: 2026-12-31. This follows the
[metadata-only source review](../SOURCE_REVIEW.md). It is a research/data
handoff, not a release authorization, legal opinion, or GPU preflight.

## Evidence requirements for each pair

The private intake ledger is one row per candidate pair, including rejected
and pending candidates. `intake-ledger-template.csv` is a deliberately blank
schema to fill only in an access-controlled location. The CSV is review-stage evidence, not the executable frozen-release ledger;
map approved records and their evidence references into the
[Codex pilot-intake schema](../../../../docs/pilot-intake.md) only after scope
and split approval. Never commit populated
rows, underlying texts, contributor identifiers, consent records, hashes or
locators of held-out test examples to the public repository.

- Both original and revision need independently captured, immutable evidence:
  exact edition/revision, publication chronology, archival or publisher
  source, acquisition date and fingerprint, extraction coordinates, and
  evidence that these were genuine human states of the same document.
  Historical author identity may be established by credible catalog and
  primary publications before generative AI; a period alone does not
  attribute an edit to a particular author. An account name, revision event,
  crowdsourced attribution or detector score is not proof of a human edit.
  If the editor is not verifiable, reject the human-edit classification.
- Use `human_edit` only when the two observed states are attributable to
  verified human writer/reviser(s) and the textual change is actually
  editorial. Use `human_keep` when a verifiably human passage is reused
  unchanged as an intentional no-edit control. A human reference with a
  constructed input is not a genuine human draft/edit pair. Separate
  unexplained spelling or compositor/transcriber variants from author
  revision; exclude fact updates, changes to plot/claims, translation,
  content addition, and revisions where facts or meaning cannot be reviewed.
- Evaluate rights separately for each state and its particular edition,
  transcription and editorial additions. A source dataset's software license
  is not automatically the license for constituent passages. Record actual
  supporting legal terms or consent, not only a license label. Historical
  public-domain works require evidence of author/editor/translator identity,
  applicable dates and jurisdiction. Do not infer permission from a file
  being downloadable. Exclude protected or unclear material rather than
  assume a training exception. Preserve attribution and notices wherever
  applicable, and keep downstream model release rights separate.
- Per pair, use distinct tri-state decisions `approved`, `blocked`,
  `pending` for (1) local training, (2) processing on hosted Colab/Drive,
  (3) text/record redistribution, and (4) privacy. A hosted-processing
  approval requires the texts to permit the intended copying/processing
  by a cloud provider and any consent to cover that environment; a local
  research-only permission is not interchangeable. Explicitly indicate
  any restrictions, whether commercial use or weight publication remains
  unresolved, and their evidence. Nothing in this record approves actual
  upload, runtime start or a GPU budget.
- Conduct a private content and metadata review. Reject personal, medical,
  financial, confidential, identifiable or otherwise sensitive material,
  unknown contributors, unsupported consent and unsuitable revision intent.
  Cataloged historic authorship is provenance, not permission to include
  living persons' data. Pseudonymize contributor groups in the private
  training manifest; preserve attribution in controlled evidence when it is
  required. Do not redact away meaning-changing parts merely to admit rows.
- Keep human reference, hybrid and constructed provenance distinct. Only
  independently verified human references with rights cleared qualify for
  the proposed training/validation pilot. Controls are measured separately
  from edit pairs and cannot satisfy the genuine-edit requirement.

## Independent split gate

The unit of independence is the connected component under author **or**
editor, underlying document, work/edition/translation **or** source family.
A person editing multiple documents links those documents. An archive or
dataset contributing to more than one split is a source-family leak for this
pilot. Retain canonical group IDs, not renamed substrings of one collection.
Partition entire connected components before seeing model outputs; retain
all candidate evidence privately, exclude previous exposed records from a
new sealed test, check exact normalized and near-duplicate text across
splits, and document unresolved author aliases.

Report counts of distinct writers/revisers, documents, source families,
genuine edits and keep controls in each language and split. Historical
Brazilian Portuguese can be identified as PT-BR by original work provenance;
historical orthography is a register, not a modern grammatical mistake.
PT-PT must not be counted as a PT-BR substitute. A single small historical
sample cannot estimate contemporary performance. Until both languages have
eligible genuine edits in every split and the controls/independence gates
are reviewed, the AUC-105 training release remains blocked. A tiny approved
subset may be kept for private evaluation or source audit, not represented
as a full corpus.

## Service and rights references

- [Google Colab FAQ](https://research.google.com/colaboratory/faq.html):
  notebooks are stored in Drive, and sharing notebook content may expose
  code, text and saved outputs. Colab VMs and Google Drive are hosted
  processing, not local execution. If a later authorized run is approved,
  keep data and outputs separately restricted, omit notebook output,
  avoid generative-AI features receiving corpus text, and never include
  private examples in console logs or public notebooks.
- [Google Colab additional terms](https://research.google.com/colaboratory/tos_v6.html)
  and [Google Terms of Service](https://policies.google.com/terms): use of
  third-party content requires an applicable right; hosted copying does
  not resolve content rights and other integrated services may have
  separate terms. Check the applicable terms at actual launch.
- [Creative Commons guidance for AI training](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/)
  and [CC licenses](https://creativecommons.org/share-your-work/use-remix/cc-licenses/):
  license conditions including attribution, commercial-use and share-alike
  constraints can matter to training and artifact distribution. Do not
  automatically approve CC-licensed corpora from a repository badge.
- [Brazil Law 9,610](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm),
  Art. 41, and [US Copyright Office copyright overview](https://www.copyright.gov/what-is-copyright/):
  check applicable author and edition term, rather than applying one
  jurisdiction's public-domain notice globally.

For newly volunteered samples, obtain affirmative consent from the author
and any separate reviser, covering both exact states, local research
training/evaluation, named hosted provider processing, whether dataset and/or
model artifacts may be publicly distributed, attribution preferences, and
withdrawal/pre-freeze policy. Keep the consent artifact outside GitHub;
a record counts only after the corresponding rights and privacy review.

No dataset raw text, external detector submission, cloud upload, or GPU
operation is part of this protocol.
