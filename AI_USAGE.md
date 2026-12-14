# AI assistance and verification

OpenAI Codex helped interpret the assignment, inspect the starter files, write and run analysis code, and draft the [notebook](NOTEBOOK.md), reports and recommendations. It also created the supplementary figures, evidence index, validation scripts and review documentation, and helped prepare the repository for submission.

## Where AI helped and where it went wrong

- **Part A.** Codex selected MASSIVE, wrote the extraction and controlled tests, and implemented paired bootstrapping. The evaluation text comes from [Amazon Science](partA/corpus/README.md). Synthetic strings were used only for diagnostic probes. A guessed dataset URL failed, so the dataset loader was checked directly. The assumption that shared NFC input eliminated normalization differences also failed. Inspecting XLM-R’s native normalizer revealed additional edits.
- **Part B.** Codex derived the KV budget and reconciled generated throughput against all 13 supplied runs. Both arithmetic checks use the same log. No GPU replay or scheduler trace confirmed the proposed explanation.
- **Part C.** Codex drafted the prompt trial, resource estimates and acceptance criteria. The initial two-GPU brief conflicted with the assignment PDF. Checking the PDF corrected the plan to one A100 for two weeks. No training, generation or human scoring took place.
- **Submission review.** Codex mistyped the decision-log SHA-256 digest in status reports. Rerunning `shasum -a 256 docs/decision-log.md` verified the file against the original command output. The reporting error did not change the file.

## Limits of the checks

Codex used file hashes, repeated runs, separate aggregation code and arithmetic checks to verify the [saved evidence](docs/evidence-index.md). Some checks share tokenizer libraries. They cannot establish translation equivalence, conversational quality or production savings. No independent native-language evaluation is claimed.
