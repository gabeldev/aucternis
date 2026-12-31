# Handoff

Fetch the GitHub repository and check TASK_QUEUE.md before taking a task. The
corpus provenance and blind rubric tasks were authorized for Dotti without
GPU use and can proceed in separate branches. Review prior experiments
privately during the corpus audit to avoid repeating a training setup.
See AGENT_SYNC.md for task claims.

The identity and 9B smoke results are in results/smoke-1. Use the commands in
docs/reproduce.md to repeat them. To unblock the 12-step training pilot, obtain
a rights-reviewed human-reference data release and confirm available Colab GPU
and compute units. Run CPU preflight before starting CUDA training.

## AUC-103 editorial evaluation

Review the [rubric v1](docs/editorial-rubric.md) and
[annotation template](docs/editorial-annotations.csv). Before inference or
training, prepare a new sealed, rights-reviewed PT/EN split, recruit two
independent qualified reviewers per language and calibrate on disjoint cases.
The historical Qwen3-8B sample is development evidence only. No GPU or
new generation was used for this task.
