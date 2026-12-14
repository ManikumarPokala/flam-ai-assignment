# A1 and A2 · What changed the GPT-2 comparison?

The first table describes the original **10 English and 10 Hindi lines**. They fail a simple alignment check. English line 1 describes airport traffic while Hindi line 1 describes morning tea. A request-cost multiplier cannot be inferred from those samples.

## Measured contrasts

Run `.venv/bin/python partA/experiments/audit.py` from the root for every row. Run `.venv/bin/python partA/experiments/probes.py` for the two synthetic mechanism checks. See [methods](../docs/methodology.md), [line counts](results/counts.csv) and [unrounded values and deltas](results/summary.json). F is tokens per field. U is tokens per code point except in the grapheme row. Ratios are Hindi divided by English. Deltas compare each row directly with v0.

| Change | English F | Hindi F | F ratio | Δ ratio | English U | Hindi U | U ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.265206 | 7.448452 | 5.887148 | 0 | 0.225636 | 1.579108 | 6.998478 |
| Whitespace fields | 1.283063 | 7.598452 | 5.922121 | +0.034973 | 0.225636 | 1.579108 | 6.998478 |
| Preserve case | 1.229329 | 7.448452 | 6.058958 | +0.171810 | 0.219562 | 1.579108 | 7.192069 |
| Pool counts | 1.253165 | 7.403226 | 5.907625 | +0.020477 | 0.220982 | 1.582759 | 7.162382 |
| Skip NFC | 1.265206 | 7.448452 | 5.887148 | 0 | 0.225636 | 1.579108 | 6.998478 |
| Grapheme units | 1.265206 | 7.448452 | 5.887148 | 0 | 0.225636 | 2.449732 | 10.857013 |
| Seed 42 | 1.265206 | 7.448452 | 5.887148 | 0 | 0.225636 | 1.579108 | 6.998478 |
| Combined diagnostic | 1.230769 | 7.524590 | 6.113730 | +0.226582 | 0.214286 | 1.582759 | 7.386207 |

## Interpretation and limits

1. **Literal spaces — confirmed counting bug for whitespace words.** Hypothesis: repeated spaces create empty fields. Replace only the denominator split with split() and keep the encoded strings untouched. English line 7 goes from 10/8 to 10/7 and Hindi line 10 from 45/6 to 45/5. The empty field depresses the two means by 0.017857 and 0.150000 respectively. Token totals remain 99 and 459. The synthetic single-space control gives two fields either way. Double spaces give 3 → 2, while tab and nonbreaking space give 1 → 2. The error can reverse direction. Whitespace words remain a proxy for linguistic words.
2. **Lowercasing — input fidelity problem when serving preserves case.** Hypothesis: changing casing changes GPT-2 segmentation. Bypass lower() alone. English falls from 99 to 96 tokens and F falls 0.035877. Lines 2, 6 and 10 each lose one token. Hindi stays at 459. Lowercasing therefore understates the ratio here. Case folding is a deliberate transformation in v0, defensible only for a matching input policy. The direction need not generalize.
3. **Averaging — conceptual mismatch for corpus totals.** Hypothesis: short lines have disproportionate influence on an estimate per corpus field. Reuse the same counts and divide totals. English becomes 99/79 and Hindi 459/62, down 0.012041 and 0.045227. Equal-line means correctly describe a randomly selected line’s rate. Pooling answers the random-field question. Neither holds meaning fixed across languages.
4. **NFC — defensible normalization, zero starter impact.** Hypothesis: removing normalization changes the measured rates. Both deltas are zero on these samples. Synthetic decomposed e plus acute encodes as [68, 136, 223] before NFC and [2634] after, matching precomposed é. This isolates why canonical consistency helps. The corpus manifest records 161 changed strings across locales. A production pipeline without NFC could incur a different cost.
5. **Code points — valid implementation, ambiguous denominator.** Hypothesis: combining sequences reduce the unit count under extended grapheme segmentation. Replace len with the count of regex extended grapheme matches only. Hindi rises by 0.870624 tokens per unit and English stays fixed. The numerical ratio increases by 3.858535 with no token change. This is a change of measurement unit, not additional billed work. Graphemes need not represent equal information across languages.
6. **Seed — harmless for this path.** Hypothesis: changing 1337 to 42 should leave all counts unchanged because no step samples. All 20 lines reproduce and both ratios change by zero. This control says nothing about future randomized sampling.

The combined comparison gives 96/78 and 459/61 tokens per whitespace field. It is a descriptive cross-check. The number 6.113730 still compares different content and cannot replace the draft’s cost estimate.

## Does Hindi have more characters per word here?

Run `python3 -B partA/experiments/sensitivity.py`. Split on whitespace and count code points **inside** the fields, including punctuation. This tests the [draft’s proposed explanation](../REPORT_v0.md) directly. The earlier per-code-point rate includes spaces because it measures the whole encoded string.

