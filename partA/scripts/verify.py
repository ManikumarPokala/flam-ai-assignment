"""Offline checks. Recompute ratios with rational arithmetic and inspect every ID."""
import csv
import hashlib
import json
import math
import re
import unicodedata as ud
from fractions import Fraction
from pathlib import Path

import regex
import tiktoken

A = Path(__file__).resolve().parents[1]


def corpus() -> None:
    lock = json.loads((A/"corpus/manifest.json").read_text())
    data = (A/"corpus/test.jsonl").read_bytes()
    assert hashlib.sha256(data).hexdigest() == lock["sha256"]
    rows = [json.loads(line) for line in data.splitlines()]
    ids = [int(r["id"]) for r in rows]
    assert ids == sorted(set(ids)) and len(ids) == 2974
    for lang in ("en-US", "hi-IN", "kn-IN", "ta-IN"):
        assert lock["files"][lang]["rows"] == len(ids)
        assert all(r[lang].strip() and ud.is_normalized("NFC", r[lang]) for r in rows)
    for k in ("scenario", "intent"):
        assert len({r[k] for r in rows}) == lock[k+"s"]
    print("Corpus OK", len(rows), lock["scenarios"], lock["intents"])


def audit() -> None:
    enc = tiktoken.get_encoding("gpt2")
    results = json.loads((A/"results/summary.json").read_text())
    with (A/"results/counts.csv").open() as stream:
        counts = list(csv.DictReader(stream))
    assert len(counts) == 160 and len(results) == 8
    for variant, record in results.items():
        expected = {}
        for lang in ("eng", "hin"):
            lines = (A.parent/f"corpus_sample/{lang}_sample.txt").read_text().splitlines()
            rows = [r for r in counts if r["variant"] == variant and r["lang"] == lang]
            triples = []
            for i, (line, r) in enumerate(zip(lines, rows, strict=True), 1):
                s = line.strip()
                if variant != "raw":
                    s = ud.normalize("NFC", s)
                if variant not in ("case", "combined"):
                    s = s.lower()
                words = len(re.findall(r"\S+", s)) if variant in ("whitespace", "combined") else s.count(" ")+1
                units = sum(1 for _ in regex.finditer(r"\X", s)) if variant == "grapheme" else len(s)
                triple = (len(enc.encode_ordinary(s)), words, units)
                assert int(r["line"]) == i and triple == tuple(int(r[k]) for k in ("tokens","fields","units")), (variant, lang, i, triple, r)
                triples.append(triple)
            tokens, fields, units = zip(*triples)
            expected[lang+"_tokens"] = sum(tokens)
            for key, denom in (("_f", fields), ("_u", units)):
                expected[lang+key] = (Fraction(sum(tokens), sum(denom)) if variant in ("pooled","combined")
                                      else sum(map(Fraction, tokens, denom))/len(tokens))
        for key in ("f","u"):
            expected["ratio_"+key] = expected["hin_"+key]/expected["eng_"+key]
        for k, value in expected.items():
            assert math.isclose(record["values"][k], value, abs_tol=1e-12, rel_tol=0), (variant,k,float(value))
            diff = float(value) - results["baseline"]["values"][k]
            assert abs(diff-record["delta"][k]) < 1e-12
    print("Audit OK", len(counts), "rows and", len(results), "summaries")


if __name__ == "__main__":
    corpus()
    audit()
