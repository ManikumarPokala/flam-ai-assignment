"""Supplementary Part A figures. Python 3.10+, standard library, from repository root.

python3 -B docs/presentation/tokenizers_visuals.py
python3 -B docs/presentation/tokenizers_visuals.py --check

Only the first command writes the two SVGs. The second checks the saved bytes
against a fresh in-memory rendering. No experiment imports or network access.
"""
import argparse
import csv
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

from verify_integrity import integrity

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "partA"
OUT = ROOT / "docs/visuals"
NAMES = ("tokenizer-comparison.svg", "denominator-sensitivity.svg")
LANG = {"en-US": "English", "hi-IN": "Hindi", "kn-IN": "Kannada", "ta-IN": "Tamil"}
MODELS = ("gpt2", "xlmr")
UNITS = ("words", "codepoints", "graphemes", "n")
NAVY, BLUE, GREEN, DIM = "#102941", "#436794", "#007564", "#42586B"
MINT, LIGHT, WHITE = "#DEF5ED", "#EFF4F7", "#FFFFFF"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)



def csv_rows(name):
    with (A/"results"/name).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def near(x, y, key):
    check(abs(D(x)-D(y)) < D("1e-10"), key)


def evidence():
    analysis = (A/"analysis.md").read_text(encoding="utf-8")
    config = (A/"experiments/benchmark.py").read_text(encoding="utf-8")
    for phrase in ("byte-level BPE", "SentencePiece Unigram", "50,257 entries",
                   "250,002 entries", "e73636d4", "0.14.0", "0.23.3"):
        check(phrase in analysis, phrase)
    for phrase in ("50257", "250002", "e73636d4", "add_special_tokens=False", "encode_ordinary"):
        check(phrase in config, phrase)
    for path, pin in [("requirements.txt","tiktoken==0.14.0"), ("requirements-a3.txt","tokenizers==0.23.3")]:
        check(pin in (A/path).read_text().splitlines(), pin)
    corpus = (A/"corpus/README.md").read_text(encoding="utf-8")
    counts = {}
    for code, language in LANG.items():
        check(f"| {language} | {code} |" in corpus, code)
        counts[code] = {}
    for row in csv_rows("tokenizer_comparison.csv"):
        group = counts[row["locale"]]
        check(row["id"] not in group, "Duplicate ID")
        group[row["id"]] = row
    for group in counts.values():
        check(len(group) == 2974 and group.keys() == counts["en-US"].keys(), "Matched IDs")
    rates = {}
    for s in csv_rows("language_summary.csv"):
        code, model = s["locale"], s["tokenizer"]
        group = counts[code]
        check(model in MODELS and (code, model) not in rates, "Summary keys")
        total = sum(int(r[model]) for r in group.values())
        check(total == int(s["tokens"]), "Token sum")
        rates[code, model] = []
        for unit in UNITS:
            n = len(group) if unit == "n" else sum(int(r[unit]) for r in group.values())
            check(n == int(s[unit]), unit)
            rate = D(total)/n
            near(rate, s["mean" if unit == "n" else "tokens_per_"+unit], (code,model,unit))
            rates[code, model].append(rate)
    stats = json.loads((A/"results/paired_statistics.json").read_bytes(), parse_float=D)
    check((stats["n"],stats["iterations"],stats["seed"]) == (2974,10000,20261213)
          and "pointwise 95% percentile" in stats["method"], "Bootstrap metadata")
    def interval(key, ratio):
        item = stats["contrasts"][key]
        near(item["ratio"], ratio, key)
        near(item["percent_change"], 100*(ratio-1), key)
        lo, hi = item["ratio_ci"]
        check(lo <= ratio <= hi, key)
        return lo, hi
    rows = []
    for code in LANG:
        g, x = (rates[code, m][-1] for m in MODELS)
        rows.append((code,g,x,x/g,interval(code+" xlmr/gpt2",x/g)))
    ratios = [t/e for t,e in zip(rates["ta-IN","xlmr"],rates["en-US","xlmr"])]
    words = [sum(int(r["words"]) for r in counts[k].values()) for k in ("ta-IN","en-US")]
    check(words[0] < words[1], "Review word count explanation")
    return rows, ratios, interval("xlmr ta-IN/en-US", ratios[-1]), words


def pct(r):
    return f"{100*(r-1):+.2f}%".replace("-", "−")


