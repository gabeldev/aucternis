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

## Limits of the rewrite check

`aucternis guard` compares surface facts: numbers, dates, names, quotations, negation,
attribution and certainty. It does not understand meaning. In our review of rewritten texts,
many changes that a reader considered errors, such as a planned action stated as done or a
changed role, passed these rules. Names that open a sentence are not checked. A `clear` status means that the rules found nothing. Have a
person compare both texts when facts matter.

## Reporting a result

Record the model and tokenizer revisions, precision, decoding settings,
adapter parameters, dataset fingerprint and split sizes. Include failures,
copies and incomplete generations. Report findings separately by language
and genre. For reviewer instructions see the [editorial rubric](editorial-rubric.md).
