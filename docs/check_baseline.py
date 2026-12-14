"""Reconstruct v0 from the inputs without calling fertility.py. Run from repo root."""
import csv
from fractions import Fraction
from pathlib import Path
from statistics import mean
from unicodedata import normalize

import tiktoken

ROOT = Path("starter_kit") if Path("starter_kit").is_dir() else Path(".")


def sample(language: str) -> tuple[float, float]:
    source = ROOT / "corpus_sample" / f"{language}_sample.txt"
    texts = [normalize("NFC", s.strip()).lower()
             for s in source.read_text(encoding="utf-8").splitlines() if s.strip()]
    encoder = tiktoken.get_encoding("gpt2")
    tokens = [len(encoder.encode(s)) for s in texts]
    fields = [1 + s.count(" ") for s in texts]
    lengths = list(map(len, texts))
    metrics = tuple(float(mean(map(Fraction, tokens, counts))) for counts in (fields, lengths))
    print(language, len(texts), sum(tokens), sum(fields), sum(lengths), *metrics)
    return metrics


def serving() -> None:
    with (ROOT / "bench/bench_log.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    print("prompt batch reported total/s generated/s")
    for row in rows:
        prompt, generated, requests = (int(row[k]) for k in ("prompt_len", "gen_len", "num_requests"))
        rate = requests / float(row["wall_clock_s"])
        print(prompt, row["batch_size"], row["reported_tok_s"],
              round(rate * (prompt + generated), 2), round(rate * generated, 2))
    print("p95 above wall", sum(float(r["e2e_ms_p95"]) > 1000 * float(r["wall_clock_s"])
                                for r in rows), "of", len(rows))


if __name__ == "__main__":
    print("language lines tokens fields codepoints fertility tokens/codepoint")
    eng, hin = sample("eng"), sample("hin")
    print("ratios", hin[0] / eng[0], hin[1] / eng[1])
    print("rounded inputs", 7.45 / 1.27, 1.579 / 0.226)
    serving()
