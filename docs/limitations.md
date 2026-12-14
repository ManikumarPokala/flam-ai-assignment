# What the audit can establish

Supplementary review notes. Use the [evidence index](evidence-index.md) for exact inputs and commands. The last column proposes follow-up work. None of those tests has run here.

## Dataset and corpus

| Section and evidence | Boundary and consequence | Next evidence |
|---|---|---|
| A1–A2 · The [starter samples](baseline-audit.md) pair airport traffic with morning tea on line 1. | The draft’s 5.89× fertility ratio reproduces, but subject matter varies. A request-cost comparison would mix language and content. | Use the existing matched evaluation for the first comparison. |
| A1–A3 · [MASSIVE 1.1](../partA/corpus/README.md) provides 2,974 IDs per locale with matching intent and scenario. | Localized slots and wording can differ. Short commands and US English cannot establish long-dialogue costs or production intent weights. | Audit semantic alignment with native speakers and replay representative conversations by intent and length. |

## Tokenizer and measurement

| Section and evidence | Boundary and consequence | Next evidence |
|---|---|---|
| A2 · [Field counts](../partA/results/counts.csv) and [probes](../partA/results/probes.json) establish an implementation bug. Literal splitting counts empty fields and misses tabs. | Whitespace splitting repairs that counting contract. It cannot make linguistic words equivalent across scripts. | Keep repeated-space and tab cases as regression checks. Compare matched tasks for workload estimates. |
| A2–A3 · [Controlled variants](../partA/analysis.md) show casing changes token counts. Equal-line and pooled averages weight observations differently. | These are policy and metric choices. A per-word rate can move even when the billed token count stays fixed. | Match production casing and normalization. Choose weights for the unit being forecast. |
| A3–A4 · [Encoder checks](submission-checklist.md) exclude added wrappers. XLM-R still normalizes some NFC inputs internally. | The comparison includes native preprocessing. It cannot isolate vocabulary effects or predict quality and cost for a different generator. | Test compatible generators with their actual templates and decoding policies. |

## Statistics and sampling

**A3.** The [paired intervals](../partA/results/paired_statistics.json) quantify variation under resampling matched IDs, conditional on this task mix. Repeated templates can make intervals too narrow. Pointwise coverage does not protect all comparisons jointly or quantify domain shift. Check sensitivity to template grouping and validate the ranking on a separate workload before generalizing.

## Serving benchmark and hardware

**B2–B3.** The [L4 runs](../partB/results/runs.csv) measure simultaneous fixed-length bursts. Both input and output lengths change across workloads. The total counter includes prompt tokens and cannot establish compute utilization. Hold output length fixed in a prompt sweep and collect GPU telemetry before attributing the change to prompt length.

**B3.** In 12 of 13 runs the recorded p95 exceeds wall time after unit conversion. Output per wall second remains computable, but the log cannot establish compliance with a latency target. Reconcile request timestamps and timing boundaries before applying a latency filter.

## KV cache and scheduler

**B1.** The [memory estimate](../partB/results/capacity.json) fits 25 full sequences under the [specified](../bench/model_spec.md) weight and overhead assumptions. Block rounding, headroom and prefix sharing can change residency. Measure actual allocatable blocks and test batch 25 before setting a production cap.

**B2–B4.** The [long sweep](../partB/analysis.md) associates a 97% peak KV plateau with preemptions. Distinct affected sequences reveal neither event frequency nor simultaneous residency. The recovery mechanism remains unknown. Compare the KV-exhaustion event counter and queue-inclusive timings with and without an admission cap. The projected 23.78% improvement assumes two repeatable waves with negligible handoff.

## Reviewer and language coverage

**C.** The [proposal](../partC/memo.md) assigns Hindi and Kannada to one reviewer. A Wilson interval can describe request sampling under independence, but cannot capture dialect preference or reviewer bias. Seek independent native judgments before generalizing. Automated checks can flag changed facts or language shifts. Keep Tamil, Telugu, Bengali and Marathi unchanged pending qualified native review.

## Unmeasured assumptions and future validation

| Section | What remains open | Decision test |
|---|---|---|
| A4 · [Routing memo](../partA/recommendation.md) | Shorter input can coexist with higher output, retry or serving costs. | Compare cost per successful request at fixed intent mix and comparable quality and latency. |
| C · [Resource plan](../partC/memo.md) | One A100 80 GB offers 336 GPU-hours. Model fit, data access, reviewer pace and actual latency remain assumptions. The 19.46 s/reply allowance is a time budget. | Confirm approved chats and model fit, time the pilot, then check p95 at matched load. No quality gain has been measured. |
