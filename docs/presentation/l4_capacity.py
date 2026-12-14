"""Phase 2D supplement. Run from the repository root with Python 3.10+.

python3 -B docs/presentation/l4_capacity.py
python3 -B docs/presentation/l4_capacity.py --check

Only the first command writes docs/visuals/kv-cache-capacity.svg.
All inputs are local. No benchmark scripts or third-party imports.
"""
import argparse
import csv
import hashlib
import json
import re
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

from verify_integrity import integrity

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/visuals/kv-cache-capacity.svg"
GB, MIB = 10**9, 2**20
NAVY, BLUE, GREEN = "#102941", "#436794", "#007564"
DIM, AMBER, WHITE = "#42586B", "#945009", "#FFFFFF"


def require(ok, message):
    if not ok:
        raise ValueError(message)



def sweep(path):
    with (ROOT/path).open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["prompt_len"] == "3584"]
    require(sorted(int(r["batch_size"]) for r in rows) == [4,8,16,24,32,48], path)
    return {int(r["batch_size"]): r for r in rows}


def evidence():
    spec = (ROOT/"bench/model_spec.md").read_text(encoding="utf-8")
    s = {parts[1].strip(" `"): parts[2].strip()
         for line in spec.splitlines() if line.startswith("|") and len(parts := line.split("|")) == 4}
    require(s["GPU"] == "1× NVIDIA L4 (24 GB)" and "FLM-4B-Instruct" in spec, "Hardware/model")
    require(s["weights precision"] == s["KV cache precision"] == "fp16", "Precision")
    layers, heads, width, length = (int(s[k]) for k in ("layers","KV heads (GQA)","head_dim","max_model_len"))
    require((layers,heads,width,length) == (28,8,128,4096), "Model dimensions")
    token = 2*layers*heads*width*2
    seq = token*length
    total = int(re.search(r"(\d+) GB", s["GPU"])[1])*GB
    limit = int(total*D(s["gpu_memory_utilization"]))
    weights = int(D(s["parameters"].split()[0])*GB*2)
    overhead = int(D(next(v for k,v in s.items() if k.startswith("non-KV")).split("~")[1].split()[0])*GB)
    kv = limit-weights-overhead
    parts = (weights, overhead, kv, total-limit)
    cap = json.loads((ROOT/"partB/results/capacity.json").read_bytes(), parse_float=D)["capacity"]
    for key, v in dict(bytes_per_token=token, bytes_per_sequence=seq, weights_bytes=weights,
                       kv_budget_bytes=kv, full_sequences=kv//seq, token_slots=kv//token).items():
        require(v == cap[key], key)
    require(abs(D(kv)/seq-cap["fractional_sequences"]) < D("1e-10"), "Capacity")
    require(sum(parts)==total and parts==(8400000000,1600000000,12080000000,1920000000), "Budget")
    require(token==114688 and seq==448*MIB and 25*seq <= kv < 26*seq, "Full sequence fit")
    raw, calculated = sweep("bench/bench_log.csv"), sweep("partB/results/runs.csv")
    rows = []
    for b in sorted(raw):
        r, c = raw[b], calculated[b]
        require(all(c[k]==v for k,v in r.items()), f"Log mismatch at batch {b}")
        require(int(r["num_requests"])==b and int(r["gen_len"])+3584==length, "Lengths")
        demand = D(b*seq)/kv
        require(b*seq==int(c["demand_bytes"]) and abs(demand-D(c["demand_fraction"]))<D("1e-10"), "Demand")
        rows.append((b, demand, D(r["kv_cache_util"]), int(r["preempted_seqs"])))
    require(max(b for b,_,_,n in rows if n==0)==24, "Preemption boundary")
    require([(b,f"{d:.2%}",f"{u:.0%}",n) for b,d,u,n in rows[2:]] ==
            [(16,"62.22%","62%",0),(24,"93.33%","93%",0),
             (32,"124.44%","97%",7),(48,"186.66%","97%",23)], "Review approved values")
    return parts, token, seq, rows[2:]


def figure(parts, token, seq, rows):
    total, kv = sum(parts), parts[2]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1360", height="1280",
                      viewBox="0 0 1360 1280", role="img", **{"aria-labelledby":"title desc"})
    ET.SubElement(root,"title",id="title").text = "NVIDIA L4 memory budget and long-context preemptions"
    ET.SubElement(root,"desc",id="desc").text = (
        "Of 24 GB, an estimated 12.08 GB holds about 25 full sequences. In the long sweep, "
        "batch 24 had zero preempted sequences. Batches 32 and 48 had seven and 23.")
    root.append(ET.Comment(" Supplementary figure. Run python3 -B docs/presentation/l4_capacity.py "))
    def rect(x,y,w,h,c,**attrs):
        ET.SubElement(root,"rect",x=str(x),y=str(y),width=str(w),height=str(h),fill=c,**attrs)

    def text(x,y,s,size=20,c=NAVY,bold=False,anchor="start",**attrs):
        ET.SubElement(root,"text",x=str(x),y=str(y),fill=c,**{
            "font-family":"Arial, Helvetica, sans-serif","font-size":str(size),
            "font-weight":"700" if bold else "400","text-anchor":anchor,**attrs}).text=str(s)

    rect(0,0,1360,1280,WHITE)
    rect(0,0,1360,151,NAVY)
    text(52,39,"FLAM   /   PART B     •     FLM-4B-Instruct   /   NVIDIA L4   /   24 GB",17,"#89E4CA",True)
    text(50,94,"How many full sequences fit on one NVIDIA L4?",44,WHITE,True)
    text(52,131,"The memory budget suggests about 25. In the long-context sweep, preemptions first appear at batch 32.",21,WHITE)
    text(52,207,"01    Estimated memory allocation",29,NAVY,True)
    text(1308,206,f"{D(total)/GB:.2f} GB total",23,DIM,True,"end")
    # The full bar is 1,248 px for 24 decimal GB. The last segment is outside the engine limit.
    colors = (BLUE,"#566779",GREEN,"#DCE4EB")
    labels = ("Model weights","Runtime overhead","KV cache","Outside limit (1.92 GB)")
    x = D(56)
    for i,amount in enumerate(parts):
        w = D(amount)*1248/total
        rect(x,260,w,56,colors[i],id=f"part{i}")
        text(x+w/2,295,f"{D(amount)/GB:.2f}",20,NAVY if i==3 else WHITE,True,"middle",id=f"gb{i}")
        x += w
    edge = D(56)+D(1248)*(total-parts[3])/total
    text(edge-9,246,"Configured limit   92%  /  22.08 GB",18,NAVY,True,"end")
    rect(edge-1,229,2,94,NAVY,id="limit")
    for i,(label,x) in enumerate(zip(labels,(56,348,695,999))):
        rect(x,343,17,17,colors[i])
        text(x+27,358,label,19,DIM,True)
    text(54,410,"KV budget = 22.08 GB within the limit − 8.40 GB of weights − 1.60 GB of runtime overhead = 12.08 GB",22,NAVY,True)
    rect(52,443,1256,2,"#DCE4EB")
    text(52,495,"02    Theoretical KV-cache capacity",29,NAVY,True)
    for x,heading,detail in [
        (54,f"{token:,} bytes/token","2 × 28 × 8 × 128 × 2 bytes"),
        (510,f"{seq//MIB} MiB/sequence",f"4,096 tokens × {token:,} bytes"),
        (956,f"{kv//seq} full sequences",f"12.08 GB ÷ 448 MiB ≈ {D(kv)/seq:.2f}")]:
        text(x,562,heading,31,GREEN,True)
        text(x,600,detail,20,NAVY)
    text(54,646,"Each token stores keys and values across 28 layers and 8 KV heads. Each head has 128 FP16 elements at 2 bytes each.",20,DIM)
    text(54,680,f"One sequence uses {seq:,} bytes. Decimal GB = 1,000,000,000 bytes. Binary MiB = 1,048,576 bytes.",20,DIM)
    rect(52,713,1256,2,"#DCE4EB")
    text(52,764,"03    Long-context benchmark",29,NAVY,True)
    text(1308,763,"3,584 prompt tokens + 512 generated tokens per request",19,DIM,False,"end")
    text(54,806,"Batch",18,DIM,True)
    rect(204,792,19,14,BLUE)
    rect(510,792,19,14,GREEN)
    text(231,806,"Estimated demand",18,BLUE,True)
    text(537,806,"Observed peak KV use",18,GREEN,True)
    text(1304,806,"Preempted sequences",18,NAVY,True,"end")
    # Paired bars use one zero-based scale. Size both by the KV budget, never total GPU memory.
    rect(42,902,1276,65,"#DEF5ED")
    for tick in range(0,201,50):
        x=204+tick*4
        rect(x,843,2 if tick==100 else 1,265,"#8196A6" if tick==100 else "#DBE4EA")
        text(x,835,f"{tick}%",16,DIM,tick==100,"middle")
    for i,(b,demand,peak,n) in enumerate(rows):
        y=853+i*66
        text(54,y+28,b,23,NAVY,True)
        for j,(rate,color) in enumerate(((demand,BLUE),(peak,GREEN))):
            w=rate*400
            key=f"{b}-{j}"
            rect(204,y+j*24,f"{w:.6f}",17,color,id="bar-"+key)
            rect(210+float(w),y+j*24-1,79,20,"#DEF5ED" if b==24 else WHITE)
            text(214+float(w),y+15+j*24,f"{rate:.2%}" if j==0 else f"{rate:.0%}",17,color,True,id="rate-"+key)
        text(1302,y+29,n,26,AMBER if n else NAVY,True,"end",id=f"count-{b}")
    text(54,1142,"Batch 24 was the largest tested long batch with no preemptions. Production concurrency still needs testing.",21,NAVY,True)
    text(54,1177,"Demand assumes all sequences reach full length together. The 97% plateau suggests KV pressure. The cause remains unverified.",19,DIM)
    text(54,1208,"Both bars use the KV budget as 100%. Counts track distinct preempted sequences and cannot establish simultaneous residency.",19,DIM)
    text(54,1252,"Sources: bench/model_spec.md, bench/bench_log.csv, partB/results/capacity.json and partB/results/runs.csv",17,DIM)
    ET.indent(root)
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)+b"\n"


