# Part C · Test a conversational prompt on the existing model

### 1. Executive recommendation
Choose prompt engineering. A locale-specific prompt is easy to reverse and needs no training pairs. Defer synthetic SFT because four languages lack native reviewers. Defer a ≤1B rewriter because a second generation pass adds latency, deployment work and another chance to change facts.

### 2. Assumptions and evidence
The assignment provides one A100 80GB for two weeks, one Hindi/Kannada reviewer for 10 h/week, a Day 21 launch review and no external API budget. Assume approved, de-identified chats and an instruction-following multilingual model that fits this GPU. Part A’s Hindi/English input ratios (7.15× GPT-2, 1.21× XLM-R) tell us nothing about reply naturalness.

### 3. Data volume and cost estimates
(6 languages × 120 held-out requests + 20 pilot requests) × 2 replies = 1,480 local generations. Available time is 14 × 24 = 336 GPU-hours. Reserve 8 hours (8/336 = 2.38%). Check the time budget of 28,800/1,480 ≈ 19.46 seconds per reply including overhead on Day 1. Actual utilization is unknown.

At 3–4 min/pair, week 1 covers 20 pilot + 100 held-out pairs in 6–8 h. Week 2 covers 140 held-out pairs in 7 h–9 h 20 min. All 260 reviews fit by Day 14 in 13 h–17 h 20 min, including the pilot. Reserve week 3 for launch preparation. One engineer × (2 sampling + 2 replay + 1 analysis days) × 6–8 h/day = 30–40 h.

### 4. Evaluation plan
For each language sample 30 requests each for routine help, clarification, refusal and code-mixing. Use distinct conversations and templates across pilot and test, one request per conversation. Freeze IDs, model and greedy decoding. Use seed 42 for sampling and blinded reply order. Compare production with the same prompt plus “Match the user’s register. Use everyday, respectful phrasing. Preserve facts, names and refusals. Avoid forced slang.”

Score Hindi and Kannada separately. A win requires more natural phrasing, appropriate politeness and intact meaning. Divide wins by all 120 held-out requests. Ties and losses earn zero. Require ≥72 wins (60%) and zero critical factual or safety regressions per language. Report a 95% Wilson interval per language. At 72/120 it would be 51.1%–68.3%, excluding 50% under an independent-request assumption. The same reviewer scores both languages, so the interval misses reviewer bias. Use this threshold for a directional product decision. It cannot establish population-wide preference.

Screen all six for changed numbers, URLs and language shifts. Keep Tamil, Telugu, Bengali and Marathi unchanged until qualified native review. Automated checks cannot approve naturalness.

### 5. Kill criterion
At the end of Day 14, abandon this prompt if either reviewed language misses its gate or review is incomplete.

### 6. Day-1 experiment
Test whether prompting alone improves tone without meaning drift. Blind-score 10 separate requests per reviewed language (40 replies, 20 × 3–4 = 60–80 minutes). Proceed only with ≥6 wins per 10 in both languages, zero critical regressions and feasible replay timing. Otherwise retain baseline.

### 7. Risks and limitations
Related requests can narrow intervals artificially. One reviewer may favor a dialect or miss culturally awkward code-mixing. Check p95 latency against the existing target at matched load before rollout. Keep per-language rollback available.
