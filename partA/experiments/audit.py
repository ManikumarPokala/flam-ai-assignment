"""One-factor contrasts against the untouched starter, plus a combined comparison."""
import csv
import json
import random
import runpy
import unicodedata as ud
from pathlib import Path
from statistics import mean

import regex

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "partA/results"
v0 = runpy.run_path(str(ROOT / "fertility.py"))
encode = v0["load_tokenizer"]("gpt2")
variants = ("baseline", "whitespace", "case", "pooled", "raw", "grapheme", "seed42", "combined")


def measure(texts: list[str], variant: str) -> list[dict]:
    random.seed(42 if variant == "seed42" else 1337)
    counts = []
    for i, raw in enumerate(texts, 1):
        s = raw if variant == "raw" else ud.normalize("NFC", raw)
        if variant not in ("case", "combined"):
            s = s.lower()
        words = s.split() if variant in ("whitespace", "combined") else s.split(" ")
        units = len(regex.findall(r"\X", s)) if variant == "grapheme" else len(s)
        counts.append(dict(line=i, tokens=len(encode(s)), fields=len(words), units=units))
    return counts


def metric(rows: list[dict], unit: str, pooled: bool) -> float:
    if pooled:
        return sum(r["tokens"] for r in rows) / sum(r[unit] for r in rows)
    return mean(r["tokens"] / r[unit] for r in rows)


def run() -> None:
    summary, details = {}, []
    for variant in variants:
        scores = {}
        for lang in ("eng", "hin"):
            path = ROOT / f"corpus_sample/{lang}_sample.txt"
            texts = [s.strip() for s in path.read_text(encoding="utf8").splitlines() if s.strip()]
            rows = measure(texts, variant)
            details.extend(dict(variant=variant, lang=lang, **r) for r in rows)
            f, c = [metric(rows, key, variant in ("pooled", "combined")) for key in ("fields", "units")]
            if variant == "baseline":
                orig = v0["analyze"](v0["read_lines"](path), encode)
                assert max(abs(orig[0]-f), abs(orig[1]-c)) < 1e-12
            scores.update({lang+"_f": f, lang+"_u": c, lang+"_tokens": sum(r["tokens"] for r in rows)})
        for key in ("f", "u"):
            scores["ratio_"+key] = scores["hin_"+key] / scores["eng_"+key]
        base = summary["baseline"]["values"] if summary else scores
        summary[variant] = dict(values=scores, delta={k: val-base[k] for k, val in scores.items()})
        print(variant, *(f"{scores[k]:.6f}" for k in
                          ("eng_f", "hin_f", "ratio_f", "eng_u", "hin_u", "ratio_u")),
              scores["eng_tokens"], scores["hin_tokens"])
    (OUT/"summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    with (OUT/"counts.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=details[0])
        writer.writeheader()
        writer.writerows(details)


if __name__ == "__main__":
    run()
