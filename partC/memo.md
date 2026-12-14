# Test a conversational prompt before training

**Recommendation.** Choose prompt engineering. Test Hindi and Kannada first. Keep Tamil, Telugu, Bengali and Marathi unchanged until qualified native review. Synthetic SFT would require checking training pairs in four languages this reviewer cannot judge. A ≤1B rewriter adds a generation pass and another opportunity to change a fact or refusal.

### Assumptions

One A100 80GB for two weeks, one Hindi/Kannada reviewer for 10 h/week, a Day 21 launch review and no external API budget. Assume approved, de-identified chats and an instruction-following multilingual model that fits this GPU.

### Day 1 experiment

Blind-score 10 separate pairs per reviewed language. Compare the current prompt with the same prompt plus “Match the user’s register. Use everyday, respectful phrasing. Preserve names, numbers, facts and refusals. Avoid forced slang.” Hold model, context and greedy decoding fixed.

Use the 40 replies to time replay and calibrate the rubric in 60–80 minutes. Stop on any critical regression or infeasible timing. Exclude pilot pairs from scoring. A 6/10 threshold in both languages would pass only 40.1% of pilots at an independent 60% win chance per pair.

### Data and cost estimates

Generate (6 languages × 120 held-out requests + 20 pilot requests) × 2 = 1,480 local replies. Reserve 8 of 336 GPU-hours, allowing 19.46 seconds per reply including overhead. This is a budget to test. Screen all six languages for changed numbers, URLs and language shifts. Automatic checks cannot approve tone.

At 3–4 minutes per pair, week 1 covers 20 pilot + 100 held-out pairs in 6–8 h. Week 2 covers 140 held-out pairs in 7 h–9 h 20 min. Total review takes 13 h–17 h 20 min. Reserve week 3 for the launch decision.

### Success metric

Freeze 30 requests each for routine help, clarification, refusal and code-mixing per language. Use one request per conversation and disjoint pilot and test templates. Use seed 42 for sampling and randomized, blinded reply order.

Require ≥72 wins among all 120 pairs (60%) in each reviewed language. A win requires more natural phrasing, appropriate politeness and intact meaning. Ties and losses earn zero. At 72/120 the illustrative 95% Wilson interval is 51.1%–68.3% under independence. One reviewer limits generalization.

### Kill criterion

Stop immediately for a critical factual or safety regression such as changing an amount or reversing a refusal. By Day 14, abandon this prompt if either language misses 72 wins or review is incomplete. Before rollout, check p95 latency against the existing target at matched load and retain per-language rollback.

[Budget and pilot arithmetic](../docs/evidence-index.md#c-conversational-ai)
