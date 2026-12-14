# Part B · L4 capacity reconciliation

Plan around **24 active long requests per L4 as a test setting**. The highest observed long-context output rate was **200.9 generated tokens/s** at that batch. The draft's 3,200 tokens/s forecast fails even on its own total-token measure.

## Evidence and reproduction

Inputs are the original [specification](../bench/model_spec.md), [13 runs](../bench/bench_log.csv) and [draft](../REPORT_v0.md) at their extracted paths. Each row is a simultaneous burst with fixed output length. All observations are from FLAM. No GPU workload was run here.

~~~sh
python3 partB/calculations/reconcile.py
python3 partB/experiments/verify.py
~~~

The first command reads the spec and log and regenerates [capacity and projection](results/capacity.json) and [per-run arithmetic](results/runs.csv). The second uses independent width arithmetic and rational rates to check the fixed assignment inputs, rounding and projection. Use Python 3.10+ with assertions enabled.

## B1 · How many full sequences fit?

Each layer retains one key and one value for each of **8 KV heads** per token. The 24 query heads share those states in groups of three. Each fp16 scalar takes two bytes.

- Per token = 28 layers × 2 tensors × 8 KV heads × 128 scalars × 2 B = **114,688 B = 112 KiB**. Cross-check the width as 3,072 / (24 / 8) = 1,024 scalars per tensor per layer.
- Per full sequence = 4,096 × 114,688 = **469,762,048 B = 448 MiB**.
- Use decimal GB (10⁹ B) as labeled throughout the budget. KiB and MiB use powers of two. The 0.92 limit applies to the whole engine. Available memory is 24 × 0.92 = 22.08 GB. Weights take approximately 4.2 × 10⁹ × 2 B = 8.40 GB. Subtract another 1.60 GB of runtime overhead once.
- KV budget ≈ 22.08 − 8.40 − 1.60 = **12.08 GB**. 12,080,000,000 / 469,762,048 ≈ 25.72, or **25 complete sequences**. A 26th would require 12,213,813,248 B. The byte cost is exact for the specified layout. The budget depends on rounded inputs.

Assume independent KV storage, full-length residency and no prefix reuse or offload. For N requests with prompt P and generation G, hypothetical peak demand is N(P+G) × 114,688 B. Long batch 24 needs 11,274,289,152 B, or 93.33% of the budget, versus 0.93 logged. Conversely 24 / 0.93 ≈ 25.81 full-sequence equivalents. Short batch 64 needs only 64 × 768 × 114,688 = 5,637,144,576 B, or 46.67%, versus 0.47 logged with zero preemptions. All 11 zero-preemption rows agree within 0.005 utilization.

Capacity describes resident KV states. Block rounding, allocator headroom, different prompt mixes and latency objectives affect usable concurrency. Batch 25 was never tested. Batch 24 is the largest tested long burst without preemption, with little spare KV capacity.

## B2 · Why throughput turns down

Long runs have P = 3,584 and G = 512. Wall time is in seconds. TTFT and ITL are medians in ms. Both rates are tokens/s. Demand is the hypothetical fraction if all sequences reached full length together. Peak is measured KV block utilization.

| Batch | Wall | Demand | Peak | Preempted sequences | TTFT | ITL | Reported | Generated |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 28.98 | 0.16 | 0.16 | 0 | 483.2 | 51.33 | 565.4 | 70.67 |
| 8 | 36.30 | 0.31 | 0.31 | 0 | 519.0 | 62.26 | 902.6 | 112.84 |
| 16 | 49.97 | 0.62 | 0.62 | 0 | 498.3 | 77.20 | 1311.4 | 163.94 |
| 24 | 61.16 | 0.93 | 0.93 | 0 | 500.5 | 96.07 | 1607.4 | 200.92 |
| 32 | 94.71 | 1.24 | 0.97 | 7 | 636.9 | 101.79 | 1384.0 | 172.99 |
| 48 | 151.41 | 1.87 | 0.97 | 23 | 955.4 | 100.00 | 1298.5 | 162.31 |

Doubling batch 24 would predict 2 × 1,607.4 = 3,214.8 total tokens/s under linear scaling. The measured rate falls to 1,298.5. Generated goodput drops **19.2%** as wall time grows by more than 2× for twice the output.

