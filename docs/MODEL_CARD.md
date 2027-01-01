# Model scope

The public benchmark includes a [local configuration](reproduce.md) for
Qwen3.5-9B and [sample outputs](../results/smoke-1/qwen35-9b.json) on four
synthetic test cases. The repository ships evaluation and training code.
Obtain any model separately under its upstream terms.

## Intended use

Compare a proposed editor with an unchanged-copy baseline on Brazilian
Portuguese and English drafts. Review changes to attribution, uncertainty,
negation and register before relying on an edit. The tools cannot verify
claims against external facts or establish who wrote a text.

## Reporting a result

Record the model and tokenizer revisions, precision, decoding settings,
adapter parameters, dataset fingerprint and split sizes. Include failures,
copies and incomplete generations. Report findings separately by language
and genre. For reviewer instructions see the [editorial rubric](editorial-rubric.md).
