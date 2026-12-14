# The Audit · Tokenization and serving at Flam

**Keep the current routes. Test a 24-request cap for long prompts. Pilot a conversational prompt in Hindi and Kannada.** The [original report](REPORT_v0.md) reproduces its headline fertility ratio, but the evidence changes what we should do with it.

| Decision | Evidence | What would change the decision |
|---|---|---|
| [A · Routing](partA/analysis.md) | For 2,974 matched requests, Hindi uses **7.15×** the English input tokens with GPT-2 and **1.21×** with XLM-R. | A compatible generator reduces full cost per successful request at comparable quality and latency. [One-page memo](partA/recommendation.pdf) |
| [B · Capacity](partB/analysis.md) | From batch 24 to 48, generated throughput falls **200.92 → 162.31 tokens/s**. The count of preempted sequences rises from 0 to 23. | Replay identical bursts with admission capped at 24. Include queue time and check whether KV-driven preemptions and wall time both fall. |
| [C · Reply style](partC/memo.md) | One reviewer can cover two languages. The proposed pilot checks safety and feasibility. No quality trial has run. | Require **72/120** blinded wins in each reviewed language with zero critical regressions. The other four languages stay unchanged pending native review. [One-page memo](partC/memo.pdf) |

## One request, two tokenizers

[Request 0](partA/corpus/test.jsonl#L1) has eight whitespace words in each language. Its token counts show why a per-word ratio alone cannot set a serving budget.

| Input | Words | GPT-2 | XLM-R |
|---|---:|---:|---:|
| wake me up at five am this week | 8 | 8 | 8 |
| मुझे इस सप्ताह सुबह पांच बजे जगा दो | 8 | 53 | 9 |

Across [all four locales](partA/results/language_summary.csv), use **mean input tokens per matched request** to estimate input volume. Even the task mix matters. XLM-R’s Hindi/English ratio falls below one in [one of 18 scenarios](partA/analysis.md#could-the-task-mix-reverse-the-result). XLM-R is an encoder. These counts do not demonstrate a cheaper generative model.

## Reproduce the results

From a clean checkout, use Python 3.10+ without optimization for the offline check. It verifies file digests, calculates ratios from saved counts, checks all 13 serving rows, rebuilds five figures in memory and checks the proposal arithmetic. No GPU, packages or network required.

```sh
python3 -B verify.py
```

For fresh tokenization, use Python 3.12, curl and network access on first use. The replay writes into a temporary directory and compares all eight result files byte for byte. It caches tokenizer assets for subsequent runs. Add `--fetch-corpus` to rebuild the [MASSIVE subset](partA/corpus/README.md) from four pinned sources too.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B verify.py --rebuild
```

Try an input without modifying the corpus or results. The two switches below each specify one request.

```sh
.venv/bin/python -B partA/experiments/benchmark.py \
  --text 'wake me up at five am this week' \
  --text 'मुझे इस सप्ताह सुबह पांच बजे जगा दो'
```

[Evidence and commands](docs/evidence-index.md) · [Five figures](docs/visual-summary.md) · [Notebook](NOTEBOOK.md) · [AI use](AI_USAGE.md) · [Limitations](docs/limitations.md)
