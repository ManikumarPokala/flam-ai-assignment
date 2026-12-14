# Reproducing A1 and A2

The original run used Python 3.14.5, Unicode database 16.0.0 and curl. The [replay](../README.md#reproduce-the-results) also passed on Python 3.12.16. The following commands write outputs, so use a disposable copy. The scoped requirements pin the direct libraries used here. DuckDB is needed only for rebuilding the corpus. First GPT-2 use may fetch encoding assets.

~~~sh
.venv/bin/python -m pip install -r partA/requirements.txt
.venv/bin/python -m pip check --no-cache-dir
.venv/bin/python fertility.py --corpus eng=corpus_sample/eng_sample.txt --corpus hin=corpus_sample/hin_sample.txt --tokenizer gpt2
.venv/bin/python partA/experiments/audit.py
.venv/bin/python partA/experiments/probes.py
.venv/bin/python partA/scripts/verify.py
~~~

The supplied JSONL is sufficient offline once the tokenizer is cached. To reconstruct from the upstream Parquet snapshot, run the following. The builder compares against the existing manifest before writing.

~~~sh
.venv/bin/python partA/scripts/corpus.py
.venv/bin/python partA/scripts/verify.py
~~~

## Design

The original file is loaded without invoking its CLI. Its GPT-2 encoder is reused. The independent baseline implementation checks both means against the original functions to 1e-12. Every isolated variant starts from the original preprocessing, including edge stripping and blank removal. One factor changes at a time. The combined row bundles case preservation, whitespace fields and pooling. Keep NFC and code points there. Combined effects cannot be attributed to individual changes by addition.

For line i let T be tokens, W fields, U code points including internal spaces or extended grapheme clusters in the grapheme arm. F and U-rate are means of T/W and T/U. Pooled values divide sums, equivalent to weighting each line by its denominator. Ratios divide Hindi by English before display rounding. All deltas are variant minus original. The seed change concerns Python random only.

[Raw counts](../partA/results/counts.csv) index the starter lines from 1. [Summary](../partA/results/summary.json) uses f for field rate and u for unit rate. The console order is variant, English F, Hindi F, F ratio, English U-rate, Hindi U-rate, U ratio, English tokens, Hindi tokens. [Unit probes](../partA/results/probes.json) are synthetic controls excluded from both datasets.

The verifier uses ordinary GPT-2 encoding on these special-token-free inputs, independent field counts, exact rational aggregation and a second pass over the JSONL. It shares tokenizer and grapheme libraries with the experiment. It checks arithmetic and implementation consistency, not library correctness. Run without Python optimization so assertions remain active. No inference about population significance is made from the 20 starter lines.