| Data | English points / word | Hindi points / word |
|---|---:|---:|
| Starter | 379 / 78 = 4.8590 | 238 / 61 = 3.9016 |
| Matched tasks | 85,472 / 20,287 = 4.2131 | 85,975 / 22,406 = 3.8371 |

The direction is reversed in both samples. On matched tasks Hindi has fewer code points per whitespace word, yet GPT-2 uses 6.4742× as many tokens per word. Word length alone cannot explain this gap. The two draft metrics share a token numerator, so agreement between them gives no independent check on cost.

# A3 · Token counts for matched assistant requests

On the same 2,974 request IDs, Hindi averages **7.15× English with GPT-2** and **1.21× with XLM-R**. The Tamil/Kannada ordering also reverses. These comparisons show how strongly tokenizer choice affects the observed language gap. The localized messages express matched tasks, with possible differences in wording or slot content.

## Frozen inputs and encoders

The [MASSIVE 1.1 subset](corpus/README.md) passed a fresh four-file rebuild in a temporary directory against the existing manifest. All source digests, locale and scenario/intent joins, ID counts and the final JSONL digest matched. Each ID contributes once per locale. Read the stored NFC strings verbatim, preserving all case, punctuation and whitespace. No extra normalization, prompt template, padding, truncation, BOS or EOS. No model weights or generation.

