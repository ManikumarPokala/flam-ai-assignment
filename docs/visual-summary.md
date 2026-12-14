# FLAM audit in five figures

The first two figures compare matched inputs. The next two reconcile the supplied NVIDIA L4 runs. The final figure describes a proposed trial. Select a figure to open the full SVG.

## 1 · How much does tokenizer choice change input volume?

[![Mean input tokens per matched request across four languages. GPT-2 uses fewer tokens for English and XLM-R uses fewer for Hindi, Kannada and Tamil.](visuals/tokenizer-comparison.svg)](visuals/tokenizer-comparison.svg)

**Measured counts.** Each mean covers the same 2,974 request IDs. Compare languages within each tokenizer before comparing tokenizers. XLM-R is an encoder tokenizer. Substituting it into a generator would require model compatibility.

[Corpus manifest](../partA/corpus/manifest.json) · [Request counts](../partA/results/tokenizer_comparison.csv) · [Language means](../partA/results/language_summary.csv) · [Paired intervals](../partA/results/paired_statistics.json) · [Figure code](presentation/tokenizers_visuals.py)

## 2 · Which denominator answers the workload question?

[![XLM-R Tamil to English ratios by whitespace word, Unicode code point, grapheme cluster and matched request are 1.71, 1.07, 1.70 and 1.31 respectively.](visuals/denominator-sensitivity.svg)](visuals/denominator-sensitivity.svg)

**Calculated ratios.** Tamil uses 1.71× as many XLM-R tokens per whitespace word as English. For the same mix of requests the ratio is 1.31×. Use the latter to forecast input volume. Word boundaries and script composition affect the other rates.

[Denominator totals and means](../partA/results/language_summary.csv) · [Metric definitions](../partA/analysis.md) · [Routing memo](../partA/recommendation.md) · [Figure code](presentation/tokenizers_visuals.py)

## 3 · Can reported throughput rise while output falls?

[![At batch 16 total throughput rises 48.5% while generated tokens per second fall 44.3%. Long-context generated throughput peaks at batch 24.](visuals/throughput-vs-goodput.svg)](visuals/throughput-vs-goodput.svg)

**Reported and derived rates.** At batch 16, prompt and generation lengths change together from 512/256 to 3,584/512 tokens. Total throughput includes prompt processing. Calculate generated tokens per second from request count × generation length ÷ wall time. The comparison cannot isolate prompt length.

[Benchmark CSV](../bench/bench_log.csv) · [Derived rates](../partB/results/runs.csv) · [Arithmetic](../partB/calculations/reconcile.py) · [Figure code](presentation/throughput.py)

## 4 · Where does the L4 show signs of cache pressure?

[![The calculated L4 cache budget holds about 25 full sequences. Long-context batches 24, 32 and 48 report 0, 7 and 23 preemptions respectively.](visuals/kv-cache-capacity.svg)](visuals/kv-cache-capacity.svg)

**Capacity estimate and observations.** Each full sequence needs 448 MiB. Dividing 12.08 decimal GB by that binary memory size gives room for 25 whole sequences under the stated assumptions. The observed 97% utilization at batches 32 and 48 is consistent with cache pressure. Scheduler traces would help establish why preemptions occurred.

[Model specification](../bench/model_spec.md) · [Capacity calculation](../partB/results/capacity.json) · [Observed runs](../bench/bench_log.csv) · [Interpretation](../partB/analysis.md) · [Figure code](presentation/l4_capacity.py)

## 5 · What would justify a prompt rollout?

[![Proposed prompt-only evaluation with a Day 1 pilot, Day 14 stop decision and Day 21 launch review. Native review covers Hindi and Kannada only.](visuals/conversational-strategy.svg)](visuals/conversational-strategy.svg)

**Proposed gates.** The trial has one A100 80 GB for two weeks and one reviewer for 10 hours per week. On Day 1 require at least 6/10 wins in each reviewed language, zero critical regressions and feasible replay timing. By Day 14 stop if review is incomplete or either language falls below 72/120 wins or has a critical factual or safety regression. Ties earn zero. Tamil, Telugu, Bengali and Marathi keep current behavior until qualified native review.

[Decision memo and resource estimates](../partC/memo.md) · [Review limitations](limitations.md) · [Figure code and assignment checks](presentation/conversational_strategy.py)

## Verification

Use the [evidence index](evidence-index.md) for the underlying calculations. From the repository root, these read-only commands check all five figures. The final command expects the original assignment PDF in the parent directory.

```sh
python3 -B docs/presentation/tokenizers_visuals.py --check
python3 -B docs/presentation/throughput.py --check
python3 -B docs/presentation/l4_capacity.py --check
python3 -B docs/presentation/conversational_strategy.py --check --assignment ../AI_Intern_Assignment_2026.pdf
```

AI assistance was used to draft this summary and the proposed README and to check their references against the existing files.
