# FLAM AI assignment · Tokenizer and serving audit

**Parts A and B complete.** [Read the one-page routing memo](partA/recommendation.md) or inspect the [evidence and statistical methods](partA/analysis.md). [Part B](partB/analysis.md) reconciles the L4 benchmark. Part C awaits review.

Across 2,974 matched MASSIVE tasks, Hindi averaged 7.15× the English input tokens with GPT-2 and 1.21× with XLM-R. Keep current routes until a compatible generative model demonstrates a lower serving cost at comparable quality and latency.

## Reproduce Part A

Run from the repository root. Tested with Python 3.14.5 and curl. Create the environment only on a fresh checkout. First use needs network access for the pinned tokenizer assets. No GPU or model weights required.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r partA/requirements-a3.txt
source .venv/bin/activate
python fertility.py --corpus eng=corpus_sample/eng_sample.txt --corpus hin=corpus_sample/hin_sample.txt --tokenizer gpt2
python partA/experiments/audit.py
python partA/experiments/probes.py
python partA/scripts/verify.py
python partA/experiments/benchmark.py
python partA/experiments/statistics.py
python partA/scripts/verify_a3.py
python partA/experiments/verify_a4.py
~~~

The experiment scripts regenerate result files. For read-only validation of existing results run only the three verify scripts with the tokenizer assets cached. Keep Python assertions enabled. To rebuild the included corpus from the four pinned upstream files, run `python partA/scripts/corpus.py`. It checks the existing manifest before writing.

## Evidence map

- Original FLAM inputs remain at the root in fertility.py, REPORT_v0.md, corpus_sample/ and bench/. See the [baseline audit](docs/baseline-audit.md).
- A1 includes the [dataset attribution and transformation record](partA/corpus/README.md). A2 includes [controlled experiments](docs/methodology.md).
- A3 includes [request counts](partA/results/tokenizer_comparison.csv), [summaries](partA/results/language_summary.csv) and [paired statistics](partA/results/paired_statistics.json).
- A4 includes the [memo](partA/recommendation.md) and [verification record](docs/submission-checklist.md).
- See the [notebook](NOTEBOOK.md) and [AI disclosure](AI_USAGE.md) for chronology and verification limits.

## Reproduce Part B

From the repository root, use Python 3.10+ with assertions enabled. Only the standard library and the original bench/ files are needed.

~~~sh
python3 partB/calculations/reconcile.py
python3 partB/experiments/verify.py
~~~

Inspect the [per-run rates](partB/results/runs.csv) and [memory budget and scenario](partB/results/capacity.json). The long sweep peaks at batch 24 with 200.9 generated tokens/s. The two-wave estimate assumes repeatable batch-24 timing. No GPU replay was performed.
