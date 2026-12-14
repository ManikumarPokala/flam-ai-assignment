"""Supplementary L4 figure. From repository root, Python 3.10+:
python3 -B docs/presentation/throughput.py
python3 -B docs/presentation/throughput.py --check
Only the first command writes the SVG. No network, model or experiment dependencies.
"""
import argparse
import csv
import hashlib
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

from verify_integrity import integrity

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "docs/visuals/throughput-vs-goodput.svg"
BATCHES = (4, 8, 16, 24, 32, 48)
NAVY, BLUE, GREEN, DIM = "#102941", "#436794", "#007564", "#42586B"
RED, GRID, WHITE = "#A73726", "#D9E2E9", "#FFFFFF"
LEFT, SPAN, MAX = 277, 900, 1800


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    keyed = {(int(r["prompt_len"]), int(r["batch_size"])): r for r in rows}
    require(len(keyed) == len(rows) == 13, f"Unexpected rows in {path}")
    return keyed


def evidence():
    integrity()
    raw, results = load("bench/bench_log.csv"), load("partB/results/runs.csv")
    require(raw.keys() == results.keys(), "Run identifiers differ")
    require(sorted(b for p, b in raw if p == 3584) == list(BATCHES), "Long sweep changed")
    rates = {}
    for key, r in raw.items():
        p, b = key
        s = results[key]
        require(all(s[k] == v for k, v in r.items()), f"Source mismatch {key}")
        n, g = int(r["num_requests"]), int(r["gen_len"])
        require(n == b and {512: 256, 3584: 512}[p] == g, f"Workload mismatch {key}")
        wall, total = D(r["wall_clock_s"]), D(r["reported_tok_s"])
        output = D(n*g) / wall
        require(abs(output-D(s["generated_per_s"])) < D("1e-10"), f"Output mismatch {key}")
        require(abs(total-D(n*(p+g))/wall) < D("0.20"), f"Counter mismatch {key}")
        rates[key] = total, output
    return rates


def label(value, series):
    return format(value, ".1f" if series == 0 else ".2f")


def change(a, b, series):
    def percent(x, y):
        return format((y/x-1)*100, "+.1f").replace("-", "−") + "%"
    result = percent(a, b)
    require(result == percent(D(label(a, series)), D(label(b, series))), "Rounding changes claim")
    return result


