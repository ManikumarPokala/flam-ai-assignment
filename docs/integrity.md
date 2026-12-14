# Verify the public submission

From a clean checkout with LF line endings, run this read-only check using Python 3.10 or later.

~~~sh
python3 -B docs/presentation/verify_integrity.py
~~~

No Git history, model downloads, assignment PDF or external packages are required. A mismatch exits nonzero. Investigate the named path before making changes. Never refresh the baseline to clear an error. The [evidence index](evidence-index.md) covers separate numerical checks.

## How the records fit together

1. The [original manifest](presentation/evidence-manifest.json) fixes 43 SHA-256 values. The verifier checks 40 files in place and three archived originals.
2. The [Phase 2 record](presentation/post-baseline.json) ties each original document to its archive and approved replacement. For the evidence index and four figure validators, each path in `previous_supplement_hashes` identifies the pre-migration digest and the same path in `supplements` gives the Phase 2 digest. The older supplement digests are provenance only. Their pre-migration source bytes are not bundled.
3. The [Phase 3 transition](presentation/cleanup.json) removes the private interview guide and superseded README draft from the 64-file inventory. Their historical hashes remain in Phase 2. Neither file may reappear. Four replacements preserve the preceding bytes as plain text. Adding those four archives and the transition record brings the total to 67 files.

| Previous bytes | Current file | Reason |
|---|---|---|
| [Original README](presentation/baseline/README.md.txt) | [README](../README.md) | Promote the reviewed A–C overview and reproduction guidance. |
| [Original disclosure](presentation/baseline/AI_USAGE.md.txt) | [AI disclosure](../AI_USAGE.md) | Consolidate AI contributions, errors and verification limits. |
| [Original ignore rules](presentation/phase2/gitignore.txt) | [Ignore rules](../.gitignore) | Keep secrets, caches and private drafts out of Git. |
| [Phase 2 index](presentation/phase2/evidence-index.md.txt) | [Evidence index](evidence-index.md) | Link the cleanup record. |
| [Phase 2 instructions](presentation/phase2/integrity.md.txt) | This guide | Document the inventory transition. |
| [Phase 2 verifier](presentation/phase2/verify_integrity.py.txt) | [Verifier](presentation/verify_integrity.py) | Check the new inventory and preserve both previous manifests. |

Archived text refers to its historical location. For example, compare the original and current README with `diff -u docs/presentation/baseline/README.md.txt README.md`. A difference returns status 1.

## Trust boundary

Before executing unfamiliar code, compare the following hashes with the independently retained review record.

~~~sh
shasum -a 256 docs/presentation/evidence-manifest.json docs/presentation/post-baseline.json docs/presentation/phase2/verify_integrity.py.txt docs/presentation/cleanup.json docs/presentation/verify_integrity.py
~~~

The verifier pins all three manifests and the original Phase 2 verifier. Each verifier's internal source digest masks only its own inventory pin with 64 ASCII zeros to break the hash cycle. The actual pin must separately match the inventory bytes. A coordinated replacement of code and records requires an external fingerprint to detect.

Inventory checks use relative paths and bytes. Root Git metadata, the root virtual environment, Python cache directories and .DS_Store files are excluded. Git ignore rules do not expand these exclusions. Even an ignored local .env file will fail this clean submission check. Missing files, unexpected files and symlinks in scope fail. Empty directories, permissions, staging and Git history are outside scope.
