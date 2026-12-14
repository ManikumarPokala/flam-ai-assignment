# Verify the submitted files

Run `python3 -B docs/presentation/verify_integrity.py` from a clean checkout. It compares relative paths and raw file bytes with [checksums.sha256](checksums.sha256). A changed, missing or unexpected file, or a symlink in scope, fails the check. Git metadata, the root virtual environment, Python caches, .DS_Store and the inventory itself are excluded. Preserve the original line endings. For an independent digest check on macOS or Linux run `shasum -a 256 -c docs/checksums.sha256`.

A checksum catches accidental drift. A trusted commit is still needed to authenticate the checksum file. The [pre-review snapshot](https://github.com/ManikumarPokala/flam-ai-assignment/tree/674e75ffaf13229d58c0747050c0d609d5ee2249) retains the previous three inventories, archived drafts and verifier. The current checkout uses one flat inventory. All six starter files, the corpus, its manifest and eight numerical results retain their earlier bytes.

Use [the replay instructions](evidence-index.md#regeneration) for the numerical checks. A successful digest check alone cannot validate a calculation.
