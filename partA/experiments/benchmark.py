"""Count both tokenizers on each frozen, matched MASSIVE request."""
import argparse
import csv
import hashlib
import json
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import regex
import tiktoken
from tokenizers import Tokenizer

A = Path(__file__).resolve().parents[1]
REV = "e73636d4f797dec63c3081bb6ed5c7b0bb3f2089"
URL = f"https://huggingface.co/FacebookAI/xlm-roberta-base/resolve/{REV}/tokenizer.json"
SHA = "a898ea75433890f6610f4e470b8ebeb0c21dce5c8dd61f892eb09eb5919d2e2c"
LOCALES = ("en-US", "hi-IN", "kn-IN", "ta-IN")


def encoders():
    path = A.parent / ".venv/xlmr.json"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            temp = Path(folder) / path.name
            subprocess.run(["curl", "-fsSL", "--max-filesize", "15000000", "--retry", "2",
                            "--max-time", "120", URL, "-o", str(temp)], check=True)
            if hashlib.sha256(temp.read_bytes()).hexdigest() != SHA:
                raise ValueError("Unexpected downloaded tokenizer digest")
            temp.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected tokenizer digest")
    xlmr = Tokenizer.from_file(str(path))
    xlmr.no_padding()
    xlmr.no_truncation()
    gpt = tiktoken.get_encoding("gpt2")
    assert (gpt.n_vocab, xlmr.get_vocab_size(), xlmr.token_to_id("<unk>")) == (50257, 250002, 3)
    assert xlmr.encode("hello", add_special_tokens=False).ids == [33600, 31]
    return gpt, xlmr


def count(text, gpt, xlmr):
    ids = xlmr.encode(text, add_special_tokens=False).ids
    if not ids or {0, 1, 2, 250001}.intersection(ids):
        raise ValueError("XLM-R produced no pieces or a reserved control token")
    return dict(words=len(text.split()), codepoints=len(text),
                graphemes=len(regex.findall(r"\X", text)), gpt2=len(gpt.encode_ordinary(text)),
                xlmr=len(ids), unknown=ids.count(3))


def run():
    source = (A/"corpus/test.jsonl").read_bytes()
    lock = json.loads((A/"corpus/manifest.json").read_text())
    assert hashlib.sha256(source).hexdigest() == lock["sha256"]
    requests = [json.loads(line) for line in source.splitlines()]
    assert len(requests) == len({r["id"] for r in requests}) == 2974
    gpt, xlmr = encoders()
    counts = []
    for r in requests:
        for lang in LOCALES:
            s = r[lang]
            assert s.strip() and unicodedata.is_normalized("NFC", s)
            counts.append(dict(id=r["id"], locale=lang, **count(s, gpt, xlmr)))
    with (A/"results/tokenizer_comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=counts[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(counts)
    print(len(counts), "paired rows", sum(r["unknown"] for r in counts), "unknown pieces")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", action="append", help="Count one NFC input without writing results. Repeatable.")
    args = parser.parse_args()
    if args.text is None:
        run()
        return
    if any(not s.strip() for s in args.text):
        parser.error("each --text must contain non-whitespace text")
    models = encoders()
    for raw in args.text:
        text = unicodedata.normalize("NFC", raw)
        try:
            result = count(text, *models)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(dict(text=text, **result), ensure_ascii=False))


if __name__ == "__main__":
    main()