def validate(blob, parts, token, seq, rows):
    root = ET.fromstring(blob)
    ids = {node.get("id"):node for node in root.iter() if node.get("id")}
    words = " ".join(root.itertext())
    for term in ("NVIDIA L4", "24.00 GB", "92%", "22.08 GB", "12.08 GB", "8.40 GB",
                 "1.60 GB", "Outside limit", "114,688 bytes/token", "448 MiB/sequence",
                 "469,762,048 bytes", "25 full sequences", "25.72", "FP16",
                 "1,000,000,000 bytes", "1,048,576 bytes", "Estimated demand",
                 "Observed peak KV use", "Preempted sequences", "cause remains unverified"):
        require(term in words, term)
    require("A100" not in words and root.get("role")=="img", "Hardware or accessibility")
    require(token==2*28*(3072//3)*2 and seq==token*4096, "Independent GQA width")
    x=D(56)
    for i,amount in enumerate(parts):
        segment=ids[f"part{i}"]
        require(D(segment.get("x"))==x and D(segment.get("width"))==D(amount)*52/GB,"Allocation")
        require(D(ids[f"gb{i}"].text)*GB==amount,"GB label")
        x += D(segment.get("width"))
    require(x==1304 and D(ids["limit"].get("x"))+1==56+1248*D(".92"),"Utilization limit")
    for b,demand,peak,n in rows:
        require(ids[f"count-{b}"].text==str(n), "Sequence count")
        for j,rate in enumerate((demand,peak)):
            key=f"{b}-{j}"
            bar=ids["bar-"+key]
            require(bar.get("x")=="204" and abs(D(bar.get("width"))/400-rate)<D("2e-9"), key)
            require(ids["rate-"+key].text==format(rate,".0%" if j else ".2%"),key)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="Compare saved SVG to an in-memory rebuild")
    args=parser.parse_args()
    integrity()
    data=evidence()
    blob=figure(*data)
    validate(blob,*data)
    if args.check:
        saved=OUT.read_bytes()
        validate(saved,*data)
        require(saved==blob,"Saved SVG differs from deterministic generation")
    else:
        require(not OUT.is_symlink() and not OUT.parent.is_symlink(),"Refusing symlink")
        require(not OUT.exists() or OUT.stat().st_nlink==1,"Refusing hard link")
        OUT.write_bytes(blob)
    integrity()
    print("Inventory OK. L4 budget, units, capacity, 6 long runs, 4 displayed rows and XML OK.")
    print(hashlib.sha256(blob).hexdigest(), OUT.name)


if __name__=="__main__":
    main()
