# Matched editing briefs (AUC-114)

One PT-BR narrative received 100% Human after base-model copyediting
and retained the stated facts and sequence. Its GPT draft and the other
base revision of that draft both received 0% Human. The copyedit made
the voice less colloquial. All texts have known machine provenance.

## Design

Reuse the six [rough controls](../results/qlora-pilot-1/PANGRAM_CONTROLS.md)
in fixed order, narrative, news and argument in PT-BR then English.
These are exploratory repeated measures on six synthetic scenarios.
The 15 sealed pairs stayed separate.

Run Qwen3.5-9B at `c202236235762e1c871ad0ccb60c8ee5ba337b9a`
on a Colab L4 with NF4 double quantization and bfloat16 compute.
Use the same model with [step 32](../results/qlora-pilot-1/PROSE.md)
enabled or disabled. For each brief, left-pad all six together and
decode greedily with seed 42, thinking off, cache on and a 320-token
output limit. All 24 reached EOS. The [panel helper](../src/aucternis/revision.py)
recreates both message formats. Structural revision changes instruction
scope and role layout together, so their effects cannot be separated.

Dotti, an independent AI reviewer, established factual checks from the
drafts before reviewing shuffled edits without model, brief or score
labels. Count only edits that preserve the source claims, including
negation, sequence, obligations and scope. This checks internal fidelity.
There was no human adjudication or external verification of the scenarios.

## Observations

Each row has six outputs. The three fidelity columns cover edits only.
The final column counts edits meeting both the score and fidelity criteria.

| Model | Brief | Copies | Preserved | Changed meaning | Uncertain | Human ≥90% | Both |
|---|---|---:|---:|---:|---:|---:|---:|
| Base | Copyedit | 1 | 3 | 1 | 1 | 1 | 1 |
| Base | Structural | 2 | 2 | 1 | 1 | 1 | 0 |
| Step 32 | Copyedit | 5 | 1 | 0 | 0 | 0 | 0 |
| Step 32 | Structural | 3 | 1 | 2 | 0 | 0 | 0 |

Pangram 4.2 measured each distinct edit once through the dashboard
(13 credits, 2570 to 2557). Exact copies inherited the six original
measurements. Two edits received 100% Human and the rest received
100% AI. All had 0% AI-assisted. No scores entered training.

Both base edits of the English news item lost explicit day exclusivity.
This excludes the second 100% result. Step 32 turned a request into a
requirement. Both structural English narratives reversed event order,
and the base Portuguese argument copyedit reversed a judgment.

Only one of six drafts had any qualifying edit across four conditions.
The sample cannot establish a reliable success rate. Keep step 16 as
reference and use fresh, independently reviewed material for replication.
