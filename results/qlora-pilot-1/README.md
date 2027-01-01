# AUC-105 technical feasibility run

The first private Colab run completed on 2027-01-01 UTC. The frozen
corpus contains 15 human edits. Nine train and four validation examples
were transferred after intake. Two test examples stayed sealed locally.

| Setting | Value |
| --- | --- |
| Code revision | `78d4b4d4c82a2e842fbd0aeeca8de8035ee78ab1` |
| Model | `Qwen/Qwen3.5-9B` at `c202236235762e1c871ad0ccb60c8ee5ba337b9a` |
| Method | QLoRA, NF4 with double quantization, BF16 compute |
| LoRA rank and seed | 8 and 42 |
| Maximum context | 512 tokens |
| GPU | NVIDIA L4 |
| Completed optimizer steps | 12 |
| Training loss | 0.1228044724 |
| Validation loss | 0.0572095737 |
| Trainer-reported training time | 56.0804 s |
| Peak allocated GPU memory | 8,223,453,696 bytes |
| Peak reserved GPU memory | 8,296,333,312 bytes |

Training used Torch 2.14.1+cu130, Transformers 5.24.1, TRL 1.21.0,
PEFT 0.22.0, bitsandbytes 0.51.0, Accelerate 1.16.0, Datasets 4.8.5
and Jinja2 3.1.6. Checkpoints 8 and 12, the 43,345,464-byte adapter,
run metadata and metrics were verified in private Drive before disconnecting
the runtime. The validation loss covers four technical copyedits. See the
[checkpoint continuation and sealed comparison](CONTINUATION.md).
