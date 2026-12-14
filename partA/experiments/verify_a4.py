"""Read-only checks for memo inputs, wrapper IDs and native normalization."""
import csv
import json
import math
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

from benchmark import A, LOCALES, encoders


def check():
    gpt, xlm = encoders()
    assert xlm.padding is None and xlm.truncation is None
    norm = xlm.normalizer.normalize_str
    for probe in ("e\u0301", "é", "Ａ", "A"):
        print(ascii(probe), gpt.encode_ordinary(probe), ascii(norm(probe)),
              xlm.encode(probe, add_special_tokens=False).ids)
    with (A/"results/tokenizer_comparison.csv").open() as f:
        rows = list(csv.DictReader(f))
    source = [json.loads(line) for line in (A/"corpus/test.jsonl").read_text().splitlines()]
    assert len({r["id"] for r in source}) == len(source) == 2974
    expected = ((r["id"], lang, r[lang]) for r in source for lang in LOCALES)
    edits = Counter()
    totals, changes = Counter(), Counter()
    for row, (key, lang, text) in zip(rows, expected, strict=True):
        assert (row["id"], row["locale"]) == (key, lang)
        assert unicodedata.is_normalized("NFC", text)
        g = gpt.encode_ordinary(text)
        assert gpt.decode_bytes(g) == text.encode() and 50256 not in g
        x = xlm.encode(text, add_special_tokens=False).ids
        assert xlm.encode(text, add_special_tokens=True).ids == [0, *x, 2]
        assert not {0, 1, 2, 3, 250001}.intersection(x)
        normalized = norm(text)
        changes[lang] += normalized != text
        if normalized != text:
            for op, i, j, k, m in SequenceMatcher(None, text, normalized).get_opcodes():
                if op != "equal":
                    edits[lang, ascii(text[i:j]), ascii(normalized[k:m])] += 1
        for model, count in (("gpt2", len(g)), ("xlmr", len(x))):
            assert count == int(row[model])
            totals[model, lang] += count
    print("Character edits", edits)
    print("Native XLM-R changes", dict(changes))
    with (A/"results/language_summary.csv").open() as f:
        summaries = {(r["tokenizer"], r["locale"]): r for r in csv.DictReader(f)}
    stats = json.loads((A/"results/paired_statistics.json").read_text())["contrasts"]
    for lang in LOCALES:
        fields = []
        for model in ("gpt2", "xlmr"):
            row = summaries[model, lang]
            total = totals[model, lang]
            mean = total / len(source)
            ratio = total / totals[model, "en-US"]
            assert int(row["n"]) == len(source) and int(row["tokens"]) == total
            assert math.isclose(mean, float(row["mean"])) and math.isclose(ratio, float(row["vs_en"]))
            fields.append(f"{mean:.2f} ({ratio:.2f}×)")
        change = 100 * (totals["xlmr", lang] / totals["gpt2", lang] - 1)
        assert math.isclose(change, stats[f"{lang} xlmr/gpt2"]["percent_change"])
        print(lang, *fields, f"{change:+.2f}%")


if __name__ == "__main__":
    check()
