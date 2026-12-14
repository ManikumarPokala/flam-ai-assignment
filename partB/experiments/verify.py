"""Independent checks against the original log and the fixed FLM-4B spec."""
import csv
import json
from fractions import Fraction as F
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"partB/results"


def verify():
    report = json.loads((OUT/"capacity.json").read_text())
    cap = report["capacity"]
    # Query width divided by three queries sharing each KV head.
    token = (3072 // (24//8)) * 28 * 4
    budget = 24_000_000_000 - 1_920_000_000 - 8_400_000_000 - 1_600_000_000
    assert cap["bytes_per_token"] == token and cap["kv_budget_bytes"] == budget
    assert cap["bytes_per_sequence"] == 448 * 2**20 == token*4096
    assert cap["token_slots"] == budget//token
    assert cap["full_sequences"] == (budget//token)//4096 == 25
    assert isclose(cap["fractional_sequences"], budget/token/4096)
    with (ROOT/"bench/bench_log.csv").open() as src, (OUT/"runs.csv").open() as out:
        raw, computed = list(csv.DictReader(src)), list(csv.DictReader(out))
    assert len(raw) == 13
    errors = []
    for r, c in zip(raw, computed, strict=True):
        assert all(c[k] == v for k, v in r.items())
        n, p, g, wall, rate = map(F, (r[k] for k in
            ("num_requests", "prompt_len", "gen_len", "wall_clock_s", "reported_tok_s")))
        assert n == int(r["batch_size"])
        gen = g/(wall/n)
        total = gen + p*n/wall
        assert isclose(float(c["generated_per_s"]), gen)
        assert isclose(float(c["total_per_s"]), total)
        assert isclose(float(c["from_share_per_s"]), rate/(1+p/g))
        assert int(c["demand_bytes"]) == token*n*(p+g)
        assert isclose(float(c["demand_fraction"]), token*n*(p+g)/budget)
        errors.append(abs(rate-total))
        # Intersect the rounding intervals for the two displayed quantities.
        assert (wall-F(".005"))*(rate-F(".05")) <= n*(p+g) <= (wall+F(".005"))*(rate+F(".05"))
        if not int(r["preempted_seqs"]):
            assert abs(token*n*(p+g)/budget-F(r["kv_cache_util"])) < F(".005")
        else:
            assert n-int(r["preempted_seqs"]) == 25
    assert isclose(max(errors), report["max_abs_rate_error"])
    assert sum(F(r["e2e_ms_p95"])/1000 > F(r["wall_clock_s"]) for r in raw) == report["p95_above_wall_count"] == 12
    long = {int(r["batch_size"]): r for r in raw if r["prompt_len"] == "3584"}
    good = {b: F(r["num_requests"])*512/F(r["wall_clock_s"]) for b,r in long.items()}
    pred = report["two_serial_waves_of_24"]
    duration = 48*512/good[24]
    assert isclose(pred["generated_per_s"], good[24])
    assert isclose(pred["predicted_seconds"], duration)
    assert isclose(pred["seconds_saved"], F(long[48]["wall_clock_s"])-duration)
    assert isclose(pred["gain_pct"], 100*(good[24]-good[48])/good[48])
    print("13 rows checked. Long 24 to 48 goodput change (%)", float(100*(good[48]/good[24]-1)))
    print("Long 24 direct and share", float(good[24]), float(F(long[24]["reported_tok_s"])/8))
    print("Batch 16 short to long change (%)", float(100*(good[16]*F("13.91")/(16*256)-1)))
    print("KV capacity inferred from batch 24", 24/0.93)
    slots = budget // token
    prompt = int(long[24]["prompt_len"])
    print(f"{slots:,} KV slots, enough for {slots // prompt} complete prompts before decoding")
    for batch in (24, 26, 30, 32, 48):
        print(f"Batch {batch}: {batch * prompt * token:,} B prompt KV, "
              f"{slots // batch - prompt:+} token slots/request after prefill (before model length cap)")
    print("Extra time available before two waves tie batch 48 (s)", float(F(long[48]["wall_clock_s"]) - duration))


if __name__ == "__main__":
    verify()
