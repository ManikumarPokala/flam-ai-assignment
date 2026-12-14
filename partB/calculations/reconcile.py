"""Reconcile the supplied L4 runs. No model or GPU required."""
import csv
import json
import re
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "partB/results"


def capacity():
    spec = (ROOT/"bench/model_spec.md").read_text()
    fields = {p[1].strip(" `"): p[2].strip() for line in spec.splitlines()
              if line.startswith("|") and len(p := line.split("|")) == 4}
    if fields["weights precision"] != "fp16" or fields["KV cache precision"] != "fp16":
        raise ValueError("Revisit bytes per scalar")
    token = 2 * int(fields["layers"]) * int(fields["KV heads (GQA)"]) * int(fields["head_dim"]) * 2
    sequence = token * int(fields["max_model_len"])
    gpu = D(re.search(r"([0-9.]+) GB", fields["GPU"])[1])
    overhead = D(re.search(r"([0-9.]+) GB", fields["non-KV runtime overhead (activations, CUDA graphs, etc.)"])[1])
    weights = int(D(fields["parameters"].split()[0]) * 10**9 * 2)
    budget = int((gpu * D(fields["gpu_memory_utilization"]) - overhead) * 10**9) - weights
    return dict(bytes_per_token=token, bytes_per_sequence=sequence, weights_bytes=weights,
                kv_budget_bytes=budget, full_sequences=budget//sequence,
                fractional_sequences=budget/sequence, token_slots=budget//token)


def run():
    cap = capacity()
    with (ROOT/"bench/bench_log.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        n, p, g = (int(r[k]) for k in ("num_requests", "prompt_len", "gen_len"))
        wall, rate = D(r["wall_clock_s"]), D(r["reported_tok_s"])
        total = n*(p+g)/wall
        demand = n*(p+g)*cap["bytes_per_token"]
        r.update(demand_bytes=demand, demand_fraction=demand/cap["kv_budget_bytes"],
                 total_per_s=float(total), reported_minus_total=float(rate-total),
                 generated_per_s=float(n*g/wall), from_share_per_s=float(rate*g/(p+g)),
                 p95_above_wall=D(r["e2e_ms_p95"]) > wall*1000)
    sweep = {int(r["batch_size"]): r for r in rows if r["prompt_len"] == "3584"}
    a, b = sweep[24], sweep[48]
    waves = 2 * D(a["wall_clock_s"])
    projection = dict(predicted_seconds=float(waves),
                      seconds_saved=float(D(b["wall_clock_s"])-waves),
                      generated_per_s=float(48*int(a["gen_len"])/waves),
                      gain_pct=float(100*(D(b["wall_clock_s"])/waves-1)))
    report = dict(capacity=cap, two_serial_waves_of_24=projection,
                  max_abs_rate_error=max(abs(r["reported_minus_total"]) for r in rows),
                  p95_above_wall_count=sum(r["p95_above_wall"] for r in rows))
    with (OUT/"runs.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"capacity.json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
