# AUC-110 independent source check

This review assembled development candidates from revision histories and
original editions. No sample has been assigned to the sealed set or approved
as part of a frozen corpus. Private working evidence includes source versions
and per-pair evidence. This report contains aggregate results.

## English technical prose

For five proposed pairs, both changed lines were located in the accepted
revision and its first parent, then expanded to their surrounding paragraphs.
The license files matched byte for byte across the corresponding states.
Only original lesson or handbook prose was screened. No user profiles,
contact information, commit emails or whole documents were collected into a
training corpus. A simple pattern screen returned zero flags across the
selected paragraphs, which also received a manual scope check.

| Source family | Matched English pairs | Disposition |
| --- | ---: | --- |
| [CPython documentation](https://docs.python.org/3/license.html) | 1 | Documentation under PSF terms. Both changed-line attributions were linked to GitHub contributor accounts. Retain license and notice. |
| [Software Carpentry](https://swcarpentry.github.io/python-novice-inflammation/) | 2 | CC BY 4.0 instructional material. The Git blame records do not resolve both sides to contributor accounts. Establish individual provenance separately. |
| [The Turing Way](https://book.the-turing-way.org/) | 2 | [CC BY 4.0 prose](https://github.com/the-turing-way/the-turing-way/blob/main/LICENSE.md). Both changed-line attributions were linked to GitHub contributor accounts. Keep the full attribution and license notice with any approved copy. |
| [The Rust Programming Language](https://doc.rust-lang.org/book/) | 1 | A 2018 accepted community copyedit of original project documentation. MIT and Apache license files and the project copyright notice are identical between both states. Use the repository text under MIT and retain its notices. |

No contributor-account ID was shared between the confirmed line attributions
in these families. That check covers the changed lines only. It does not
resolve authorship of surrounding paragraphs, alias accounts, copied
material, or possible relationships between these communities. Treat every
source family as indivisible and resolve any shared source or contributor
before split allocation.

A follow-up mapped the entire extracted paragraphs on both sides of all six
English pairs to source-line history, including one additional contributor in
each of The Turing Way and Software Carpentry. Institutional and project rosters
corroborate named contributors, and the Rust book prose author and the editor's
pull request were tied to the exact historical states. The editor's commit is
unsigned. The public review, corresponding edit and acceptance predate 2022.
Retain Software Carpentry as a reserve while checking The Turing Way for source
and contributor independence. The communities have documented connections.
CPython, the Rust book and The Turing Way are the primary English candidate
families pending cross-language and legacy comparison and release review.
[Python developer guide](https://devguide.python.org/core-team/motivations/),
[Rust project roster](https://rust-lang.org/governance/teams/lang/),
[The Turing Way contributors](https://book.the-turing-way.org/afterword/contributors/all-contributors/),
[Carpentries community post](https://carpentries.org/blog/2023/08/celebrating-carpentries-workbench/).

## Brazilian Portuguese

- **Kubernetes SIG Docs.** Recovered two PT-BR prose revisions from the
  original 2021 localization review and checked that both revised paragraphs
  survived in the accepted merge. The before and after passages are already
  in PT-BR. Retain localized prose as a distinct genre and group it with
  Kubernetes upstream content. The historical draft and revision license
  files match and specify CC BY 4.0. The accepted merge changes formatting
  in the license without changing the grant. Git blame records resolve the
  changed lines to contributor accounts, and the merged review includes
  pre-publication editorial discussion and the CNCF CLA status. The edits
  concern grammar and sentence structure. Keep the attribution and license
  notices with any scoped cloud copy. No final split allocation was made.
  [Reviewed localization](https://github.com/kubernetes/website/pull/29645),
  [documentation localization process](https://kubernetes.io/docs/contribute/localization/).
- **Os Sertões.** Compared title pages and two complete geography passages
  directly in the 1902 printing and the 1905 corrected Laemmert edition, the
  last published in the writer's lifetime. Two small spelling and
  abbreviation changes preserve the geographic references and argument.
  The scanned editions and the selected prose support public-domain reuse
  of the published wording, including transcription for hosted processing.
  Keep edition and source attribution. Exclude scan imagery, archival stamps
  and modern apparatus. The evidence establishes the named author, publication
  history and human editorial period. It does not identify the individual
  responsible for each typeset change. Treat both as one historical family
  pending independent scope and provenance review. A separate facsimile
  shows named handwritten corrections from the same source family, but
  it does not tie the two sampled typeset variants to that hand.
  [1902 facsimile](https://commons.wikimedia.org/wiki/File:Euclides_da_Cunha_-_Os_Sert%C3%B5es_(1902).pdf),
  [1905 BBM catalog and facsimile](https://digital.bbm.usp.br/handle/bbm/5351),
  [annotated-facsimile evidence](https://www.academia.org.br/abl/media/ciclo.pdf#page=45).
- **Iracema.** Visually verified the 1865 first-edition title page in the
  National Library scan. The Casa de Rui Barbosa record gives 1870 based on
  the date of the postscript. The file request timed out, so the second
  witness's title page and paired text are unverified. No pair was counted.
  [1865 catalog](https://digital.bbm.usp.br/handle/bbm/4660),
  [revised-edition lead](https://rubi.casaruibarbosa.gov.br/handle/20.500.11997/7969),
  [study comparing editions](https://bib.pucminas.br/teses/Letras_SilvaED.pdf).
- **UFPA shell course.** One attributed 2022 text correction matched the
  actual before and after blobs. CC BY notices on another chapter refer to
  pre-existing material. Coverage of the locally edited passage remains
  unverified. Hold the pair with no hosted reuse decision.
  [Source repository](https://github.com/gbss2/UFPA_Disciplina_Shell_Script).
- **Other PT-BR routes.** The scoped changes in the inspected 2021 revision
  of [Programação II](https://igormcoelho.github.io/curso-programacao-ii/)
  amend syllabus content and formatting, so no copyedit pair was counted.
  [Introdução à Linguagem R](https://github.com/pedropark99/Introducao_R)
  declares CC BY 4.0 in the current README. The checked early README snapshots
  do not supply that notice, and no bounded editorial variant with clear
  license evidence in both states was established here.

## Hosted use and remaining coverage

Keep analysis and transfer decisions tied to the actual two source states.
CC BY reuse depends on its conditions and any rights outside the license.
Google's general upload terms require the right to provide the content.
The public-domain argument concerns the original published passages, not
new editorial material or third-party reproductions. Before uploading, review
all obligations, including notice and attribution, and keep the attribution
record with the scoped cloud copy.
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en),
[Brazilian copyright law](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm),
[Google Terms of Service](https://policies.google.com/terms).

Ten editorially plausible pairs were reconstructed across six families
(six English repository pairs, two PT-BR localization edits, and two
Brazilian printed variants). One additional UFPA course pair remains an
exact revision candidate with unresolved rights. These counts are leads
only. The current result
does not establish an independent approved edit in every language and
split, and AUC-105 remains on hold. No Colab upload or GPU run occurred
during this check.
