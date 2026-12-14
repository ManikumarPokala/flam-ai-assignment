# FLAM audit evidence index

Supplementary review material, Phase 2A. Start with [the original claims](../REPORT_v0.md). Each row links the result to its inputs and a check below. **Measured** means a recorded count or supplied observation. **Calculated** means arithmetic on evidence or specifications. **Projected** and **proposed** identify untested scenarios and decision criteria.

[Tokenizer audit](#a-tokenizer-audit) · [L4 capacity](#b-nvidia-l4-capacity) · [Prompt proposal](#c-conversational-ai) · [Verification](#verification) · [Regeneration](#regeneration)

## A. Tokenizer audit

### Starter samples and controlled experiments

[Original script](../fertility.py) on [English](../corpus_sample/eng_sample.txt) and [Hindi](../corpus_sample/hin_sample.txt). The first lines describe airport traffic and morning tea. These ten-line samples cannot support a matched-request cost claim. [Baseline audit](baseline-audit.md) and [experiment design](methodology.md) explain the comparison.

The [audit script](../partA/experiments/audit.py) changes one factor at a time except for the combined diagnostic. **A-check** verifies the [line counts](../partA/results/counts.csv) and [summary](../partA/results/summary.json). In the summary, `ratio_f` divides Hindi by English tokens per field and `ratio_u` does the same per character unit. Read each variant against `baseline`. Use **A-build** only in a copy.

| ID and evidence | Result | Interpretation and limit |
|---|---|---|
| A0 · [Baseline](../partA/results/summary.json), **A-check** | Mean tokens per field are 1.265206 and 7.448452. Their unrounded ratio is 5.887148×. | Reproduces the draft. Dividing rounded display values loses precision. |
| A2.1 · [Whitespace](../partA/results/counts.csv), **A-check**, **Probe** | Hindi line 10 holds 45 tokens fixed. Six literal fields become five words, raising 7.5 to 9.0. Overall ratio rises to 5.922121×. | Empty fields depress fertility. Tabs can reverse the error. Whitespace boundaries remain a proxy for words. |
| A2.2 · [Case](../partA/results/summary.json), **A-check** | Preserving case reduces English from 99 to 96 tokens. Hindi stays at 459. Ratio rises to 6.058958×. | Lowercasing changes the measured input. Direction depends on text and serving policy. |
| A2.3 · [Pooled](../partA/results/summary.json), **A-check** | Pooling gives 99/79 and 459/62 tokens per field, ratio 5.907625×. | Equal line weights and equal field weights answer different questions. Neither aligns meaning. |
| A2.4 · [Raw vs NFC](../partA/results/probes.json), **A-check**, **Probe** | Skipping NFC leaves sample rates unchanged. The synthetic decomposed accent takes three tokens before NFC and one after. | A sample null does not establish universal invariance. Probes never enter evaluation. |
| A2.5 · [Graphemes](../partA/results/summary.json), **A-check** | Changing the unit from code point to grapheme raises the unit ratio from 6.998478× to 10.857013×. | Same tokens, different denominator. Neither unit guarantees comparable information. |
| A2.6 · [Seed 42](../partA/results/counts.csv), **A-check** | Changing seed 1337 to 42 leaves the counts unchanged. | Negative control applies to this deterministic path only. |
| A2.7 · [Combined](../partA/results/summary.json), **A-check** | Preserving case, counting whitespace words and pooling gives 6.113730×. | Diagnostic only. Multiple changes prevent single-factor attribution. |

### Matched evaluation

| ID and input | Result and check | Interpretation and limit |
|---|---|---|
| A1 · [MASSIVE 1.1 attribution](../partA/corpus/README.md), [source hashes](../partA/corpus/manifest.json), [builder](../partA/scripts/corpus.py) | [Frozen JSONL](../partA/corpus/test.jsonl) contains 2,974 IDs across four locales, 18 scenarios and 59 observed intents. **A-check**, **Pair-check**. | Alignment is structural. Localized slot values can differ. Short commands do not represent long conversations. |
| A3.1 · [Benchmark](../partA/experiments/benchmark.py), [request counts](../partA/results/tokenizer_comparison.csv) | [Means](../partA/results/language_summary.csv), GPT-2 / XLM-R tokens per matched request. English 7.56 / 8.03, Hindi 54.04 / 9.73, Kannada 103.88 / 10.86, Tamil 117.33 / 10.48. **Pair-check**. | Same IDs and NFC input. Native processing differs. Token volume alone cannot establish model quality or cost. |
| A3.2 · [Paired bootstrap](../partA/experiments/statistics.py) | [Intervals](../partA/results/paired_statistics.json), Hindi/English mean ratio. GPT-2 7.15× [7.08, 7.22], XLM-R 1.21× [1.20, 1.22]. **Pair-check**. | 10,000 shared ID resamples, seed 20261213, pointwise 95% percentile intervals. Repeated templates can narrow intervals. |
| A3.3 · [Pooled rates](../partA/results/language_summary.csv) | XLM-R Tamil/English is 1.71× per word, 1.07× per code point and 1.31× per task. **Units**. | Divide unrounded rates. Use equal task weights for input-volume planning. Production intent weights may differ. |
| A3.4 · [Encoder settings](../partA/experiments/benchmark.py) | [Recorded checks](submission-checklist.md), **Encoder-check**. No added wrappers. XLM-R native normalization changed 420 Kannada strings and one Tamil string. | Counts include native normalization. The comparison cannot isolate vocabulary effects. |
| A4 · [Analysis](../partA/analysis.md), **Pair-check**, **Encoder-check** | [Routing recommendation](../partA/recommendation.md) proposes keeping current routes while testing compatible generators. | Monitor cost per successful request by locale at fixed intent mix. No serving savings measured. |

## B. NVIDIA L4 capacity

One **24 GB NVIDIA L4**. [Specification](../bench/model_spec.md) and [FLAM log](../bench/bench_log.csv) feed the [reconciliation](../partB/calculations/reconcile.py). **B-check** checks the saved arithmetic. See [written answers](../partB/analysis.md) for assumptions and the proposed replay.

| ID and evidence | Result | Interpretation and limit |
|---|---|---|
| B1 · [Capacity](../partB/results/capacity.json), **B-check** | 28 layers × 2 tensors × 8 KV heads × 128 scalars × 2 bytes = 114,688 B/token. At 4,096 tokens, 448 MiB. 24 × 0.92 − 8.4 − 1.6 = 12.08 GB for KV. | Calculated fit of 25 full sequences. Decimal GB, binary MiB. Rounded overhead, no prefix sharing. Batch 25 was never tested. |
| B2.1 · [Long sweep](../partB/results/runs.csv), **B-check**, **Sweep** | At batches 24, 32 and 48, measured peak KV fractions are 0.93, 0.97 and 0.97. Distinct preempted sequences are 0, 7 and 23. Generated throughput falls 19.2% from 24 to 48. | Consistent with KV pressure. Counts cannot distinguish swapping from recomputation or prove cause. |
| B2.2 · [Two-wave projection](../partB/results/capacity.json), **B-check** | Two serial batches of 24 would take 2 × 61.16 = 122.32 s versus 151.41 s observed at 48. Projected goodput gain 23.78%. | Assumes repeatable timing and negligible handoff. The second group queues. No replay performed. |
| B3.1 · [Counter semantics](../partB/results/runs.csv), **B-check**, **Sweep** | Across 13 rows the reported rate matches total tokens/s within 0.20. At batch 16 reported throughput rises 48.5% while generated output falls 44.3%. | Both prompt and output lengths change. The counter cannot measure GPU compute utilization. |
| B3.2 · [Long batch 24](../bench/bench_log.csv), **Sweep** | 24 × 512 / 61.16 = 200.9156 generated tokens/s. Independently, 1,607.4 × 512 / 4,096 = 200.925. Both give 200.9. Batch 48 reports 1,298.5 total versus the draft’s 3,200 forecast. | Same run, two arithmetic paths. Display rounding explains the residual. This peak applies only to the long sweep. |
| B3.3 · [Timing](../partB/results/runs.csv), **B-check** | In 12/13 rows p95 end-to-end latency exceeds wall time after unit conversion. | Resolve clock boundaries before inferring latency compliance. |
| B4 · [Counter proposal](../partB/analysis.md), **Sweep** | If KV exhaustion explains all displacements, expect at least 7 and 23 KV-driven preemption events at batches 32 and 48. | Proposed test only. No cause-specific event counter in the log. A sequence can incur multiple events. |

## C. Conversational AI

The [approved memo](../partC/memo.md) and [one-page PDF](../partC/memo.pdf) are the decision record. **C-budget** reproduces estimates only. No training, generations or preference measurements exist for this proposal.

| ID and memo section | Estimate or proposed decision | Limit |
|---|---|---|
| C1 · §§1–3 | Test prompting first. One **A100 80GB** for 14 days gives 336 GPU-hours. Allocate 8 hours for 1,480 replies, approximately 19.46 s/reply. | Available time per reply, not measured latency. Assumes model fit. SFT lacks review coverage and a rewriter adds a pass. |
| C2 · §§3–4 | At 3–4 min/pair, 120 pairs including the pilot in week one and 140 in week two take 13 h to 17 h 20 min total. | One Hindi/Kannada reviewer has 10 h/week. Keep Tamil, Telugu, Bengali and Marathi unchanged pending native review. |
| C3 · §§4–7 | Day 1 requires ≥6/10 wins per reviewed language, no critical regressions and feasible timing. Stop by Day 14 if either language records fewer than 72 wins in 120 pairs or has a critical regression, or review is incomplete. | Ties count as non-wins. At 72 wins the illustrative 95% Wilson interval is 51.1%–68.3% assuming independence. One reviewer cannot establish population preference. |

## Verification

Run from the repository root. These commands leave approved results alone. Use Python without optimization. **Integrity**, **Probe**, **Units**, **Sweep**, **B-check** and **C-budget** use only local files and the standard library. C-budget prints generations, available GPU-hours, seconds per reply, weekly maximum review minutes and total minimum and maximum minutes, then the illustrative interval. The tokenization checks require the [installed dependencies](../partA/requirements-a3.txt) and cached assets. Skip them if caches are uncertain. GPT-2 can fetch missing assets and Encoder-check can download XLM-R into .venv.

**Integrity** checks the [43-file baseline](presentation/evidence-manifest.json), [Phase 2 replacements](presentation/post-baseline.json) and [Phase 3 public inventory transition](presentation/cleanup.json). The [verification guide](integrity.md) explains the archived originals, exclusions and independent digest checks. Stop on any mismatch.

~~~sh
python3 -B docs/presentation/verify_integrity.py
~~~

**Probe**, **Units**, **Sweep**, **B-check** and **C-budget**, in order. Sweep prints batch, prompt length, total counter, generated rate, rate by output share and preempted sequences.

~~~sh
python3 -B -m json.tool partA/results/probes.json
python3 -B - <<'PY'
import csv
with open("partA/results/language_summary.csv") as f:
    r = {x["locale"]: x for x in csv.DictReader(f) if x["tokenizer"] == "xlmr"}
for k in ("tokens_per_words", "tokens_per_codepoints", "mean"):
    print(k, float(r["ta-IN"][k]) / float(r["en-US"][k]))
PY
python3 -B - <<'PY'
import csv
with open("bench/bench_log.csv") as f:
    for r in csv.DictReader(f):
        n,p,g = (int(r[k]) for k in ("num_requests","prompt_len","gen_len"))
        rate = float(r["reported_tok_s"])
        print(n, p, rate, n*g/float(r["wall_clock_s"]), rate*g/(p+g), r["preempted_seqs"])
PY
python3 -B partB/experiments/verify.py
python3 -B - <<'PY'
n = 2*(6*120+20)
print(n, 14*24, 8*3600/n, 120*4, 140*4, 260*3, 260*4)
p, z, m = 72/120, 1.96, 120
print([(p+z*z/(2*m)+s*z*(p*(1-p)/m+z*z/(4*m*m))**0.5)/(1+z*z/m) for s in (-1,1)])
PY
~~~

**A-check**, **Pair-check** and **Encoder-check** respectively, only with warm caches. See [A verifier](../partA/scripts/verify.py), [paired verifier](../partA/scripts/verify_a3.py), [encoder verifier](../partA/experiments/verify_a4.py) and [B verifier](../partB/experiments/verify.py).

~~~sh
.venv/bin/python -B partA/scripts/verify.py
.venv/bin/python -B partA/scripts/verify_a3.py
.venv/bin/python -B partA/experiments/verify_a4.py
~~~

## Regeneration

**Writes approved paths. Disposable copy only.** These commands document provenance. Never run them against the frozen submission. A-build replaces A2 counts, summaries and probes. The optional corpus build downloads the pinned sources and rewrites JSONL and its manifest. The benchmark and statistics scripts replace the three A3 files. The L4 reconciliation replaces both Part B outputs. Part C has no experiment to rerun.

~~~sh
.venv/bin/python partA/experiments/audit.py
.venv/bin/python partA/experiments/probes.py
.venv/bin/python partA/scripts/corpus.py
.venv/bin/python partA/experiments/benchmark.py
.venv/bin/python partA/experiments/statistics.py
python3 partB/calculations/reconcile.py
~~~

OpenAI Codex prepared this supplementary index and hash inventory from the existing files. The [engineering log](../NOTEBOOK.md) preserves the original chronology. The [AI disclosure](../AI_USAGE.md) includes supplementary work.
