"""Build the aligned MASSIVE test slice from pinned, per-locale Parquet files."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from unicodedata import normalize

import duckdb

OUT = Path(__file__).resolve().parents[1] / "corpus"
REV = "ed58ac423a2f4121720918bf5301577edce4ffd3"
BASE = f"https://huggingface.co/datasets/AmazonScience/massive/resolve/{REV}"
LANGS = ("en-US", "hi-IN", "kn-IN", "ta-IN")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(folder: Path) -> None:
    rows = {}
    sources = {}
    for lang in LANGS:
        url = f"{BASE}/{lang}/test/0000.parquet"
        path = folder / lang
        subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-filesize", "1000000",
                        "--max-time", "60", "-o", str(path), url], check=True)
        records = duckdb.connect().execute(
            "SELECT id, locale, scenario, intent, utt FROM read_parquet(?)", [str(path)]
        ).fetchall()
        seen = set()
        changed = 0
        for key, locale, scenario, intent, text in records:
            if key in seen or locale != lang or not text.strip() or "\ufffd" in text:
                raise ValueError((lang, key))
            seen.add(key)
            meta = dict(id=key, scenario=scenario, intent=intent)
            item = rows.setdefault(key, meta.copy())
            if any(item[k] != v for k, v in meta.items()):
                raise ValueError(f"metadata mismatch {key}")
            item[lang] = normalize("NFC", text)
            changed += item[lang] != text
        sources[lang] = dict(url=url, sha256=digest(path.read_bytes()), bytes=path.stat().st_size,
                             rows=len(seen), nfc_changed=changed)
    if len(rows) != 2974 or any(set(LANGS) - r.keys() for r in rows.values()):
        raise ValueError("Unexpected or incomplete ID set")
    data = "".join(json.dumps(rows[k], ensure_ascii=False) + "\n" for k in sorted(rows, key=int)).encode()
    manifest = dict(files=sources, sha256=digest(data), scenarios=len({r["scenario"] for r in rows.values()}),
                    intents=len({r["intent"] for r in rows.values()}))
    lock = OUT / "manifest.json"
    if lock.exists() and json.loads(lock.read_text()) != manifest:
        raise ValueError("Corpus drift against recorded manifest")
    (OUT / "test.jsonl").write_bytes(data)
    lock.write_text(json.dumps(manifest, indent=2) + "\n")
    print(lock.read_text())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        build(Path(folder))
