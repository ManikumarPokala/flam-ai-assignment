# A4 · Keep current routing while testing multilingual models

### Executive conclusion

Use **mean input tokens per matched request** to forecast input volume.
On the same assistant tasks, Hindi averaged 7.15× English with GPT-2
and 1.21× with XLM-R. A fixed Hindi cost multiplier is unjustified.

### Corrected headline numbers

Each mean covers 2,974 matched MASSIVE requests. Parentheses show the
ratio to English within each tokenizer. Change uses GPT-2 as the base.

| Language | GPT-2 mean | XLM-R mean | Token change |
|---|---:|---:|---:|
| English | 7.56 (1.00×) | 8.03 (1.00×) | +6.25% |
| Hindi | 54.04 (7.15×) | 9.73 (1.21×) | −81.99% |
| Kannada | 103.88 (13.75×) | 10.86 (1.35×) | −89.54% |
| Tamil | 117.33 (15.53×) | 10.48 (1.31×) | −91.07% |

Both tokenizers received the same NFC text without added special tokens.
Counts include each tokenizer’s native processing. See the
[means](results/language_summary.csv) and
[paired intervals](results/paired_statistics.json).

### Routing recommendation

Keep current routes. XLM-R uses fewer tokens for the three Indic locales,
but its encoder vocabulary cannot replace a generator’s tokenizer.
Replay representative conversations through candidate multilingual
generators with their own tokenizers. Require comparable task success
and latency before comparing full serving costs, including generated
replies and retries. Switch a locale only if that test shows savings.

### Biggest caveat

MASSIVE covers short, localized commands. Matching task IDs controls
intent better than counting words, but wording varies and long dialogue
histories could change the observed ranking.

### Production monitoring metric

Track **serving cost per successful request by locale** at a fixed intent
mix. Divide total serving spend, including failed attempts, by successful
requests. If fewer input tokens fail to lower this ratio in a controlled
rollout, revisit the routing decision.
