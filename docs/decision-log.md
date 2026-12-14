# Engineering decisions in retrospect

Supplementary synthesis of the [engineering notebook](../NOTEBOOK.md) and [evidence index](evidence-index.md). The order follows the assignment. The recommendations below describe choices and proposed tests, without implying deployment or acceptance.

## Part A · What should count as equivalent work?

| Decision | Evidence and alternative | Trade-off and open question |
|---|---|---|
| A1 · Use the MASSIVE 1.1 test split with original IDs. | The [notebook](../NOTEBOOK.md) records access agreements for FLORES and IN22-Gen. The [CC BY 4.0 subset](../partA/corpus/README.md) and [source lock](../partA/corpus/manifest.json) preserve 2,974 matched tasks per locale. | Assistant commands match the use case, but localization and short inputs limit transfer to dialogue. |
| A2 · Count nonempty whitespace fields. | With [literal spaces](../fertility.py), Hindi line 10 counts six fields. The [isolated variant](../partA/results/counts.csv) counts five with the same 45 tokens. | This fixes empty-field inflation. Language-specific word boundaries remain outside the metric. |
| A2 · Preserve case and retain documented NFC for comparison. | [Ablations](../partA/results/summary.json) show 99 English tokens after lowercasing versus 96 with case preserved. Removing NFC or changing the seed leaves starter rates unchanged. | Preserving case retains input information. The [accent probe](../partA/results/probes.json) shows why a null NFC effect may not transfer. |
| A3 · Use mean input tokens per matched request. | [XLM-R Tamil/English rates](../partA/results/language_summary.csv) give 1.71× per word versus 1.31× per task. Resample IDs jointly for [uncertainty](../partA/results/paired_statistics.json). | Task pairing reduces content confounding. Equal ID weights may differ from production traffic. |
| A3 · Interpret GPT-2 and XLM-R as complete tokenization pipelines. | [Hindi/English means](../partA/analysis.md) yield 7.15× and 1.21× respectively. The [draft](../REPORT_v0.md) attributed the gap to script alone. | The tokenizer matters. Native normalization and vocabulary effects remain intertwined. |
| A4 · Keep routes unchanged pending a compatible model trial. | The [recommendation](../partA/recommendation.md) rejects immediate Indic routing based on fertility. XLM-R uses fewer input tokens for the three Indic locales. | Waiting delays potential savings but avoids assuming a vocabulary swap works. Will full cost per successful request fall? |

## Part B · What can one 24 GB NVIDIA L4 serve?

| Decision | Evidence and alternative | Trade-off and open question |
|---|---|---|
| B1 · Use 25 full sequences as a planning estimate. | [Grouped-query attention](../bench/model_spec.md) stores eight KV heads despite 24 query heads. The [budget](../partB/results/capacity.json) leaves 12.08 GB at 448 MiB per sequence. | Simple residency arithmetic omits block and workload effects. Usable production concurrency remains open. |
| B2/B4 · Test 24 active long requests against the observed burst of 48. | The [log](../bench/bench_log.csv) shows zero preempted sequences at 24, seven at 32 and 23 at 48. Batch 25 was untested. | [Two serial groups](../partB/analysis.md) could improve goodput but delay the second group. Would KV-specific preemptions fall enough to justify that wait? |
| B3 · Plan output volume from generated tokens per wall second. | At batch 16 the [reconciled runs](../partB/results/runs.csv) show reported totals rising 48.5% while output falls 44.3%. Linear scaling from the total counter fails. | Generated rate measures delivered volume. Timing discrepancies prevent a latency-qualified capacity claim. |

## Part C · Which intervention merits a trial?

| Decision | Evidence and alternative | Trade-off and open question |
|---|---|---|
| C · Test a locale-specific prompt first. | The [memo](../partC/memo.md) budgets 260 pair reviews over two weeks. A reversible instruction fits that plan without new training pairs. | Limited control over style. Does blinded preference improve with meaning intact? |
| C · Defer synthetic supervised fine-tuning. | [Reviewer coverage](../partC/memo.md) leaves four languages without native validation of synthetic pairs. | Training might address persistent style errors. Reconsider if prompt errors persist and qualified reviewers can vet the data. |
| C · Defer a rewriter of at most 1B parameters. | A [second pass](../partC/memo.md) adds deployment work and risks factual drift. | Reconsider if blind tests preserve meaning and improve tone within the p95 target. No comparative timing exists. |

The last two reconsideration conditions are [supplementary proposals](visuals/conversational-strategy.svg). The revised memo uses Day 1 for calibration and Day 14 for the preference decision.
