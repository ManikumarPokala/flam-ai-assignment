"""Test the report's word-length explanation and vary the matched task mix offline."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

A = Path(__file__).resolve().parents[1]
LANGS = ("en-US", "hi-IN", "kn-IN", "ta-IN")
MODELS = ("gpt2", "xlmr")


def word_length(lines):
    words = [w for line in lines for w in line.split()]
    points = sum(map(len, words))
    return f"{points}/{len(words)} = {points/len(words):.4f}"


def load():
    requests = [json.loads(line) for line in (A/"corpus/test.jsonl").read_bytes().splitlines()]
    if len(requests) != len({r["id"] for r in requests}):
        raise ValueError("Duplicate request ID")
    expected = ((r, lang) for r in requests for lang in LANGS)
    totals = defaultdict(int)
    groups = defaultdict(lambda: defaultdict(int))
    with (A/"results/tokenizer_comparison.csv").open() as stream:
        for (r, lang), row in zip(expected, csv.DictReader(stream), strict=True):
            if (r["id"], lang) != (row["id"], row["locale"]):
                raise ValueError(f"Unpaired count for {r['id']} / {lang}")
            for key in ("words", "codepoints", "graphemes", *MODELS):
                count = int(row[key])
                groups[r["scenario"]][lang, key] += count
                totals[lang, key] += count
            if lang == LANGS[0]:
                groups[r["scenario"]]["n"] += 1
                totals["n"] += 1
    return requests, totals, groups


def ratio(group, model):
    return group["hi-IN", model] / group["en-US", model]


def main():
    requests, total, groups = load()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", type=int, choices=sorted(groups),
                        help="Show token totals for a single MASSIVE scenario")
    args = parser.parse_args()
    print("Non-whitespace code points per word")
    for lang, sample in zip(LANGS[:2], ("eng", "hin")):
        lines = (A.parent/f"corpus_sample/{sample}_sample.txt").read_text(encoding="utf8").splitlines()
        print(lang, "starter", word_length(lines), "matched", word_length(r[lang] for r in requests))

    print(f"\n{total['n']} IDs, {len(groups)} scenarios. Ratios of pooled rates vs English")
    print("model  locale    /word   /point   /graph /request     tokens")
    for model in MODELS:
        for lang in LANGS:
            rel = total[lang, model] / total["en-US", model]
            rates = [rel * total["en-US", k] / total[lang, k]
                     for k in ("words", "codepoints", "graphemes")]
            print(model, lang, *(f"{x:8.4f}" for x in (*rates, rel)), f"{total[lang, model]:10d}")
        # Remove the same scenario in both languages, retaining the original ID weights.
        kept = [ratio({k: v - group[k] for k, v in total.items()}, model)
                for group in groups.values()]
        by = {s: ratio(group, model) for s, group in groups.items()}
        print(f"Hindi/English omitting one scenario: {min(kept):.4f}–{max(kept):.4f}")
        print(f"Within scenarios: {sum(x < 1 for x in by.values())}/{len(groups)} below 1")
        selected = [args.scenario] if args.scenario is not None else [min(by, key=by.get), max(by, key=by.get)]
        for s in selected:
            g = groups[s]
            print(f"  Scenario {s} (n={g['n']}): {g['hi-IN', model]}/{g['en-US', model]} = {by[s]:.4f}")
    if args.scenario is not None:
        first = next(r for r in requests if r["scenario"] == args.scenario)
        print("First ID", first["id"], first["en-US"], "|", first["hi-IN"])


if __name__ == "__main__":
    main()
