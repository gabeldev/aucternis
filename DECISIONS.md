# Decisions

## Software license

Use Apache-2.0 for the software and repository-authored smoke fixtures. Its
permissive redistribution terms and explicit patent grant suit a reusable Python
package. Model weights and external corpora retain artifact-specific terms.
[Apache Software Foundation license](https://www.apache.org/licenses/LICENSE-2.0).

## First comparisons

Start with the identity baseline and Qwen3.5-9B. Include Qwen3-8B and at least one
non-Qwen candidate in the independent pilot when local runtime and model terms
permit. Start QLoRA only after human-reference splits are frozen and a CUDA
runtime passes a feasibility check. Compare against the same upstream model
without an adapter with matched generation settings.
