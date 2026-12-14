"""Supplementary Part C decision map. From the repository root, Python 3.10+:

python3 -B docs/presentation/conversational_strategy.py
python3 -B docs/presentation/conversational_strategy.py --check
python3 -B docs/presentation/conversational_strategy.py --check --assignment ../AI_Intern_Assignment_2026.pdf

The first command writes only the SVG. The optional PDF digest identifies the
assignment whose page 3 was reviewed directly. The PDF is outside the project.
"""
import argparse
import hashlib
from math import comb, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET

from verify_integrity import integrity

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/visuals/conversational-strategy.svg"
PDF_SHA = "4fe106a7e90432fd2b70c10a9ab1cb92ed037277d1234ce91497de427f08c43f"
NAVY, BLUE, GREEN, DIM = "#102941", "#436794", "#007564", "#42586B"
MINT, PALE, WHITE, STOP = "#DEF5ED", "#EEF3F7", "#FFFFFF", "#A73726"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()



def check_plan():
    memo = (ROOT/"partC/memo.md").read_text(encoding="utf-8")
    held, pilot = 4*30, 2*10
    replies = 2*(6*held + pilot)
    week1, week2 = pilot + 100, 140
    require(week1+week2 == pilot+2*held and max(week1,week2)*4 <= 600, "Review budget")

    # Hypothetical Bernoulli wins, independent both within and across languages.
    wins = 72
    p = wins / held
    pass_one = sum(comb(10, k) * p**k * (1-p)**(10-k) for k in range(6, 11))
    pass_both = pass_one**2
    z = 1.96
    center = p + z*z/(2*held)
    width = z * sqrt(p*(1-p)/held + z*z/(4*held**2))
    lo, hi = [(center + sign*width)/(1+z*z/held) for sign in (-1,1)]
    print(f"Pilot illustration P(>=6 wins): {pass_one:.4%} one, {pass_both:.4%} both")
    print(f"Wilson interval for {wins}/{held}: {lo:.1%} to {hi:.1%}")
    print(f"{replies} replies, {8*3600/replies:.2f} s/reply, up to {week1*4}/{week2*4} review minutes")

    def hours(minutes):
        h, m = divmod(minutes, 60)
        return f"{h} h" + (f" {m} min" if m else "")

    for phrase in (
        "Choose prompt engineering", "≤1B rewriter adds a generation pass",
        "One A100 80GB for two weeks", "one Hindi/Kannada reviewer for 10 h/week",
        "Day 21 launch review and no external API budget", "30 requests each",
        "one request per conversation", "blinded reply order", "intact meaning",
        "Ties and losses earn zero", "Keep Tamil, Telugu, Bengali and Marathi unchanged",
        "Blind-score 10 separate pairs", "Stop on any critical regression or infeasible timing",
        f"pass only {pass_both:.1%}", "Exclude pilot pairs from scoring",
        f"6 languages × {held} held-out requests + {pilot} pilot requests",
        f"{replies:,} local replies", f"8 of {14*24} GPU-hours",
        f"{8*3600/replies:.2f} seconds per reply", f"{pilot*3}–{pilot*4} minutes",
        "20 pilot + 100 held-out pairs in 6–8 h",
        f"{week2} held-out pairs in {hours(week2*3)}–{hours(week2*4)}",
        f"Total review takes {hours((week1+week2)*3)}–{hours((week1+week2)*4)}",
        f"≥{wins} wins among all {held} pairs ({p:.0%})", f"{lo:.1%}–{hi:.1%}",
        "Stop immediately for a critical factual or safety regression",
        "By Day 14, abandon this prompt if either language misses 72 wins or review is incomplete",
        "p95 latency against the existing target at matched load", "per-language rollback",
    ):
        require(phrase in memo, phrase)
    return replies, held


