# Experiments

| ID | Protocol | Evidence |
| --- | --- | --- |
| EXP-001 | Identity and Qwen3.5-9B 4-bit baseline on `smoke-1` test | [Identity run](results/smoke-1/identity.json), [9B run](results/smoke-1/qwen35-9b.json) |
| EXP-002 | CUDA QLoRA viability, NF4, rank 8, up to 12 optimizer steps | Pending reviewed training/validation corpus and available Colab runtime |

## EXP-001

Hypothesis for the integration check. The local Qwen3.5-9B can apply selective
edits in both languages and retain the literal anchors across the smoke set.

| Observation | Identity | Qwen3.5-9B Q4_K_M |
| --- | ---: | ---: |
| Exact reference matches | 2/4 | 1/4 |
| Literal anchors retained | 7/7 | 7/7 |
| Unnecessary edits on keep cases | 0/2 | 1/2 |
| Empty or truncated outputs | 0/4 | 0/4 |
| Total generation wall time | — | 60.28 s |
| End-to-end completion throughput | — | 1.82 tokens/s |

The model removed one redundancy in the Portuguese report, rewrote its
Portuguese keep case, and left the English editing case untouched. It kept
the English no-edit case. Exact reference matching rewards identity on keep
cases and gives no partial credit for reasonable alternate edits. These are
four constructed checks. The independent bilingual pilot will determine
whether the pattern generalizes.

Run on Windows with an Intel Core i5-12450H and CPU-only llama.cpp b13876,
8 threads, a 1,024-token context and seed 42. Timings include local HTTP and
prompt processing and exclude initial model loading. No cloud compute was
used for the run. [Reproduction commands](docs/reproduce.md).
