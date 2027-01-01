# Expanded sealed comparison of checkpoint 16

The expanded test contained 15 pairs, including the two original pairs.
The 13 new pairs comprised five PT-BR cases and eight English cases from six
additional source families. Codex reconstructed the before/after texts,
reviewed the historical licenses and contributor groups, and screened against
the pilot splits. Dotti independently checked four pinned legacy artifacts
with 39,397 rows. No exact, full-substring or high trigram-containment matches
were observed under those checks. The frozen set was kept outside training.
The test archive was uploaded only to the temporary Colab session with its
license notices and was removed when the L4 runtime was deleted.

Checkpoint 16 and the base used the same Qwen3.5-9B revision, NF4 double
quantization, BF16, prompt, tokenizer, greedy decoding, seed 42, and cap of 192
new tokens. The base condition disabled the adapter on the same model instance.
The adapter digest matched the original result, and the two original pairs
reproduced their prior scores. No completion reached the token cap. The
table separates new cases from the previously measured pairs.

| Cohort | Language | Pairs | Similarity base / adapter | Reference NLL base / adapter | Exact base / adapter |
| --- | --- | ---: | ---: | ---: | ---: |
| New | PT-BR | 5 | 0.874935 / 0.893309 | 0.400546 / 0.310057 | 1 / 2 |
| New | English | 8 | 0.968638 / 0.990370 | 0.124425 / 0.028530 | 0 / 6 |
| All | PT-BR | 6 | 0.889869 / 0.910502 | 0.397840 / 0.266925 | 1 / 2 |
| All | English | 9 | 0.970439 / 0.988971 | 0.121769 / 0.038957 | 0 / 6 |

On the new cases, character similarity favored the adapter on 3/5 PT-BR
pairs, with one base win and one tie, and on 8/8 English pairs. Reference NLL
favored the adapter on 5/5 PT-BR and 7/8 English pairs. Both conditions
preserved all configured anchors. Similarity measures agreement with these
technical references, and several pairs share a family. The measured differences
apply to this set. See [the original comparison](CONTINUATION.md) for metric
definitions and [detector controls](PANGRAM_CONTROLS.md) for the separate Pangram run.

The expanded evaluation initially wrote to the original result filename. The
original four observations were restored and checked against the previous
notebook. Both result files were verified in private Drive. The notebook
now uses a version-specific output name with an overwrite guard.
