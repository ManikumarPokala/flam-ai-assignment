# Engineering notebook

13 December 2026 · IST · commands run from the project root

### 22:21:01 — Is the extracted project ready?

Ran `pwd; git rev-parse --show-toplevel; git remote -v; git status -u; ls -la; ls -l bench corpus_sample` and `.venv/bin/python -V; .venv/bin/python -m pip check; .venv/bin/python -m pip freeze; uname -m; sysctl -n machdep.cpu.brand_string`.

Root matched, main unborn, eight untracked project files. Python 3.14.5, dependencies consistent. arm64 returned, CPU brand access denied. CPU model unnecessary for token counting. Next verify original materials.

### 22:21:14–22:21:22 — Are the local inputs authentic?

Ran `unzip -Z1 ../starter_kit.zip; cat corpus_sample/* bench/bench_log.csv` and the byte comparison in [the audit](docs/baseline-audit.md#reproduce-from-the-current-root). Six matches. The first sentences describe different subjects. Check alignment before using any paired statistic.

### 22:21:22 — Can the original deck numbers be recovered?

Ran `.venv/bin/python fertility.py --corpus eng=corpus_sample/eng_sample.txt --corpus hin=corpus_sample/hin_sample.txt --tokenizer gpt2`. English 1.27 and 0.226, Hindi 7.45 and 1.579, ratio 5.89. Displayed inputs suggest 5.87. Check full precision before treating this as an error.

PDF inspection in this interval hit two dead ends. `which pdftotext` failed and the default Python lacked pypdf. Retried with the cached package, without changing project dependencies.

~~~sh
PYTHONPATH=~/.cache/uv/archive-v0/Xde-uwG0p74cecsX python3 -c 'import pypdf; print(*(p.extract_text() for p in pypdf.PdfReader("../AI_Intern_Assignment_2026.pdf").pages))'
~~~

Read the evidence rule and defense requirements. Keep proposed explanations separate from measurements.

### 22:21:41 — Can independent arithmetic explain both sections?

Ran `.venv/bin/python docs/check_baseline.py; grep -n '  ' corpus_sample/*; head -1 corpus_sample/*`. Full precision gives 5.887148 versus 5.866142 from displayed values. Drop the rounding concern. Double spaces at English 7 and Hindi 10 merit isolation. Total token rate fits all 13 rows, but generated rate falls from 294.46 to 163.94 at batch 16 as the workload changes. Check clock definitions before using latency percentiles. Await review before ablations.

### 22:22:23 — Is the pip warning a dependency failure?

Ran `.venv/bin/python -m pip check --disable-pip-version-check --no-cache-dir`. No broken requirements. The earlier cache warning does not block this baseline. Next preserve the audit for review.

### 22:25:13 — Can we reproduce v0 before isolating changes?

Ran `df -h .; sed -n '19,100p' fertility.py` and the [original command](docs/methodology.md). 18 GiB available. Same 1.27 / 7.45 and 0.226 / 1.579, ratio 5.89. Retain the untouched baseline. FLORES and IN22-Gen pages required access agreements. Switched to MASSIVE for localized assistant requests. A guessed loader URL returned 401. The dataset-specific path worked with `curl -fsSL https://huggingface.co/datasets/AmazonScience/massive/raw/main/massive.py`. Checked individual locale version and Parquet metadata before fetching data.

### 22:26:46–22:27:02 — Does the test split join without exclusions?

DuckDB was absent. Ran `uv pip install --python .venv/bin/python duckdb` before building. Version 2.0.1, 17.2 MiB download. Ran `.venv/bin/python partA/scripts/corpus.py` then `wc -lc partA/corpus/test.jsonl; shasum -a 256 partA/corpus/test.jsonl`. All four test files joined on 2,974 distinct IDs, 18 scenarios, 59 observed intents. NFC changed 0/114/28/19 texts in en/hi/kn/ta order. Stored [source hashes and output digest](partA/corpus/manifest.json). Keep the ID join and avoid assuming exact translations.

### 22:27:23 — Which single changes move the comparison?

Ran `.venv/bin/python partA/experiments/audit.py`. The [contrast table](partA/analysis.md) records all outputs. Starting at 5.887148, whitespace alone gave 5.922121, case alone 6.058958 and pooling alone 5.907625. The combined diagnostic was 6.113730. Grapheme segmentation moved the unit ratio from 6.998478 to 10.857013. Removing NFC and changing the seed separately left the rates unchanged. Test whether the NFC null is sample-specific.

### 22:27:50–22:27:59 — Can independent counting and small probes explain the effects?

Ran `.venv/bin/python partA/scripts/verify.py` and `.venv/bin/python partA/experiments/probes.py`. All 160 rows and eight summaries passed. The synthetic decomposed accent fell from three tokens to one under NFC. Double spaces overcounted fields while tabs and nonbreaking spaces undercounted. Keep NFC as a documented choice and separate the field-count defect from the input policy. See [probe output](partA/results/probes.json).

### 22:29:20–22:29:28 — Are the artifacts repeatable?

Piping pip output through head caused BrokenPipeError. Retried with `.venv/bin/python -m pip install --no-index -r partA/requirements.txt --no-cache-dir --quiet && .venv/bin/python -m pip check --no-cache-dir`. No broken requirements. Repeated the archive comparison above, six matches. Ran `shasum -a 256 partA/results/*` before and after rerunning audit.py, probes.py and verify.py per [methods](docs/methodology.md). Identical hashes. Next evaluate matched requests with a second tokenizer in A3.

### 22:33:00–22:33:56 IST · 13 December 2026 — Can the frozen data and tokenizers be reproduced?

Ran `shasum -a 256 partA/results/* partA/corpus/* fertility.py > .venv/a3.before` and `.venv/bin/python partA/scripts/verify.py`. Original audit and corpus passed. Rebuilt against the lock outside the A1 directory using the following command.

~~~sh
.venv/bin/python - <<'PY'
import tempfile,shutil
from pathlib import Path
from partA.scripts import corpus
with tempfile.TemporaryDirectory(dir=".venv") as t:
 p=Path(t)
 shutil.copy(corpus.OUT/"manifest.json",p)
 corpus.OUT=p
 corpus.build(p)
PY
~~~

Matched the manifest including the four downloaded source hashes, metadata checks and JSONL digest. Resolved the XLM-R revision with `curl -fsSL https://huggingface.co/api/models/FacebookAI/xlm-roberta-base`. Downloaded only the pinned tokenizer JSON. Checked its SHA-256 and inspected the serialized normalizer and pretokenizer. Found the GPT-2 project license is Modified MIT, distinct from tiktoken's MIT license. Retain native encoder processing.

### 22:33:56–22:34:18 — Does changing the tokenizer alter the language gap?

Ran `.venv/bin/python partA/experiments/benchmark.py` then `.venv/bin/python partA/experiments/statistics.py`. Counted 11,896 paired locale rows and zero unknown pieces. [Results](partA/analysis.md#paired-comparisons) show Hindi/English dropping from 7.1505 to 1.2119. Unexpectedly Tamil/Kannada reversed from 1.1295 to 0.9650. The same localized tasks can have different relative costs in token units. Verify independently before drawing conclusions about routing.

### 22:34:51–22:35:49 — Is the difference an artifact of wrappers or sampling?

Ran `.venv/bin/python partA/scripts/verify_a3.py`. Batch encodings agreed after excluding XLM-R wrappers. Eight SQL summaries, 16 contrasts and 32 intervals passed. Reran both A3 scripts and verifier between these checks.

~~~sh
shasum -a 256 partA/results/{tokenizer_comparison.csv,language_summary.csv,paired_statistics.json} > .venv/a3.first
.venv/bin/python partA/experiments/benchmark.py
.venv/bin/python partA/experiments/statistics.py
.venv/bin/python partA/scripts/verify_a3.py
shasum -a 256 -c .venv/a3.first
shasum -a 256 -c .venv/a3.before
.venv/bin/python -m pip install --no-index --no-cache-dir -q -r partA/requirements-a3.txt
~~~

All digests matched. Repeated ZIP comparisons for the six starter files also passed. Direct dependencies already satisfied. Retain mean matched input tokens as the volume metric. Await A3 review before A4.

### 22:38:21–22:39:04 IST · 13 December 2026 — Do special tokens or normalization qualify the A3 result?

Recorded `shasum -a 256 partA/results/* partA/corpus/* > .venv/a4.before`. Repeated the isolated manifest rebuild from the 22:33 entry and ran `.venv/bin/python partA/scripts/verify.py` and `.venv/bin/python partA/scripts/verify_a3.py`. Both passed, including all 32 interval endpoints. Ran `.venv/bin/python partA/experiments/verify_a4.py`. GPT-2 round-tripped input bytes. XLM-R added exactly two wrapper IDs when enabled. All memo values reproduced. Shared NFC inputs still yielded 420 Kannada and one Tamil string changed by XLM-R native normalization. Retain the original counts and qualify the comparison as end-to-end tokenization.

### 22:39:04–22:39:34 IST — Can the decision fit on one page without overstating costs?

Ran `cupsfilter -i text/plain -m application/pdf -o media=A4 partA/recommendation.md > .venv/a4.pdf 2>.venv/a4.log`. Checked with `PYTHONPATH=~/.cache/uv/archive-v0/Xde-uwG0p74cecsX python3 -c 'import pypdf; p=pypdf.PdfReader(".venv/a4.pdf");print(len(p.pages),p.pages[0].mediabox,p.pages[0].extract_text()[-100:])'`. Trailing whitespace obscured the text ending. Rechecked with whitespace collapsed and confirmed the final sentence on page one. Added character edit reporting and reran verify_a4.py. See the [checklist](docs/submission-checklist.md) for counts. Ran `shasum -a 256 -c .venv/a4.before`, the original ZIP comparison and `.venv/bin/python -m pip check --no-cache-dir`. All passed. Hold routing steady pending a production comparison. Await A4 review.

### 22:44:14 IST · 13 December 2026 — What does the original log support?

Read `cat bench/* REPORT_v0.md` and repeated the ZIP comparison from the baseline audit. All six files matched. Recorded `shasum -a 256 partA/results/* > .venv/b.before`. The log counts distinct preempted sequences. Test whether the long-run transition matches KV capacity.

### 22:44:35–22:44:58 IST — Does a memory budget predict the transition?

Ran `.venv/bin/python partB/calculations/reconcile.py` and `.venv/bin/python partB/experiments/verify.py`. The spec predicts 25.72 full-length equivalents. Batch 24 divided by observed utilization implies 25.81. Preemptions appear at the next tested batch, 32. The total-token interpretation fits all 13 rows. Long batch 24 gives 200.9156 versus 200.925 generated tokens/s by the two paths. Reject linear scaling. The 12 p95/wall inconsistencies prevent a reliable tail-latency conclusion. Propose replaying 48 as two groups of 24 and measuring queue delay and KV-driven preemptions.

### 22:45:59 IST — Are the outputs stable?

Ran `shasum -a 256 partB/results/* > .venv/b.first`, then `python3 partB/calculations/reconcile.py && python3 partB/experiments/verify.py && shasum -a 256 -c .venv/b.first && shasum -a 256 -c .venv/b.before`. Both Part B outputs and all six Part A results matched. Original ZIP comparisons passed again. The predicted 23.8% gain depends on repeating the logged batch-24 run twice without extra overhead. No GPU test was conducted. Await Part B review.

### 22:48:06 IST · 13 December 2026 — Which resource constrains the decision?

Read Part C in ../AI_Intern_Assignment_2026.pdf using cached pypdf. Ran `cat partA/recommendation.md; cat partB/results/capacity.json; shasum -a 256 part{A,B}/results/* > .venv/c.before`. The PDF allows one A100 while the updated brief permits two. Keep the experiment feasible on one. Neither Part A's input counts nor the L4 sweep measures language quality or A100 speed. Base the proposal on review capacity and a fixed GPU reservation.

### 22:48:39–22:49:02 IST — Can a blinded test fit both time limits?

Revised the initial memo to make the per-language gate and weekly schedule explicit. Checked the final arithmetic with
`python3 -c 'print(2*(6*120+20),8*3600/1480,8/672*100,8/336*100,260*3/60,260*4/60,140*4/60,72/120)'`.
The plan allows 1,480 replies at an average budget of 19.46 s each. Review takes an estimated 13–17.33 h, with a maximum of 9 h 20 min in week two. The 60% threshold is a proposed product decision rule. These are planning numbers only.

Ran `cupsfilter -i text/plain -m application/pdf -o media=A4 partC/memo.md > .venv/c.pdf 2>.venv/c.log`. Cached pypdf confirmed one 595 × 842 point page including the final sentence. Pagination depends on the Markdown renderer. Rechecked prior work without regenerating outputs.

~~~sh
.venv/bin/python partA/scripts/verify.py
.venv/bin/python partA/scripts/verify_a3.py
.venv/bin/python partA/experiments/verify_a4.py
.venv/bin/python partB/experiments/verify.py
shasum -a 256 -c .venv/c.before
~~~

All checks passed, including all eight prior result hashes. Await memo review. No model or reviewer experiment was run.

### 22:53:16–22:54:03 IST — Part C review revision

Reread PDF page 3. It specifies one A100 only, superseding the two-scenario draft. Checked the example interval with `python3 -c 'p=.6;n=120;z=1.96;print([(p+z*z/(2*n)+s*z*(p*(1-p)/n+z*z/(4*n*n))**.5)/(1+z*z/n) for s in (-1,1)])'`. The illustrative 95% Wilson limits are 51.1% and 68.3%. Ties stay in the denominator. Week one includes the pilot and tops out at 120 × 4 = 480 minutes. Week two tops out at 140 × 4 = 560 minutes. Both fit before Day 14. Rendered and visually checked the one-page PDF with PyMuPDF. Ran `shasum -a 256 -c .venv/c.before` and all eight earlier results matched. No preference scores were collected.

## 14 December 2026 · Reproduction review

Follow-up entries are in run order. The 13 December commands above retain historical filenames. The current bootstrap script is [paired_stats.py](partA/experiments/paired_stats.py).

### 1. Would a clean checkout reproduce the audit?

Verified the original 67-file inventory with `python3 -B docs/presentation/verify_integrity.py`, compared all six starter files with the ZIP, and reproduced the 5.89× headline in a Python 3.12.16 environment. The saved line checks passed, but `.venv/bin/python partA/experiments/audit.py` failed before printing a row. Python imported the adjacent bootstrap module as `statistics` and could not find `mean`. The original A2 run preceded the addition of that file.

Renamed the local statistics.py to paired_stats.py and ran the exact same audit command. All eight variants now printed, from 5.887148 at baseline to 6.113730 combined. The A2 CSV and JSON matched their old bytes. The [full replay](README.md#reproduce-the-results) now exercises regeneration from empty output directories.

### 2. Is the result driven by a few tasks or by longer Hindi words?

Ran `python3 -B partA/experiments/sensitivity.py` and repeated it with `--scenario 5`. Non-space code points per word went from 4.2131 in English to 3.8371 in Hindi on matched tasks. The report's premise fails on this sample. Dropping each scenario in turn left the XLM-R ratio in 1.1977–1.2238. Looking within scenarios gave a surprise. Scenario 5 alone reversed the direction, 816/853 = 0.9566. Request 47 changes the country. Treat the range as an exploratory stress test and keep the full sample as primary.

Ran the [two-input example](README.md#reproduce-the-results) on ID 0. Both inputs have eight whitespace fields. GPT-2 returned 8 and 53 tokens, XLM-R 8 and 9. The optional text path shares the benchmark counter and writes no result rows.

### 3. Must overload wait for the last decode step?

Ran `python3 -B partB/experiments/verify.py`. At 32, prompts alone require 13,153,337,344 B against 12,080,000,000 B. The estimated budget fits 29 prompts versus 25 full contexts. Added the unmeasured 26/30 comparison as a way to distinguish admission pressure from later KV growth. No event timings are present.

### 4. Is a ten-pair preference screen fair to the proposed prompt?

Ran `python3 -B docs/presentation/conversational_strategy.py --check`. At a hypothetical independent 60% win probability, a 6/10 cutoff passes 63.31% of single-language pilots and only 40.08% jointly. Removed the small-sample preference veto. Use Day 1 for safety, timing and scoring calibration. Keep the 72/120 rule on separate held-out requests. No reviewer scores were observed.

### 5. Can regenerated evidence be compared without changing it?

Ran `.venv/bin/python -B verify.py --rebuild --fetch-corpus` in a fresh replay environment. Both corpus files and all eight numerical outputs matched the earlier bytes. The previous snapshot remains in Git history, including its draft archives. The current [inventory](docs/integrity.md) verifies a single checkout. The two one-page PDFs are renderings of the Markdown decisions.