def figure(rates):
    sweep = [rates[3584, b] for b in BATCHES]
    short, long = rates[512, 16], rates[3584, 16]
    for series in zip(*sweep):
        require(series.index(max(series)) == 3 and series.count(max(series)) == 1, "Peak changed")
    drop = change(sweep[3][1], sweep[-1][1], 1)
    up, down = [change(short[j], long[j], j) for j in range(2)]
    require((drop, up, down) == ("−19.2%", "+48.5%", "−44.3%"), "Review interpretation")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1360", height="1190",
                     viewBox="0 0 1360 1190", role="img", **{"aria-labelledby": "title desc"})
    ET.SubElement(svg, "title", id="title").text = "Reported throughput and generated goodput on one NVIDIA L4"
    ET.SubElement(svg, "desc", id="desc").text = (
        f"Long-context rates peak at batch 24. Generated output change to batch 48 is {drop}. "
        f"At batch 16 the longer workload changes total throughput by {up} and output by {down}.")
    svg.append(ET.Comment(" Supplementary figure. Rebuild with python3 -B docs/presentation/throughput.py "))
    def rect(x, y, w, h, color, **attrs):
        ET.SubElement(svg, "rect", x=str(x), y=str(y), width=str(w), height=str(h), fill=color, **attrs)

    def text(x, y, value, size=20, color=NAVY, bold=False, align="start", **attrs):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill=color, **{
            "font-family": "Arial, Helvetica, sans-serif", "font-size": str(size),
            "font-weight": "700" if bold else "400", "text-anchor": align, **attrs}).text = str(value)

    def axis(y, height):
        for tick in range(0, MAX+1, 300):
            x = LEFT + tick*SPAN//MAX
            rect(x, y, 1, height, DIM if tick == 0 else GRID)
            text(x, y-10, f"{tick:,}", 17, DIM, align="middle")
        text(1298, y-10, "tok/s", 17, DIM, True, "end")

    def pair(key, y, panel):
        p, b = key
        for j, value in enumerate(rates[key]):
            tag = f"{panel}-{p}-{b}-{j}"
            width = value*SPAN/MAX
            require(0 < value <= MAX, tag)
            color = (BLUE, GREEN)[j]
            rect(LEFT, y+26*j, f"{width:.6f}", 20, color, id="bar-"+tag)
            text(LEFT+float(width)+12, y+17+26*j, label(value, j), 19, color, True, id="value-"+tag)

    rect(0, 0, 1360, 1190, WHITE)
    rect(0, 0, 1360, 152, NAVY)
    text(54, 39, "FLAM   /   PART B     •     NVIDIA L4   /   24 GB", 17, "#89E4CA", True)
    text(52, 96, "When total throughput rises but output falls", 47, WHITE, True)
    text(54, 131, "FLM-4B-Instruct on one GPU. Each batch contains simultaneous requests of equal length.", 21, WHITE)
    for x, color, legend in [(54, BLUE, "Reported total (prompt + generated tokens/s)"),
                              (710, GREEN, "Calculated goodput (generated tokens/s)")]:
        rect(x, 181, 30, 17, color)
        text(x+43, 197, legend, 21, color, True)
    text(54, 260, "01    Long-context batch sweep", 31, NAVY, True)
    text(54, 296, "Each request uses 3,584 prompt tokens and 512 generated tokens. Output accounts for one eighth of the total.", 20, DIM)
    rect(42, 565, 1276, 67, "#DDF5ED")
    text(54, 345, "Batch size", 18, DIM, True)
    axis(355, 414)
    for i, b in enumerate(BATCHES):
        y = 362 + i*71
        text(54, y+31, b, 24, NAVY, True)
        if b == 24:
            text(105, y+30, "Observed peak", 19, GREEN, True)
        pair((3584, b), y, "sweep")
    text(54, 815, drop, 31, RED, True)
    text(188, 813, "Generated goodput fell from 200.92 to 162.31 tok/s as batch size doubled from 24 to 48.", 22, NAVY, True)
    rect(54, 841, 1250, 2, GRID)
    text(54, 889, "02    Two workloads at batch 16", 31, NAVY, True)
    text(785, 887, "Total  "+up, 24, BLUE, True)
    text(1030, 887, "Goodput  "+down, 24, RED, True)
    text(54, 938, "Prompt / output tokens", 17, DIM, True)
    axis(948, 134)
    for p, name, y in [(512, "512 / 256", 956), (3584, "3,584 / 512", 1026)]:
        text(54, y+31, name, 23, NAVY, True)
        pair((p, 16), y, "compare")
    text(54, 1120, "Both lengths change. These runs cannot isolate the effect of prompt length or establish a cause.", 21, NAVY, True)
    text(54, 1161, "Sources: bench/bench_log.csv and partB/results/runs.csv. Goodput = requests × output tokens per request ÷ wall seconds.", 17, DIM)
    ET.indent(svg)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True) + b"\n"


def validate(blob, rates):
    root = ET.fromstring(blob)
    ids = {node.get("id"): node for node in root.iter() if node.get("id")}
    require(sum(k.startswith("bar-") for k in ids) == 16, "Bar count")
    for panel, keys in [("sweep", [(3584,b) for b in BATCHES]), ("compare", [(512,16),(3584,16)])]:
        for p,b in keys:
            for j,v in enumerate(rates[p,b]):
                k = f"{panel}-{p}-{b}-{j}"
                bar = ids["bar-"+k]
                require(D(bar.get("x")) == LEFT, k)
                require(abs(D(bar.get("width"))*MAX/SPAN-v) <= D("0.000001"), k)
                require(ids["value-"+k].text == label(v,j), k)
    words = " ".join(root.itertext())
    for term in ["NVIDIA L4", "24 GB", "prompt + generated tokens/s", "Calculated goodput",
                 "Observed peak", "3,584 / 512", "512 / 256", "−19.2%", "+48.5%", "−44.3%",
                 "Both lengths change", "cannot isolate", "wall seconds"]:
        require(term in words, term)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the saved SVG without writing")
    args = parser.parse_args()
    rates = evidence()
    output = figure(rates)
    validate(output, rates)
    if args.check:
        saved = DEST.read_bytes()
        validate(saved, rates)
        require(saved == output, "Saved figure differs from deterministic regeneration")
    else:
        DEST.parent.mkdir(exist_ok=True)
        if DEST.is_symlink() or DEST.parent.is_symlink():
            raise ValueError("Refusing symlink output")
        DEST.write_bytes(output)
    print("Inventory OK. 13 runs, 16 bars and labels, 3 changes, XML OK")
    print(hashlib.sha256(output).hexdigest(), DEST.name)
