# Keep routes fixed during multilingual trials

**Decision.** Drop the blanket 6× Hindi budget. Forecast input volume with **mean input tokens per matched request**, weighted to the expected task mix. Multiply by request volume. A word boundary does not represent a fixed amount of user work across languages.

### What the same tasks cost in tokens

Each row covers the same 2,974 MASSIVE request IDs. Parentheses compare each language with English under the same tokenizer. Both encoders received NFC text without added wrapper tokens.

| Language | GPT-2 mean | XLM-R mean | Change vs GPT-2 |
|---|---:|---:|---:|
| English | 7.56 (1.00×) | 8.03 (1.00×) | +6.25% |
| Hindi | 54.04 (7.15×) | 9.73 (1.21×) | −81.99% |
| Kannada | 103.88 (13.75×) | 10.86 (1.35×) | −89.54% |
| Tamil | 117.33 (15.53×) | 10.48 (1.31×) | −91.07% |

### Biggest caveat

These are short, localized commands. XLM-R’s Hindi/English ratio is 1.21× overall but 0.96× in one of 18 scenarios (103 requests). Even matched tasks can change place names. Production dialogue history, entities and intent weights can change the forecast.

### What would change the decision

XLM-R is an encoder. Its vocabulary cannot simply replace a generator’s tokenizer. Replay the same representative conversations through the deployed model and a multilingual generator, each with its own tokenizer and chat template. Switch a locale only if task success and latency remain acceptable and the full cost falls.

### One production metric

Monitor **serving cost per successful request by locale** at a fixed intent mix. Divide all serving spend, including generation, failures and retries, by successful requests. If shorter inputs fail to lower this ratio in a controlled rollout, revisit the route.

[Means](results/language_summary.csv) · [Paired intervals](results/paired_statistics.json) · [Task mix test](analysis.md#could-the-task-mix-reverse-the-result)
