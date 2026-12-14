"""Paired percentile intervals for ratios of means and mean differences."""
import csv
import json
from itertools import combinations

import numpy as np

from benchmark import A, LOCALES

OUT = A / "results"
MODELS = ("gpt2", "xlmr")
ITERATIONS, SEED = 10000, 20261213
UNITS = ("words", "codepoints", "graphemes")


def load():
    with (OUT/"tokenizer_comparison.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    keys = [(json.loads(line)["id"], lang) for line in (A/"corpus/test.jsonl").read_text().splitlines()
            for lang in LOCALES]
    assert [(r["id"], r["locale"]) for r in rows] == keys and len(keys) == 2974*4
    return {col: np.array([int(r[col]) for r in rows]).reshape(-1, 4)
            for col in (*MODELS, *UNITS, "unknown")}


def summarize(data):
    summaries = []
    for model in MODELS:
        for j, lang in enumerate(LOCALES):
            t = data[model][:, j]
            row = dict(tokenizer=model, locale=lang, n=len(t), tokens=t.sum(), mean=t.mean(),
                       median=np.median(t), sample_sd=t.std(ddof=1), p95=np.percentile(t, 95),
                       vs_en=t.sum()/data[model][:, 0].sum(),
                       unknown_requests=(data["unknown"][:, j] > 0).sum() if model == "xlmr" else 0)
            for unit in UNITS:
                denom = data[unit][:, j]
                row[unit] = denom.sum()
                row["tokens_per_"+unit] = t.sum()/denom.sum()
            summaries.append(row)
    with (OUT/"language_summary.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=summaries[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(summaries)


def paired(data):
    # Columns 0..3 GPT-2, 4..7 XLM-R. Each row is one entire request ID.
    matrix = np.column_stack([data[m] for m in MODELS])
    rng = np.random.Generator(np.random.PCG64(SEED))
    n = len(matrix)
    samples = np.empty((ITERATIONS, 8))
    for start in range(0, ITERATIONS, 100):
        block = samples[start:start+100]
        idx = rng.integers(n, size=(len(block), n))
        block[:] = matrix[idx].mean(axis=1)
    means = matrix.mean(axis=0)
    pairs = {}

    def compare(key, a, b):
        ratio = means[a]/means[b]
        pairs[key] = dict(ratio=float(ratio), percent_change=float(100*(ratio-1)),
                          ratio_ci=np.percentile(samples[:, a]/samples[:, b], [2.5, 97.5]).tolist(),
                          difference=float(means[a]-means[b]),
                          difference_ci=np.percentile(samples[:, a]-samples[:, b], [2.5, 97.5]).tolist())
        print(key, round(ratio, 4), np.round(pairs[key]["ratio_ci"], 4), round(100*(ratio-1), 2))

    for k, model in enumerate(MODELS):
        for b, a in combinations(range(4), 2):
            compare(f"{model} {LOCALES[a]}/{LOCALES[b]}", 4*k+a, 4*k+b)
    for j, lang in enumerate(LOCALES):
        compare(f"{lang} xlmr/gpt2", j+4, j)
    result = dict(n=n, iterations=ITERATIONS, seed=SEED, rng="PCG64",
                  method="paired ID bootstrap, pointwise 95% percentile, linear interpolation",
                  contrasts=pairs)
    (OUT/"paired_statistics.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    data = load()
    summarize(data)
    paired(data)
