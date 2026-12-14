# FLAM baseline audit · 13 December 2026

Phases 1 and 2 only. Preserve v0 at the repository root until review. All results below come from local files. Serving numbers are calculations on the supplied log, with no new GPU runs.

## Provenance and health

Working directory and Git root both resolve to ~/Downloads/flam-ai-assignment. Local main has no commits or staged changes. All project files are untracked. Origin for fetch and push is https://github.com/ManikumarPokala/flam-ai-assignment.git. Remote state was not refreshed during this audit. Keep the original ZIP until the work is versioned.

Read the adjacent AI_Intern_Assignment_2026.pdf, titled “AI Team Intern Assignment — The Audit”. It requires measured evidence per claim, a chronological notebook including dead ends, AI disclosure, one-page limits for A4 and C and a 30-minute defense. The PDF attributes the line-alignment claim to the prior intern.

All six payloads match ../starter_kit.zip byte for byte. The ZIP also includes macOS metadata.

| Local file | Bytes | Role |
|---|---:|---|
| fertility.py | 3063 | Original CLI and metrics |
| REPORT_v0.md | 1443 | Leadership draft |
| corpus_sample/eng_sample.txt | 458 | 10 English sentences |
| corpus_sample/hin_sample.txt | 774 | 10 Hindi sentences |
| bench/model_spec.md | 1230 | FLM-4B-Instruct, L4 and test protocol |
| bench/bench_log.csv | 828 | 13 runs, 11 columns |

Local arm64 Mac, Python 3.14.5 in .venv, tiktoken 0.14.0, transformers 5.27.1, tokenizers 0.23.3. pip check passed. The unpinned requirements.txt lists tiktoken and transformers. Only tiktoken was exercised. The GPT-2 encoding was available locally. A fresh machine may need network access. .gitignore covers .venv, Python caches and .DS_Store.

## Reproduce from the current root

~~~sh
for f in fertility.py REPORT_v0.md bench/* corpus_sample/*; do unzip -p ../starter_kit.zip starter_kit/$f | cmp - "$f" && echo "$f OK"; done
.venv/bin/python fertility.py --corpus eng=corpus_sample/eng_sample.txt --corpus hin=corpus_sample/hin_sample.txt --tokenizer gpt2
.venv/bin/python docs/check_baseline.py
head -1 corpus_sample/*
grep -n '  ' corpus_sample/*
~~~

The first command requires the adjacent archive. The cross-check shares the encoding library but independently counts fields as spaces plus one and averages exact fractions.

## Tokenizer results

v0 strips UTF-8 lines, skips blanks, applies NFC, lowercases and encodes each line. Its Hugging Face path disables added special tokens. GPT-2 uses tiktoken directly. For each line divide tokens by literal-space fields or Python code points including internal spaces. Average each ratio over lines with equal weight. Totals below are checksums, not the inputs to a single corpus division.

| Sample | Tokens | Fields | Code points | Recomputed per field | Recomputed per code point | Draft and CLI |
|---|---:|---:|---:|---:|---:|---|
| English | 99 | 79 | 448 | 1.265206 | 0.225636 | 1.27 / 0.226 |
| Hindi | 459 | 62 | 290 | 7.448452 | 1.579108 | 7.45 / 1.579 |

All four displayed differences are zero. Hindi/English is 5.887148 per field and 6.998478 per code point, matching 5.89× and 7.0×. Dividing the displayed fertility values gives 5.866142. Rounding before division explains that apparent discrepancy. The CLI prints only the fertility ratio.

Line 1 pairs airport traffic with liking morning tea. The cupboard sentences occur at English 7 and Hindi 10. One counterexample suffices to reject strict line alignment. Neither ratio measures cost per equivalent request. The two metrics share token counts. This run has no billing data, generated replies, matched workload or second tokenizer to establish the draft’s causal or routing claims.

## Serving cross-check

The spec describes 4.2B fp16 parameters, 28 layers, 24 query and 8 KV heads, head dimension 128, fp16 KV, one 24 GB L4, 0.92 memory utilization, ~1.6 GB overhead and 4096 maximum length. Each row submits N identical requests together, with fixed prompt P and generation G. The checker compares reported_tok_s to N(P+G)/wall_clock_s and NG/wall_clock_s using num_requests for N. N equals batch_size throughout.

| Prompt + generation | Batch | Reported tok/s | Rebuilt total/s | Generated/s |
|---|---:|---:|---:|---:|
| 512 + 256 | 16 | 883.2 | 883.39 | 294.46 |
| 3584 + 512 | 16 | 1311.4 | 1311.51 | 163.94 |
| 3584 + 512 | 24 | 1607.4 | 1607.33 | 200.92 |
| 3584 + 512 | 32 | 1384.0 | 1383.93 | 172.99 |
| 3584 + 512 | 48 | 1298.5 | 1298.51 | 162.31 |

- Across all 13 rows reported throughput tracks total tokens within 0.20 tok/s at logged precision. The draft rounds batch 16 correctly. Reported rate rises 48.5% while generated rate falls 44.3%. Both lengths change. No GPU utilization counter is supplied.
- Doubling the rounded long peak of 1600 reproduces the draft’s 3200 forecast. Batch 48 is already logged at 1298.5, 1901.5 below forecast. The overall reported peak is 2267.3 at short batch 64.
- Across long batches 24 → 32 → 48, peak KV utilization moves 0.93 → 0.97 → 0.97 and preempted sequences 0 → 7 → 23. Median TTFT rises 500.5 → 636.9 → 955.4 ms while median ITL moves 96.07 → 101.79 → 100.0 ms. These associations warrant a capacity check before assigning cause.
- In 12/13 rows p95 end-to-end latency exceeds wall duration after unit conversion. Long batch 24 shows 69.2213 s versus 61.16 s. Verify timing boundaries before combining those columns. The rates above rely on wall time alone.

## Experiment queue after review

1. Hold encoded text fixed and change only field counting. Inspect both double spaces and a single-space control. Log each line and both language ratios.
2. Restore case alone with field counting unchanged. Compare acronyms, ordinary text and Hindi. Test NFC separately with canonical equivalents and unchanged controls.
3. Reuse frozen line counts to compare equal-line means against pooled ratios. Vary line lengths deliberately. Check the unused seed as a negative control.
4. Validate parallel IDs before benchmarking four languages and two tokenizers. Compare per-field and matched-sentence rates, with uncertainty over aligned IDs.
5. Derive KV capacity under explicit units, check against both sweeps, cross-check generation rate via token share and request timing, and seek scheduler evidence before predicting a deployment gain.

No correction, optimization or production routing decision has been tested here.
