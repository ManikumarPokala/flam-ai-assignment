"""Verify the Phase 3 working tree offline with Python 3.10+."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "docs/presentation/evidence-manifest.json"
POST = "docs/presentation/post-baseline.json"
SELF = "docs/presentation/verify_integrity.py"
BASE_SHA = "5839406bee72c2956b53233b438e393a1fd82c8fc162d283f1526a3e5120d44c"
POST_SHA = "2f718f25146df76e94a4cd942c904dc390000f2c19e581b3e41d2708ee43df79"


CLEAN = "docs/presentation/cleanup.json"
PHASE2_SHA = "c913ac83f15a6227637df1345197fd4e0390f64fa6456977e8795fa96ae34234"
CLEAN_SHA = "56912b600576a954ca1397f2330d393cf904d6c3bb180594f9b19163539eb45a"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(directory):
    for p in directory.iterdir():
        if p == ROOT / ".git":
            continue
        if p.is_symlink():
            raise ValueError(f"Unexpected symlink: {p}")
        if p.is_dir():
            if p != ROOT / ".venv" and p.name != "__pycache__":
                yield from inventory(p)
        elif p.name != ".DS_Store":
            yield p.relative_to(ROOT).as_posix()


def checked(name, expected):
    p = ROOT / name
    if not p.is_file():
        raise ValueError(f"Missing regular file: {name}")
    data = p.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"SHA-256 mismatch: {name}")
    return data


def check_source(source, pin, masked):
    tag = pin.encode()
    if source.count(tag) != 1 or digest(source.replace(tag, b"0"*64)) != masked:
        raise ValueError("Verifier source changed")


def integrity():
    actual = set(inventory(ROOT))
    baseline = json.loads(checked(BASE, BASE_SHA))["files"]
    record = json.loads(checked(POST, POST_SHA))
    cleanup = json.loads(checked(CLEAN, CLEAN_SHA))
    edits = record["replacements"]
    if len(baseline) != 43 or set(edits) != {"README.md", "AI_USAGE.md"}:
        raise ValueError("Unexpected migration scope")

    # Reconstruct the complete Phase 2 path-to-digest map before applying cleanup.
    expected = dict(baseline)
    for name, change in edits.items():
        archive = f"docs/presentation/baseline/{name}.txt"
        if change["before"] != baseline[name] or change["archive"] != archive:
            raise ValueError(f"Invalid transition: {name}")
        expected[archive] = baseline[name]
        expected[name] = change["after"]
    expected.update(record["supplements"])
    expected.update({BASE: BASE_SHA, POST: POST_SHA, SELF: PHASE2_SHA})
    if len(expected) != 64:
        raise ValueError("Phase 2 inventory size changed")

    removed = cleanup["removed"]
    changes = cleanup["changes"]
    if set(removed) != {"docs/defense-guide.md", "docs/presentation/proposed-readme.md"}:
        raise ValueError("Unexpected removal scope")
    if set(changes) != {".gitignore", "docs/evidence-index.md", "docs/integrity.md", SELF}:
        raise ValueError("Unexpected cleanup scope")
    for name, old in removed.items():
        if expected.pop(name) != old:
            raise ValueError(f"Removal digest mismatch: {name}")
    for name, change in changes.items():
        old = expected.pop(name)
        archive = change["archive"]
        if old != change["before"] or archive in expected:
            raise ValueError(f"Invalid cleanup transition: {name}")
        expected[archive] = old
        if name == SELF:
            check_source(checked(archive, old), POST_SHA, record["verifier_masked_sha256"])
            check_source((ROOT / SELF).read_bytes(), CLEAN_SHA, change["after_masked"])
        else:
            expected[name] = change["after"]

    for name, sha in expected.items():
        checked(name, sha)
    paths = set(expected) | {SELF, CLEAN}
    if actual != paths:
        raise ValueError(f"Missing: {sorted(paths-actual)}. Unexpected: {sorted(actual-paths)}")
    return len(paths)


if __name__ == "__main__":
    try:
        count = integrity()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Integrity failed: {exc}")
    print("Baseline 43/43 (40 unchanged + 3 archived originals). Phase 2 fingerprints verified.")
    print(f"Phase 3 inventory verified: {count} files. No unexpected files.")
