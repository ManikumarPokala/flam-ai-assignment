# FLAM AI Intern Assignment

How much input does the same assistant task require across languages? How much useful output can a GPU deliver under load? Which conversational change can a small team responsibly evaluate before launch?

This submission audits the [starter report](REPORT_v0.md), compares tokenizers on matched requests, reconciles supplied serving logs and proposes a three-week conversational evaluation. The conversational trial remains a proposal.

## Findings and deliverables

### A · Compare input volume per matched request

The [original script](fertility.py) counts empty fields between repeated spaces. Correcting whitespace handling fixes that denominator, but the starter samples still cover different topics. The [controlled audit](partA/analysis.md) separates the counting bug from choices about casing, normalization and aggregation.

The [MASSIVE 1.1 corpus](partA/corpus/README.md) aligns 2,974 request IDs across English, Hindi, Kannada and Tamil. Resampling IDs together preserves pairing in the [bootstrap comparisons](partA/results/paired_statistics.json). In the [language summaries](partA/results/language_summary.csv), Hindi averaged **7.15×** the English input tokens per request with GPT-2 and **1.21×** with XLM-R.

[Routing recommendation](partA/recommendation.md) · Keep current routing while testing compatible generative models on representative traffic. An encoder tokenizer’s counts alone cannot predict serving cost or conversational quality.

### B · Separate prompt processing from generated output

On the 24 GB NVIDIA L4, the [calculated KV budget](partB/results/capacity.json) holds about **25 full 4,096-token sequences**. In the [supplied logs](bench/bench_log.csv), batch 24 was the largest tested long-context batch with zero reported preemptions.

The [reconciliation](partB/analysis.md) divides generated tokens by elapsed time. At a fixed 3,584-token prompt and 512-token generation, [generated throughput](partB/results/runs.csv) fell **19.2%** from 200.92 tokens/s at batch 24 to 162.31 tokens/s at batch 48. Use batch 24 as a starting point for load testing. The sweep leaves the exact scheduler mechanism and production optimum open.

### C · Test a reversible prompt change

The [decision memo](partC/memo.md) ([PDF](partC/memo.pdf)) proposes a blinded pilot before committing to fine-tuning or a second model. One reviewer covers Hindi and Kannada. By Day 14 each reviewed language must reach at least **72 wins in 120 held-out comparisons** with zero critical factual or safety regressions. Incomplete review or either language failing ends the trial. Tamil, Telugu, Bengali and Marathi retain existing behavior pending qualified review.

## Review and reproduce

- [Five figures with source data](docs/visual-summary.md) connect each finding to its inputs and calculations.
- [Evidence index](docs/evidence-index.md) separates read-only verification from commands that overwrite results. Use a disposable copy for regeneration.
- [Methodology](docs/methodology.md), [limitations](docs/limitations.md) and [retrospective decisions](docs/decision-log.md) explain assumptions and alternatives.
- [Engineering notebook](NOTEBOOK.md), [AI usage](AI_USAGE.md) and [submission checklist](docs/submission-checklist.md) document the work and its review status.

### Check the supplied results

From the repository root, run the read-only Part B check with Python 3.10+ and assertions enabled. It uses the standard library and supplied logs. No GPU is required.

~~~sh
python3 -B partB/experiments/verify.py
~~~

For Part A, the tested environment used Python 3.14.5 and curl. On a fresh checkout, prepare the environment with the [pinned dependencies](partA/requirements-a3.txt).

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r partA/requirements-a3.txt
~~~

The first tokenizer run needs network access for tokenizer assets. See [verification](docs/evidence-index.md#verification) for cached checks and [regeneration](docs/evidence-index.md#regeneration) for scripts that replace saved outputs. Part C has no training or evaluation run to reproduce.
