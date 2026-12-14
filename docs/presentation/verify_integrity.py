"""Read-only comparison against the submission's SHA-256 inventory."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "docs/checksums.sha256"


def inventory(directory):
    for path in directory.iterdir():
        if path == ROOT / ".git":
            continue
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink: {path}")
        if path.is_dir():
            if path != ROOT / ".venv" and path.name != "__pycache__":
                yield from inventory(path)
        elif path != LOCK and path.name != ".DS_Store":
            yield path.relative_to(ROOT).as_posix()


def integrity():
    actual = set(inventory(ROOT))
    expected = {}
    for line in LOCK.read_text(encoding="utf8").splitlines():
        digest, name = line.split("  ", 1)
        if name in expected:
            raise ValueError(f"Duplicate inventory entry: {name}")
        expected[name] = digest
    if actual != expected.keys():
        raise ValueError(f"Missing: {sorted(expected.keys()-actual)}. Unexpected: {sorted(actual-expected.keys())}")
    for name, digest in expected.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {name}")
    return len(expected)


if __name__ == "__main__":
    try:
        print(f"Verified {integrity()} file digests. No unexpected files.")
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Integrity failed: {exc}")
