"""Count both tokenizers on each frozen, matched MASSIVE request."""
import csv
import hashlib
import json
import subprocess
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
        subprocess.run(["curl", "-fsSL", "--max-filesize", "15000000", "--retry", "2",
                        URL, "-o", str(path)], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected tokenizer digest")
    xlmr = Tokenizer.from_file(str(path))
    xlmr.no_padding()
    xlmr.no_truncation()
    gpt = tiktoken.get_encoding("gpt2")
    assert (gpt.n_vocab, xlmr.get_vocab_size(), xlmr.token_to_id("<unk>")) == (50257, 250002, 3)
    assert xlmr.encode("hello", add_special_tokens=False).ids == [33600, 31]
    return gpt, xlmr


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
            ids = xlmr.encode(s, add_special_tokens=False).ids
            assert ids and not {0, 1, 2, 250001}.intersection(ids)
            counts.append(dict(id=r["id"], locale=lang, words=len(s.split()), codepoints=len(s),
                               graphemes=len(regex.findall(r"\X", s)), gpt2=len(gpt.encode_ordinary(s)),
                               xlmr=len(ids), unknown=ids.count(3)))
    with (A/"results/tokenizer_comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=counts[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(counts)
    print(len(counts), "paired rows", sum(r["unknown"] for r in counts), "unknown pieces")


if __name__ == "__main__":
    run()
