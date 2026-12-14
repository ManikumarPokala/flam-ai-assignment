"""Verify the frozen submission offline, or regenerate it in a temporary directory."""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(script, *args, cwd=ROOT):
    print(f"\n> {script}", *args, flush=True)
    subprocess.run([sys.executable, "-B", script, *args], cwd=cwd, check=True)


def rebuild(folder, fetch_corpus):
    # Check wrapper IDs on the frozen rows. This also warms the pinned tokenizer cache.
    run("partA/experiments/verify_a4.py")
    for name in ("bench", "corpus_sample", "partA", "partB"):
        shutil.copytree(ROOT/name, folder/name, ignore=shutil.ignore_patterns("__pycache__", "results"))
    shutil.copy2(ROOT/"fertility.py", folder)
    (folder/".venv").mkdir()
    shutil.copy2(ROOT/".venv/xlmr.json", folder/".venv")
    outputs = []
    for part in ("partA", "partB"):
        results = Path(part)/"results"
        (folder/results).mkdir()
        outputs.extend(results/p.name for p in (ROOT/results).iterdir())
    if fetch_corpus:
        (folder/"partA/corpus/test.jsonl").unlink()
        run("partA/scripts/corpus.py", cwd=folder)
        outputs.extend([Path("partA/corpus/test.jsonl"), Path("partA/corpus/manifest.json")])

    for script in ("partA/experiments/audit.py", "partA/experiments/probes.py",
                   "partA/scripts/verify.py", "partA/experiments/benchmark.py",
                   "partA/experiments/paired_stats.py", "partA/scripts/verify_a3.py",
                   "partB/calculations/reconcile.py", "partB/experiments/verify.py"):
        run(script, cwd=folder)
    for path in sorted(outputs):
        if (ROOT/path).read_bytes() != (folder/path).read_bytes():
            raise SystemExit(f"Regeneration mismatch: {path}")
    print(f"Rebuilt {len(outputs)} files. All bytes match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true", help="Re-run A and B with pinned dependencies")
    parser.add_argument("--fetch-corpus", action="store_true", help="Also download and verify source Parquet files")
    args = parser.parse_args()
    if args.fetch_corpus and not args.rebuild:
        parser.error("--fetch-corpus requires --rebuild")
    if not __debug__:
        parser.error("Enable assertions. Remove -O and PYTHONOPTIMIZE.")
    run("docs/presentation/verify_integrity.py")
    run("partA/experiments/sensitivity.py")
    run("partB/experiments/verify.py")
    for name in ("tokenizers_visuals", "throughput", "l4_capacity", "conversational_strategy"):
        run(f"docs/presentation/{name}.py", "--check")
    print("\nOffline checks passed using saved token counts, the supplied log and planning assumptions.")
    if args.rebuild:
        with tempfile.TemporaryDirectory() as temp:
            rebuild(Path(temp), args.fetch_corpus)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from None