- [OpenAI GPT-2](https://github.com/openai/gpt-2/blob/master/LICENSE) uses the Modified MIT license. [tiktoken](https://github.com/openai/tiktoken/blob/main/LICENSE) 0.14.0 (MIT), gpt2, 50,257 entries, byte-level BPE with its built-in regex. encode_ordinary treats special-token spellings as text. Encoding assets under https://openaipublic.blob.core.windows.net/gpt-2/encodings/main/ are versioned here by the tiktoken loader's SHA-256 pins. vocab.bpe uses 1ce1664773c50f3e0cc8842619a93edc4624525b728b188a9e0be33b7726adc5 and encoder.json uses 196139668be63f3b5d6574427317ae82f612a97c5d1cdaf36ed2256dbf636783.
- [FacebookAI/xlm-roberta-base](https://huggingface.co/FacebookAI/xlm-roberta-base) (MIT), [tokenizer.json at e73636d4](https://huggingface.co/FacebookAI/xlm-roberta-base/blob/e73636d4f797dec63c3081bb6ed5c7b0bb3f2089/tokenizer.json), SHA-256 a898ea75433890f6610f4e470b8ebeb0c21dce5c8dd61f892eb09eb5919d2e2c. Hugging Face tokenizers 0.23.3, 250,002 entries. SentencePiece Unigram uses its serialized precompiled normalization and whitespace/metaspace processing internally. add_special_tokens=False. Zero unknown pieces observed. Identical external inputs do not imply identical internal normalization.

## Distribution and denominators

All rows have n = 2,974. Mean, median, sample standard deviation and linearly interpolated p95 describe input tokens per request. Last three columns divide pooled tokens by pooled counts. Words are nonempty whitespace fields. Code points and extended graphemes (regex 2026.12.10, \X) include spaces. Denominators use the shared input before encoder-specific transforms.

| Encoder | Locale | Mean | Median | SD | P95 | /word | /point | /grapheme |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-2 | en-US | 7.56 | 7 | 3.78 | 14 | 1.108 | 0.219 | 0.219 |
| GPT-2 | hi-IN | 54.04 | 49 | 28.11 | 102 | 7.173 | 1.525 | 2.333 |
| GPT-2 | kn-IN | 103.88 | 96 | 52.50 | 193.35 | 19.508 | 2.705 | 4.279 |
| GPT-2 | ta-IN | 117.33 | 108 | 59.59 | 220.35 | 22.499 | 2.792 | 4.431 |
| XLM-R | en-US | 8.03 | 7 | 4.09 | 15 | 1.177 | 0.232 | 0.232 |
| XLM-R | hi-IN | 9.73 | 9 | 4.93 | 18 | 1.292 | 0.275 | 0.420 |
| XLM-R | kn-IN | 10.86 | 10 | 5.49 | 20 | 2.040 | 0.283 | 0.447 |
| XLM-R | ta-IN | 10.48 | 10 | 5.43 | 20 | 2.010 | 0.249 | 0.396 |

## Paired comparisons

Each column compares means. Brackets give pointwise 95% intervals. The final column uses 100 × (XLM-R / GPT-2 − 1), so negative values indicate fewer tokens with XLM-R.

| Locale | GPT-2 / its English | XLM-R / its English | XLM-R change within locale |
|---|---:|---:|---:|
| English | 1 | 1 | +6.25% [5.82, 6.69] |
| Hindi | 7.1505 [7.0772, 7.2241] | 1.2119 [1.1995, 1.2244] | −81.99% [−82.12, −81.86] |
| Kannada | 13.7451 [13.6003, 13.8901] | 1.3528 [1.3371, 1.3686] | −89.54% [−89.62, −89.46] |
| Tamil | 15.5256 [15.3522, 15.6979] | 1.3055 [1.2890, 1.3213] | −91.07% [−91.14, −90.99] |

For each of 10,000 replicates draw 2,974 IDs uniformly with replacement using NumPy 2.5.5 PCG64 seed 20261213. Reuse the same index vector across all eight columns. Recompute ratios of means and differences of means. Take linear 2.5th and 97.5th percentiles. [Full statistics](results/paired_statistics.json) include all language pairs and tokenizer contrasts. The fixed-set counts are exact. Intervals approximate resampling variability assuming exchangeable IDs. Shared templates may make them too narrow. There is no multiplicity adjustment or protection against domain shift, translation errors or locale mismatch.

## Could the task mix reverse the result?

Run these read-only checks on [request counts](results/tokenizer_comparison.csv) joined to the [frozen IDs](corpus/test.jsonl). Each ratio is total Hindi tokens divided by total English tokens for exactly the same IDs.

~~~sh
python3 -B partA/experiments/sensitivity.py
python3 -B partA/experiments/sensitivity.py --scenario 5
~~~

| Hindi / English | All 2,974 IDs | Omit one scenario at a time | Minimum within a scenario | Maximum within a scenario |
|---|---:|---:|---:|---:|
| GPT-2 | 7.1505 | 7.0670–7.2130 | 5.6594 (5, n=103) | 8.1921 (6, n=94) |
| XLM-R | 1.2119 | 1.1977–1.2238 | 0.9566 (5, n=103) | 1.5131 (10, n=62) |

Dropping any one of the 18 scenarios leaves the overall direction intact. Restricting traffic to a single scenario can flip it. In scenario 5, Hindi uses **816** XLM-R tokens to English’s **853**. It is the only scenario below parity for XLM-R. GPT-2 stays above parity in all 18. These are observed extremes selected after inspection. They carry no claim of statistical significance.

The first ID in scenario 5, **47**, asks for the time in Australia in English and in India in Hindi. The same task can have different slots. A decision about a specific country or product feature needs a replay with representative entities and task weights.

## Cost decision

Use **mean input tokens per matched request** under common ID weights. Multiplying by expected request volume estimates input token volume. Median omits the influence of expensive tails. Words measure segmentation relative to spacing conventions, points measure Unicode representation and graphemes approximate written units. None guarantees equal user work. For XLM-R Tamil versus English, the pooled identity is **tokens/request = tokens/word × words/request**. The 1.7076× per-word ratio times 15,510 / 20,287 as many words on the same tasks gives 1.3055× per request. Budgeting directly from the per-word ratio would overstate this gap. The command above prints unrounded-input ratios for all denominators.

GPT-2 wins on English count, XLM-R on the other three. Prioritize testing a compatible multilingual generative model before changing routes. XLM-R is an encoder benchmark. Its vocabulary cannot simply replace a deployed model’s vocabulary. Equal per-token input price and linear charging would carry these percentages into the input charge only. With separate prices, compare input price × mean input tokens plus output price × mean generated tokens and fixed overhead. On self-hosted hardware measure prefill, decode, caching, batching and latency directly. Require comparable task success and actual traffic weights. The current evidence alone does not establish a cheaper production route.

## Reproduce A3

Use `.venv/bin/python -B verify.py --rebuild` for a temporary replay after [setup](../README.md#reproduce-the-results). The original run used Python 3.14.5. A Python 3.12.16 replay matched all result bytes. Uncached assets require network access and curl. To check one input without writing results, pass `--text` to [benchmark.py](experiments/benchmark.py). It applies NFC, preserves case and counts internal spaces. The following full regeneration commands overwrite outputs, so run them in a disposable checkout.

~~~sh
.venv/bin/python -m pip install -r partA/requirements-a3.txt
.venv/bin/python partA/scripts/verify.py
.venv/bin/python partA/experiments/benchmark.py
.venv/bin/python partA/experiments/paired_stats.py
.venv/bin/python partA/scripts/verify_a3.py
~~~

[Raw counts](results/tokenizer_comparison.csv) contain both encoders per ID and locale. [Summary](results/language_summary.csv) retains all denominators. Run without Python optimization. The verifier uses batch encoding, removes the two XLM-R wrapper tokens, checks SQL aggregates and reproduces interval endpoints via bootstrap multiplicities. It shares tokenizer libraries and the random stream. Two complete executions yielded identical SHA-256 digests for all three outputs.
