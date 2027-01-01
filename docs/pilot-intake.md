# Corpus intake and training export

Run the intake check locally on the exact release proposed for the first
bilingual Colab pilot. Keep drafts, references, evidence, and the sealed test
locators in access-controlled storage. Neither the ledger nor test locators
belong in a public repository.

## Record decisions

For every pair, record the immutable draft and revision locations, their
provenance, and evidence for each applicable permission. Reviewers should
compare the two texts in context for meaning, factual and citation changes,
register, attributable editing intent, and signs of imported or generated
material. A public user account alone does not establish human authorship.
For an unchanged control, verify the human reference and the decision to
preserve it. Keep constructed cases in the engineering smoke suite.

Check rights for the actual draft and revision, including upstream components,
credit and attribution obligations, and the planned transfer to Drive and
processing in Colab. Maintain a separate redistribution decision. For example,
CC BY 4.0 permits covered material to be shared and adapted subject to
conditions, while third-party rights and privacy still require review.
[Creative Commons BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en).

Inspect both text versions and metadata for personal or sensitive information,
private quotes, embedded credentials, and re-identification risks. Keep
contributor evidence restricted and use the same opaque contributor ID across
editorial roles and releases. Group a work and its editions, translations and
shared source collections using consistent source-family IDs. Record pending
or rejected cases privately and exclude them from the frozen release.

## Private ledger schema

The JSON has `schema_version` set to 1, the `corpus_fingerprint` from the
corpus audit, and a `pairs` object keyed by corpus record ID. Supply these
fields for each pair.

| Field | Required value |
| --- | --- |
| `draft_evidence`, `revision_evidence` | Local evidence references for the two text states and their provenance |
| `rights_evidence` | Reference to the review of permissions and applicable terms for both states |
| `privacy_evidence` | Reference to the review covering both states and associated metadata |
| `contributors`, `source_families` | Nonempty arrays of opaque grouping IDs. Include authors and editors in the contributor namespace. |
| `decision` | `approved`, `pending`, or `rejected` |
| `human_revision_verified` | Boolean covering the verified human edit or verified human unchanged control |
| `privacy_approved` | Boolean covering the scoped use of the pair |
| `colab_training_approved` | Boolean for train/validation processing in Colab |
| `sealed_evaluation_approved` | Boolean for the planned sealed test use |
| `redistribution_approved` | Boolean tracked independently of training or test permission |

```sh
aucternis pilot-intake --manifest private/pilot/manifest.json --records private/pilot/records.jsonl --ledger private/pilot/review-ledger.json
```

The command checks coverage, fingerprints, consistent permissions, and
author, document, contributor, source and source-family isolation. Each split
must contain a reviewed edit in English and Brazilian Portuguese. Output
contains counts and fingerprints only. The evidence references and approvals
are assertions supplied by reviewers. The command cannot establish rights,
inspect consent, or verify a person's identity. Before launch review the
underlying evidence independently, retain the local intake summary and
use its exact corpus fingerprint in the notebook. The release reviewers must
also confirm enough independent examples for the intended pilot and configure
the sealed evaluation access before opening a GPU session.

## Export the Colab bundle

After validation, run the same command with `--colab-bundle private/colab-bundle`.
Copy that directory to `MyDrive/Aucternis/colab-bundle`. It holds train and
validation records, the corresponding manifest entries, and an aggregate
receipt. The manifest's source and evidence URLs are replaced by a link to this
protocol. Retain the original manifest, rights obligations, reviewer ledger,
and test records locally. Follow the underlying license terms for cloud copies
and keep required attributions in the approved private storage.

Set the notebook's `EXPECTED_FINGERPRINT` to the original corpus fingerprint.
CPU preflight then checks that pinned value, the receipt, and the exported
bundle fingerprint. The receipt records a local audit and is unsigned. Use a
bundle from the designated reviewer and keep it private.