KV demand exceeds the estimated budget at 32 and 48. Peak utilization plateaus at 0.97 and preemptions begin. Both 32 − 7 and 48 − 23 give 25 sequences never preempted, consistent with B1. Those counts are not a direct measure of simultaneous residency. Waiting and resuming displaced work can lengthen the burst even when median ITL stays near 100 ms. TTFT almost doubles from 24 to 48. The log cannot distinguish recomputation, swapping or other restart costs. It also cannot attribute the whole decline to preemption.

**A falsifiable boundary.** The B-check above also prints prompt-only demand. The budget holds 105,329 token slots, enough for **29** complete 3,584-token prompts. Batch 32 would already need 13,153,337,344 B to keep all prompts resident, before any decode. The log cannot tell when the scheduler acted. With independent, synchronized sequences and no block rounding, try **26** and **30** next. At 26, the prompts fit with room for ⌊105,329 / 26⌋ − 3,584 = **467** generated tokens each. At 30, even the prompts exceed budget by 251,253,760 B. Track whether the engine queues before prefill or displaces work during decode. Prefix sharing, staggered admission or early headroom reservations would move these boundaries.

**Proposed test.** Limit long-context admission to 24 active sequences, queuing overflow. For a 48-request replay, release two serial groups of 24. If both repeat the measured 61.16 s with negligible handoff, predicted wall time is 122.32 s, saving 151.41 − 122.32 = 29.09 s. Predicted goodput is 24,576 / 122.32 = 200.92 generated tokens/s, a **23.8% increase** relative to observed batch 48. The two waves break even if slower runs and handoff add **29.09 s in total**. Above that, the cap loses on goodput. The second group waits roughly a minute before admission. Compare repeated identical bursts with and without the cap, including queue time from original submission, and reject the cap if latency objectives fail or goodput fails to improve. Continuous admission may produce different results.

## B3 · Which tokens got counted?

The draft treated **reported_tok_s** as useful output throughput and inferred GPU utilization. Across all 13 runs the counter matches N(P+G)/wall_clock_s within 0.20 tokens/s, consistent with display rounding. No GPU compute utilization column is present. Goodput here means completed generated tokens per wall second without an additional latency filter.

For long batch 24, two calculation paths use different logged quantities.

1. **Delivered work and elapsed time.** 24 requests × 512 generated tokens = 12,288 generated tokens. Divide by 61.16 s to get **200.9156 generated tokens/s**.
2. **Counter and output share.** Every request contributes 512 / (3,584 + 512) = 1/8 output tokens. Multiply 1,607.4 total tokens/s by 1/8 to get **200.925 generated tokens/s**.

Both give **200.9 generated tokens/s** to one decimal. Multiplying N(P+G)/t by G/(P+G) cancels total length. The paths independently check arithmetic on the same run, not separate experiments. The small residual follows from displayed precision. Use the direct calculation for all table entries.

At batch 16, the short workload yields 16 × 256 / 13.91 = 294.46 generated tokens/s. The long workload yields 16 × 512 / 49.97 = 163.94, down 44.3% despite reported throughput rising from 883.2 to 1,311.4. Output share falls from 1/3 to 1/8. Both lengths change, so the comparison cannot isolate prompt length. The overall reported peak is 2,267.3 at short batch 64. Even within the long sweep, batch 48 already records 1,298.5 total and 48 × 512 / 151.41 = 162.31 generated tokens/s. Avoid encouraging prompt padding or extrapolating linearly. Size each workload using measured output rates and latency constraints.

**Timing qualification.** In 12 of 13 rows e2e_ms_p95 exceeds 1,000 × wall_clock_s. At long batch 24 the figures are 69.2213 s and 61.16 s. Request timestamps and harness timing boundaries need reconciliation before interpreting tail latency or claiming an SLA. Medians cannot reconstruct full-burst completion time.

## B4 · One production counter

Measure the **cumulative number of scheduler preemption events caused by insufficient GPU KV blocks** on the isolated worker. Take the end-minus-start delta for each replay. Expect zero through batch 24 and, if KV pressure explains all logged preemptions, at least 7 at 32 and 23 at 48. One sequence can trigger several events. Under the proposed cap expect the delta to return near zero. A verified zero delta in overloaded runs despite logged preemptions would point to a different cause. A drop without goodput recovery would weaken the claim that preemption drives the slowdown. This specifies the counter to request, since no serving engine or exporter is identified.