def figure(replies, held):
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1360", height="1570",
                      viewBox="0 0 1360 1570", role="img", **{"aria-labelledby":"title desc"})
    ET.SubElement(root,"title",id="title").text = "Part C: A prompt-only trial for more conversational replies"
    ET.SubElement(root,"desc",id="desc").text = (
        "Proposed plan. One reviewer scores Hindi and Kannada separately. Pilot on Day 1, "
        "stop or proceed on Day 14 and review launch on Day 21. Four other languages stay unchanged.")
    root.append(ET.Comment(" Rebuild with python3 -B docs/presentation/conversational_strategy.py "))
    def box(x,y,w,h,fill):
        ET.SubElement(root,"rect",x=str(x),y=str(y),width=str(w),height=str(h),fill=fill)

    def text(x,y,s,size=21,color=NAVY,bold=False):
        ET.SubElement(root,"text",x=str(x),y=str(y),fill=color,**{
            "font-family":"Arial, Helvetica, sans-serif","font-size":str(size),
            "font-weight":"700" if bold else "400"}).text=s

    def heading(y,number,title):
        text(52,y,number,24,GREEN,True)
        text(112,y,title,29,NAVY,True)

    box(0,0,1360,1570,WHITE)
    box(0,0,1360,157,NAVY)
    text(52,40,"FLAM   /   PART C     •     CONVERSATIONAL AI     /     PROPOSED EVALUATION",17,"#89E4CA",True)
    text(50,96,"Test a conversational prompt on the existing model",44,WHITE,True)
    text(52,133,"Six languages are in scope. One reviewer can judge tone in two. No quality or latency results are available.",22,WHITE)

    heading(209,"01","Constraints for the three-week launch review")
    text(52,254,"One NVIDIA A100 80 GB",23,NAVY,True)
    text(52,287,"Two weeks, no external API budget",19,DIM)
    text(484,254,"One native reviewer",23,NAVY,True)
    text(484,287,"Hindi and Kannada only, up to 10 h/week",19,DIM)
    text(934,254,"Day 21 launch review",23,NAVY,True)
    text(934,287,"Finish human scoring by Day 14",19,DIM)

    heading(351,"02","Which intervention fits the review window?")
    for i,(name,action,reason) in enumerate([
        ("Prompt-only adaptation","Test first","No training pairs needed. Each language can revert independently."),
        ("Synthetic-data SFT","Defer","Four languages lack native reviewers to check training pairs."),
        ("Rewriter (≤1B parameters)","Defer","A second pass adds generation work. Facts may drift."),
    ]):
        y=374+60*i
        box(42,y,1276,56,MINT if i==0 else PALE)
        text(57,y+36,name,21,NAVY,True)
        text(400,y+36,action,20,GREEN if i==0 else DIM,True)
        text(550,y+36,reason,20)
    text(52,585,"First step",20,GREEN,True)
    text(180,585,"Keep the model fixed. Compare the current prompt with one asking for everyday, respectful phrasing.",21)
    text(180,617,"Preserve names, facts and refusals. Match the user’s register without forcing slang.",20,DIM)

    heading(680,"03","Proposed evaluation and stop rules")
    box(77,723,3,402,"#B8D5D0")
    def stage(y,key,label):
        box(65,y-19,27,27,GREEN)
        text(112,y,key,22,GREEN,True)
        text(370,y,label,22,NAVY,True)

    stage(737,"Day 1 pilot","Blind-score 10 separate pairs each in Hindi and Kannada.")
    text(370,770,"Check timing and calibrate scoring. Stop for critical regressions or infeasible timing.",20)
    text(370,800,"Exclude pilot requests from the decision. Judge tone on the larger held-out sample.",20,STOP)
    stage(858,"Held-out review",f"Score {held} held-out requests per reviewed language in blinded order.")
    text(370,891,"A win needs more natural phrasing, suitable politeness and intact meaning. Ties count as zero.",20)
    text(370,921,"Screen all six languages for changes to numbers, URLs and language choice.",20)
    stage(979,"End of Day 14",f"Require at least 72/{held} wins ({72/held:.0%}) in each reviewed language.")
    text(370,1012,"Require zero critical factual or safety regressions in each. Count all 120 pairs per language.",20)
    text(370,1042,"Abandon the prompt if either language fails or human review is incomplete.",20,STOP,True)
    stage(1100,"Day 21 review","Consider Hindi and Kannada only if both pass.")
    text(370,1133,"Check p95 latency against the existing target at matched load. Keep rollback available.",20)
    text(52,1184,"Keep Tamil, Telugu, Bengali and Marathi unchanged until qualified native review. Automated checks cannot judge tone.",21,NAVY,True)

    box(42,1210,1276,175,PALE)
    text(58,1247,"Calculated resource estimates",24,NAVY,True)
    text(58,1283,"At 3–4 min/pair, week 1 needs 6–8 h for 20 pilot + 100 held-out pairs. Week 2 needs 7 h–9 h 20 min for 140 pairs.",20)
    text(58,1317,"Total human review takes 13 h–17 h 20 min for 260 pairs, including the pilot. One reviewer limits generalization.",20)
    text(58,1351,f"Reserve 8 of 336 GPU-hours for {replies:,} local replies. The {28800/replies:.2f} s/reply budget includes overhead. Actual latency is unknown.",20)

    heading(1436,"04","When to revisit deferred options")
    text(646,1436,"Suggested future conditions",19,DIM,True)
    text(52,1475,"SFT",20,BLUE,True)
    text(182,1475,"Revisit if prompt trials leave recurring tone errors and native reviewers can validate synthetic training pairs.",20)
    text(52,1509,"Rewriter",20,BLUE,True)
    text(182,1509,"Revisit if blind tests show better tone with intact meaning and a matched-load trial meets the p95 target.",20)
    text(52,1550,"Sources: FLAM AI Intern Assignment, page 3, and partC/memo.md. SFT means supervised fine-tuning.",17,DIM)
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8",xml_declaration=True)+b"\n"