class Figure:
    def __init__(self, title, subtitle, desc, h):
        self.root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1360", height=str(h),
                               viewBox=f"0 0 1360 {h}", role="img", **{"aria-labelledby":"title desc"})
        ET.SubElement(self.root,"title",id="title").text = title
        ET.SubElement(self.root,"desc",id="desc").text = desc
        self.root.append(ET.Comment(" Rebuild with python3 -B docs/presentation/tokenizers_visuals.py "))
        self.rect(0,0,1360,h,WHITE)
        self.rect(0,0,1360,159,NAVY)
        self.text(52,40,"FLAM   /   PART A     •     MASSIVE 1.1   /   2,974 MATCHED REQUESTS PER LANGUAGE",17,"#89E4CA",True)
        self.text(50,97,title,43,WHITE,True)
        self.text(52,135,subtitle,21,WHITE)

    def rect(self,x,y,w,h,color,**attrs):
        ET.SubElement(self.root,"rect",x=str(x),y=str(y),width=str(w),height=str(h),fill=color,**attrs)

    def text(self,x,y,value,size=20,color=NAVY,bold=False,anchor="start",**attrs):
        ET.SubElement(self.root,"text",x=str(x),y=str(y),fill=color,**{
            "font-family":"Arial, Helvetica, sans-serif","font-size":str(size),
            "font-weight":"700" if bold else "400","text-anchor":anchor,**attrs}).text=str(value)

    def bar(self,key,x,y,value,scale,color,suffix=""):
        width = value*scale
        self.rect(x,y,f"{width:.6f}",24,color,id="bar-"+key)
        self.text(x+float(width)+11,y+20,f"{value:.2f}"+suffix,21,color,True,id="value-"+key)

    def export(self):
        ET.indent(self.root)
        return ET.tostring(self.root,encoding="utf-8",xml_declaration=True)+b"\n"


def comparison(rows):
    f = Figure("XLM-R uses fewer tokens for Hindi, Kannada and Tamil",
               "Mean input tokens per matched request. Each pair shares a zero baseline and a linear scale.",
               "GPT-2 uses fewer tokens for English. Relative changes compare XLM-R with GPT-2 within each locale.",925)
    for x,color,name,detail in [(52,BLUE,"GPT-2   /   byte-level BPE","tiktoken 0.14.0   •   50,257 vocabulary entries"),
                                (688,GREEN,"XLM-R   /   SentencePiece Unigram","tokenizers 0.23.3   •   250,002 entries   •   revision e73636d4")]:
        f.rect(x,191,26,18,color)
        f.text(x+40,209,name,23,color,True)
        f.text(x+40,241,detail,18,DIM)
    f.text(52,302,"Language",18,DIM,True)
    f.text(205,282,"Tokens per request",17,DIM,True)
    f.text(1305,281,"XLM-R vs GPT-2",19,NAVY,True,"end")
    f.text(1305,308,"Change and 95% CI",17,DIM,False,"end")
    for tick in range(0,121,20):
        f.text(205+tick*6.5,310,tick,16,DIM,False,"middle")
    for i,(code,g,x,r,(lo,hi)) in enumerate(rows):
        y=325+104*i
        f.rect(42,y,1276,98,LIGHT if i%2==0 else WHITE)
        f.text(53,y+46,LANG[code],23,NAVY,True)
        f.text(53,y+71,code,17,DIM)
        f.rect(204,y+7,1,84,DIM)
        for j,v in enumerate((g,x)):
            check(0<v<=120,code)
            f.bar(code+str(j),205,y+17+39*j,v,D("6.5"),(BLUE,GREEN)[j])
        f.text(1305,y+43,pct(r),27,NAVY,True,"end",id="delta-"+code)
        f.text(1305,y+73,f"[{pct(lo)}, {pct(hi)}]",18,DIM,False,"end",id="ci-"+code)
    f.text(52,776,"Both pipelines receive the same NFC text without added special tokens. Each retains its native preprocessing.",20,DIM)
    f.text(52,816,"XLM-R is an encoder. A generator needs a compatible tokenizer. Fewer tokens alone cannot establish cost savings.",20,NAVY,True)
    f.text(52,860,"Pointwise 95% percentile intervals use 10,000 paired ID resamples. Shared templates may narrow the intervals.",17,DIM)
    f.text(52,893,"Part A results   /   tokenizer_comparison.csv, language_summary.csv and paired_statistics.json",17,DIM)
    return f.export()


