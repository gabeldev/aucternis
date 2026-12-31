# Initial literature and source review

This initial review prioritizes primary sources that inform the first bilingual
editorial experiment. The open question is whether a small adapter reduces
formulaic language and repetition while retaining authorial choices and facts.
Rank candidates on edits with matched generation budgets and on no-edit cases.

## Literature and implications

| Area | Primary source | Implication for Aucternis |
| --- | --- | --- |
| Stylometry and attribution | [Stamatatos, 2009](https://doi.org/10.1002/asi.21001) | Evaluate across genre and topic before interpreting stylistic features as author signals. Keep author groups disjoint. |
| Human–AI writing | [Lee, Liang and Yang, CoAuthor](https://arxiv.org/abs/2201.06796) | Preserve event histories to separate generated suggestions, accepted text, and subsequent edits. |
| Human revision | [Du et al., IteraTeR](https://aclanthology.org/2022.acl-long.250/) | Screen iterative revision pairs by intent. Exclude fact updates from minimal editing targets. |
| Editing benchmark | [Dwivedi-Yu et al., EditEval](https://aclanthology.org/2024.conll-1.7/) | Define operations and maintain human evaluation alongside text-overlap metrics. |
| Style evaluation | [Mir et al., 2019](https://arxiv.org/abs/1904.02295) | Judge naturalness, style and meaning on separate axes. Preserve genre and voice in the editorial rubric. |
| Semantic proxies | [Zhang et al., BERTScore](https://arxiv.org/abs/1904.09675) | Test contextual similarity as an auxiliary measure alongside factual and stylistic review. |
| Detection | [Dugan et al., RAID](https://aclanthology.org/2024.acl-long.674/) | Measure sensitivity across sources, model generations and sampling setups. Use known provenance to evaluate detector errors. |
| Degeneration | [Holtzman et al., 2020](https://arxiv.org/abs/1904.09751) | Match decoding across comparisons and record repetitive outputs separately from under-editing. |
| Adapter tuning | [Hu et al., LoRA](https://arxiv.org/abs/2106.09685), [Dettmers et al., QLoRA](https://arxiv.org/abs/2305.14314) | Pilot NF4 for CUDA training and retain base model revisions. Compare with LoRA where VRAM permits. |
| Supervised tuning | [Ouyang et al., 2022](https://arxiv.org/abs/2203.02155), [TRL SFT](https://huggingface.co/docs/trl/sft_trainer) | Start with supervised human revisions and compute loss over completions. |
| Preferences | [Rafailov et al., DPO](https://arxiv.org/abs/2305.18290) | Start only after bilingual reviewers produce anchored preferences including unchanged text. |
| Continued pretraining and forgetting | [Gururangan et al., 2020](https://aclanthology.org/2020.acl-main.740/), [Kirkpatrick et al., 2017](https://doi.org/10.1073/pnas.1611835114) | Consider after SFT when domain adaptation has a measurable benefit. Track degradation on unadapted language and editing controls. |
| Active learning | [Settles, 2009](https://minds.wisconsin.edu/handle/1793/60660) | Sample annotator disagreement and rare failure cases with explicit language and genre coverage. |
| Distillation | [Hinton et al., 2015](https://arxiv.org/abs/1503.02531) | Consider when a tested teacher has a reproducible advantage. Retain human controls. |

## Corpus intake queue

| Source | Value | Admission check |
| --- | --- | --- |
| [CoAuthor](https://coauthor.stanford.edu/) | English collaborative trajectories | Verify text and event redistribution terms and privacy. Keep interaction histories grouped by writer and session. |
| [IteraTeR](https://github.com/vipulraheja/iterater) | English iterative human revisions | Audit rights at the original work level for arXiv, Wikipedia and Wikinews. Check revisions for meaning changes and known author/editor groupings. |
| [RAID](https://github.com/liamdugan/raid) | Detector diagnostics across known conditions | Audit rights and artifact version. Exclude from train when used for external detector evaluation. |
| [Project Gutenberg](https://www.gutenberg.org/policy/license.html) and [Wikisource](https://en.wikisource.org/wiki/Wikisource:Copyright_policy) | Historical author voice and keep controls | Verify each edition, applicable public-domain jurisdictions and transcription/attribution conditions. Record collection and publication bias. |
| [Wikimedia dumps](https://dumps.wikimedia.org/) | Historical edit pairs in English and Portuguese | Preserve attributed revision IDs and applicable terms. Screen bot edits, sensitive data, vandalism and unsupported factual changes. |
| [arXiv licenses](https://info.arxiv.org/help/license/index.html) | Longitudinal scientific revisions | Check explicit per-paper terms and third-party material. Preserve citations and technical terminology. |
| Voluntary contributions | Documented edit decisions and private-author controls | Secure separate permissions for training, evaluation and publication. Record origin and audit pseudonyms. |

Each third-party candidate above remains in source review. The repository has
no third-party text in its smoke fixtures. Before intake, record the pinned
revision and retrieval date, applicable license and obligations, provenance
evidence, privacy review, and separate training and redistribution decisions.
Maintain a versioned review record alongside the release. The audit implements
normalized exact deduplication and cross-split word-trigram similarity. Larger
releases also need sharded collection, scalable near-deduplication and human QA.

See the [AUC-102 source review and candidate allocation](../data/candidates/auc102/SOURCE_REVIEW.md) for the legacy inventory, per-source rights evidence, and disjoint metadata-only pilot. Zero records are admitted; AUC-105 remains blocked.

## Model shortlist

| Candidate | Parameters and form | Trial role |
| --- | --- | --- |
| [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | 9B, dense hybrid attention, Apache-2.0 | First quantized local baseline and optional QLoRA candidate. Use the text path for editorial tasks. |
| [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) and [Base](https://huggingface.co/Qwen/Qwen3-8B-Base) | 8B dense instruction and base variants, Apache-2.0 | Compare backbone and instruction tuning, with appropriate prompt formats. |
| [Ministral 3 8B Instruct](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512) | 8B class, dense instruction, Apache-2.0 | Cross-family candidate, subject to local compatibility. |
| [Qwen3-14B](https://huggingface.co/Qwen/Qwen3-14B) | 14B dense instruction, Apache-2.0 | Scale reference after initial measurements. |
| [Gemma 3 12B](https://huggingface.co/google/gemma-3-12b-it) | 12B dense multimodal instruction, Gemma terms | Comparative candidate pending terms and compatible access. |
| [Qwen3.5-27B](https://huggingface.co/Qwen/Qwen3.5-27B) and [Qwen3-32B](https://huggingface.co/Qwen/Qwen3-32B) | 27–32B dense, Apache-2.0 | Defer to a justified larger-GPU experiment. |
| [Qwen3-30B-A3B](https://huggingface.co/Qwen/Qwen3-30B-A3B) | 30B total, approximately 3B active per token, Apache-2.0 | Compare quality and throughput after measuring total weight memory and offload overhead. |

Keep immutable model revisions and quantization formats with all results. Colab
GPU availability and compute allocations vary. Confirm entitlements before
scheduling the pilot. [Colab FAQ](https://research.google.com/colaboratory/faq.html).
