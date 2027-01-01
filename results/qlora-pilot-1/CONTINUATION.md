# Checkpoint 12 continuation and sealed comparison

On 2027-01-01 UTC the Colab L4 runtime restored the model, optimizer,
scheduler and trainer state from checkpoint 12 into a separate output
directory. The source run was preserved. The continuation used the
same training data, package versions, precision, seed, LoRA settings,
and batching. The maximum optimizer step increased to 16. The code was
`eb28827872e851aaeba904ad354d9559455180f3`.

Checkpoint 16 verified `global_step=16`, and the saved adapter weights
differed from the first pilot's weights. The recorded learning rates for
steps 13 through 16 were 0, 0.00001875, 0.0000125 and 0.00000625. The
zero-rate first step carried over the terminal scheduler state. The
continuation took 23.4818 seconds by the trainer clock, reached a peak
allocation of 8,397,682,176 bytes, and finished with validation loss
0.057430055 on the same four validation pairs.

The test pairs were loaded into transient Colab session storage after
checkpoint 16 and its adapter were finalized. The base and adapter used
the same Qwen3.5-9B revision, NF4 double quantization, BF16, prompt,
tokenizer, greedy decoding, 192-new-token cap, and seed 42. The base
condition disabled the adapter on the same model instance. Reference
NLL measures the average negative log likelihood of the human reference
tokens with the prompt masked. Character similarity is the sequence-match
ratio after case and whitespace normalization.

| Language | Base reference NLL | Adapter reference NLL | Base character similarity | Adapter character similarity |
| --- | ---: | ---: | ---: | ---: |
| PT-BR | 0.384309 | 0.051266 | 0.964539 | 0.996466 |
| English | 0.100521 | 0.122373 | 0.984848 | 0.977778 |

Both conditions reproduced the reference word sequence on both pairs.
No generated output matched the complete normalized reference exactly.
Both retained the sole configured protected anchor. The two-pair result
describes this feasibility check. The adapter, checkpoint and aggregate
metrics were verified in private Drive. The L4 runtime was disconnected
and its session storage was deleted.