def validate(blob):
    svg = ET.fromstring(blob)
    require(svg.get("role")=="img" and svg.get("aria-labelledby")=="title desc","Accessibility")
    lines = [e.text for e in svg.findall("{*}text")]
    words = " ".join(lines)
    for term in ("One NVIDIA A100 80 GB", "no external API budget", "Hindi and Kannada only",
                 "10 h/week", "No training pairs", "Four languages lack native reviewers",
                 "≤1B parameters", "generation work", "Facts may drift",
                 "10 separate pairs each","calibrate scoring","infeasible timing",
                 "120 held-out requests per reviewed language","Ties count as zero","End of Day 14",
                 "72/120 wins (60%)","zero critical factual or safety regressions in each",
                 "either language fails or human review is incomplete","Day 21 review",
                 "Tamil, Telugu, Bengali and Marathi unchanged until qualified native review",
                 "20 pilot + 100 held-out", "7 h–9 h 20 min", "13 h–17 h 20 min",
                 "8 of 336 GPU-hours", "1,480 local replies", "19.46 s/reply budget",
                 "No quality or latency results", "Suggested future conditions"):
        require(term in words,term)
    require("L4" not in words and "24 GB" not in words,"Hardware mismatch")
    for e in svg.findall("{*}text"):
        require(0<int(e.get("x"))<1360 and 0<int(e.get("y"))<1570,"Text anchor")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",help="Check saved SVG without writing")
    parser.add_argument("--assignment",type=Path,help="Verify local assignment PDF against reviewed copy")
    args = parser.parse_args()
    integrity()
    if args.assignment:
        require(sha(args.assignment)==PDF_SHA,"Assignment PDF differs from reviewed copy")
        print("Assignment PDF digest matched")
    blob = figure(*check_plan())
    validate(blob)
    if args.check:
        saved = OUT.read_bytes()
        validate(saved)
        require(saved==blob,"SVG differs from deterministic rebuild")
    else:
        require(not OUT.is_symlink() and not OUT.parent.is_symlink(),"Symlink output")
        require(not OUT.exists() or OUT.stat().st_nlink==1,"Linked file")
        OUT.write_bytes(blob)
    integrity()
    print("Inventory OK. Memo anchors, resource arithmetic, gates and XML OK.")
    print(sha(OUT),OUT.name)


if __name__=="__main__":
    main()