def sensitivity(ratios,ci,word_counts):
    f = Figure("The Tamil-to-English ratio depends on the denominator",
               "XLM-R input tokens per unit in Tamil divided by the same rate in English. A ratio of 1× means equal rates.",
               "Three pooled text rates describe segmentation. The ratio of mean tokens per matched request estimates relative input volume.",936)
    f.text(52,214,"Descriptive text measures",25,NAVY,True)
    f.text(52,249,"Total tokens divided by each language’s unit count",18,DIM)
    for i in range(5):
        f.text(590+155*i,248,["0","0.5×","1×","1.5×","2×"][i],18,DIM,True,"middle")
    f.rect(38,607,1284,154,MINT)
    f.text(52,642,"Primary workload metric",19,GREEN,True)
    for x in (590,900,1210):
        f.rect(x,263,2 if x==900 else 1,480,"#7893A1" if x==900 else "#CFDCE4")
    labels = [("Tokens per whitespace word","Counts nonempty fields separated by whitespace."),
              ("Tokens per Unicode code point","Counts individual code points, including spaces."),
              ("Tokens per extended grapheme cluster","Groups base characters with marks, including accents."),
              ("Mean tokens per matched request","Gives every paired request ID equal weight.")]
    for i,((name,detail),r,y) in enumerate(zip(labels,ratios,(302,410,518,687))):
        check(0<r<=2,name)
        f.text(52,y,name,23,NAVY,True)
        f.text(52,y+31,detail,18,DIM)
        f.bar(UNITS[i],590,y-8,r,310,BLUE if i<3 else GREEN,"×")
    f.text(52,747,f"Paired 95% CI   {ci[0]:.3f}× to {ci[1]:.3f}×",18,GREEN,True,id="request-ci")
    f.text(52,805,f"Tamil has {word_counts[0]:,} whitespace words versus {word_counts[1]:,} in English. The smaller divisor amplifies the per-word gap.",22,NAVY,True)
    f.text(52,844,"Use the request ratio to estimate input volume for this task mix. Localized wording can vary across languages.",20,DIM)
    f.text(52,883,"Only the request ratio has a paired interval here. Code points and grapheme clusters include spaces.",17,DIM)
    f.text(52,913,"Part A results   /   tokenizer_comparison.csv, language_summary.csv and paired_statistics.json",17,DIM)
    return f.export()


def validate(blob, index, rows, ratios, ci, word_counts):
    root = ET.fromstring(blob)
    ids = {e.get("id"):e for e in root.iter() if e.get("id")}
    words = " ".join(root.itertext())
    check(root.get("role") == "img" and {"title","desc"} <= ids.keys(), "Accessibility")
    def bar(key, v, suffix):
        b = ids["bar-"+key]
        check(int(b.get("x")) == (590 if index else 205), key)
        check(abs(D(b.get("width"))/(310 if index else D("6.5"))-v) < D("1e-7"),key)
        check(ids["value-"+key].text == f"{v:.2f}"+suffix,key)
    check(sum(k.startswith("bar-") for k in ids) == (4 if index else 8), "Bar count")
    if index == 0:
        for code,g,x,r,(lo,hi) in rows:
            check(LANG[code] in words and code in words,code)
            for j,value in enumerate([g,x]):
                bar(code+str(j),value,"")
            check(ids["delta-"+code].text == pct(r),code)
            check(ids["ci-"+code].text == f"[{pct(lo)}, {pct(hi)}]",code)
        required = ["GPT-2","XLM-R","byte-level BPE","SentencePiece Unigram","tiktoken 0.14.0",
                    "tokenizers 0.23.3","e73636d4","50,257","250,002","encoder","95%","10,000"]
    else:
        for unit, value in zip(UNITS, ratios, strict=True):
            bar(unit,value,"×")
        for count in word_counts:
            check(f"{count:,}" in words,"Word count")
        for v in ci:
            check(f"{v:.3f}×" in ids["request-ci"].text,"Request interval")
        required = ["whitespace word","Unicode code point","extended grapheme cluster",
                    "matched request","Primary workload metric","Descriptive","Tamil","English","XLM-R"]
    for term in required:
        check(term in words,term)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="Validate both existing SVGs without writing")
    args = parser.parse_args()
    integrity()
    data = evidence()
    outputs = (comparison(data[0]), sensitivity(*data[1:]))
    paths = [OUT/name for name in NAMES]
    for i,(path,blob) in enumerate(zip(paths,outputs)):
        check(not OUT.is_symlink() and not path.is_symlink(), "Refusing symlink")
        check(not path.exists() or path.stat().st_nlink == 1,"Refusing hard link")
        validate(blob,i,*data)
        if args.check:
            saved = path.read_bytes()
            validate(saved,i,*data)
            check(saved == blob, f"Rendering differs from {path}")
    for path,blob in zip(paths,outputs):
        if not args.check:
            path.write_bytes(blob)
        print(hashlib.sha256(blob).hexdigest(),path.name)
    integrity()
    print("Inventory OK. 2,974 IDs per language, 8 means, 4 changes, 4 ratios, 5 intervals and 2 SVGs OK.")


if __name__ == "__main__":
    main()
