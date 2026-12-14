"""Independent batch tokenization, SQL summaries and count-weighted bootstrap check."""
import csv
import json
import math
from pathlib import Path

import duckdb
import numpy as np
import tiktoken
from tokenizers import Tokenizer

A = Path(__file__).resolve().parents[1]
OUT = A / "results"
LANGS = ("en-US", "hi-IN", "kn-IN", "ta-IN")


def validate():
    source = [json.loads(line) for line in (A/"corpus/test.jsonl").read_text().splitlines()]
    with (OUT/"tokenizer_comparison.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 11896
    assert [(r["id"], r["locale"]) for r in rows] == [(r["id"], l) for r in source for l in LANGS]
    texts = [r[l] for r in source for l in LANGS]
    gpt = tiktoken.get_encoding("gpt2").encode_batch(texts)
    xlmr = Tokenizer.from_file(str(A.parent/".venv/xlmr.json"))
    assert xlmr.padding is None and xlmr.truncation is None
    wrapped = xlmr.encode_batch(texts, add_special_tokens=True)
    for r, g, x in zip(rows, gpt, wrapped, strict=True):
        assert x.ids[0] == 0 and x.ids[-1] == 2
        assert len(g) == int(r["gpt2"]) and len(x.ids)-2 == int(r["xlmr"])
        assert x.ids.count(3) == int(r["unknown"])
    db = duckdb.connect()
    db.read_csv(str(OUT/"tokenizer_comparison.csv")).create_view("raw")
    with (OUT/"language_summary.csv").open() as stream:
        summaries = list(csv.DictReader(stream))
    assert len(summaries) == 8
    for r in summaries:
        m = r["tokenizer"]
        assert m in ("gpt2", "xlmr")
        values = db.execute(f"""
            SELECT count(*), sum({m}), avg({m}), median({m}), stddev_samp({m}),
                   quantile_cont({m}, 0.95), sum({m})/sum(words), sum({m})/sum(codepoints),
                   sum({m})/sum(graphemes) FROM raw WHERE locale = ?
        """, [r["locale"]]).fetchone()
        keys = "n tokens mean median sample_sd p95 tokens_per_words tokens_per_codepoints tokens_per_graphemes"
        for key, value in zip(keys.split(), values, strict=True):
            assert math.isclose(float(r[key]), value, rel_tol=1e-12), (r, key, value)
    # Recreate each sample via multiplicities, avoiding indexed means.
    stats = json.loads((OUT/"paired_statistics.json").read_text())
    assert (stats["iterations"], stats["seed"], stats["n"]) == (10000, 20261213, 2974)
    rng = np.random.default_rng(stats["seed"])
    matrix = np.array([[len(g), len(x.ids)-2] for g, x in zip(gpt, wrapped)]).reshape(2974, 8)
    draws = np.array([np.bincount(rng.integers(2974, size=2974), minlength=2974) @ matrix
                      for _ in range(10000)])
    totals = matrix.sum(axis=0)
    labels = [(lang, model) for lang in LANGS for model in ("gpt2", "xlmr")]
    assert len(stats["contrasts"]) == 16
    for key, result in stats["contrasts"].items():
        fixed, contrast = key.split()
        a, b = [labels.index((fixed, item) if fixed in LANGS else (item, fixed))
                for item in contrast.split("/")]
        assert math.isclose(totals[a]/totals[b], result["ratio"], rel_tol=1e-12)
        for metric, sample in (("ratio", draws[:, a]/draws[:, b]),
                               ("difference", (draws[:, a]-draws[:, b])/2974)):
            np.testing.assert_allclose(np.quantile(sample, [.025, .975]), result[metric+"_ci"],
                                       rtol=0, atol=1e-11)
    print("Verified 11896 pairs, 8 SQL summaries, 16 contrasts and 32 intervals")


if __name__ == "__main__":
    validate()
