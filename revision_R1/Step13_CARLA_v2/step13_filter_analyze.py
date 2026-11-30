#!/usr/bin/env python3
"""Step 13 addendum A13 analysis (pre-specified in carla_v2_design_addendum_A13.md). Stdlib only.
Run in Step13_CARLA_v2:  python step13_filter_analyze.py   -> step13_filter_results.md / .json"""
import csv, json, os
from math import factorial

INV = {4, 7, 15, 20, 24, 32, 34, 40, 45, 46, 47}
SCEN = [("lead_brake", "lead"), ("cut_in", "cut"), ("crossing", "cross")]
SCORES = [("full", ""), ("exo", "_exo")]
VARIANTS = [("unfiltered", "full"), ("min-on 0.5 s", "fmin"), ("moving avg 0.55 s", "fma")]

def comb(n, k): return factorial(n) // (factorial(k) * factorial(n - k))
def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2.0 ** n)
def fnum(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def med(v):
    v = sorted(x for x in v if x is not None)
    if not v: return None
    n = len(v); return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])
def coll(r): return int(r["collision"] or 0) if r else 0
def reached(r): return 1 if r and r.get("onset_t") not in ("", None) else 0
def load(p): return {(r["arm"], int(r["seed"])): r for r in csv.DictReader(open(p))}

def brake_onsets(ticks, arm):
    """per seed: number of brake applications (fire or hold switching on) from supervisor start (t >= -2 s)"""
    out = {}; prev = {}
    for r in csv.DictReader(open(ticks)):
        if r["arm"] != arm or float(r["t"]) < -2.0: continue
        s = int(r["seed"]); b = int(r["fire"]) or int(r["hold"])
        if b and not prev.get(s, 0): out[s] = out.get(s, 0) + 1
        out.setdefault(s, 0); prev[s] = b
    return out

res = {}; md = ["# Step 13 addendum A13: actuation filters in closed loop (R3-6)", ""]
for scen, short in SCEN:
    for score, suf in SCORES:
        key = "%s_%s" % (scen, score); D = {}; ok = True
        for vn, pre in VARIANTS:
            base = "%s_%s_A%s" % (pre, short, suf)
            if not os.path.exists(base + "_summary.csv"): ok = False; md.append("## %s: %s missing" % (key, base)); break
            D[vn] = (load(base + "_summary.csv"), base)
        if not ok: continue
        b0 = {vn: json.load(open(D[vn][1] + "_calib.json"))["B0"] for vn in D}
        seeds = sorted({s for (_, s) in D["min-on 0.5 s"][0]})
        sets = {"all": seeds}
        if scen == "crossing": sets["valid"] = [s for s in seeds if s not in INV]
        md += ["## %s (B0: %s)" % (key, ", ".join("%s %.6f" % (k, v) for k, v in b0.items())), ""]
        R = {"B0": b0}
        for nm, Sd in sets.items():
            md += ["Seeds: %s (%d)" % (nm, len(Sd)), "",
                   "| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |",
                   "|---|---|---|---|---|---|---|---|"]
            rr = {}
            for arm in ("online", "clamp"):
                for vn, (Dd, base) in D.items():
                    rows = [Dd.get((arm, s)) for s in Sd]
                    bo = brake_onsets(base + "_ticks.csv", arm)
                    x = dict(coll=sum(coll(r) for r in rows), reached=sum(reached(r) for r in rows),
                             imp=med([fnum(r.get("v_ego_contact")) for r in rows if r and coll(r)]),
                             ttc1=med([fnum(r.get("brake_onset_ttc")) for r in rows if r]),
                             pre=med([fnum(r.get("pre_event_rate")) for r in rows if r]),
                             brakes=med([bo.get(s) for s in Sd]))
                    rr["%s|%s" % (arm, vn)] = x
                    f = lambda v, p: "-" if v is None else p % v
                    md.append("| %s | %s | %d/%d | %d | %s | %s | %s | %s |" % (arm, vn, x["coll"], len(Sd), x["reached"],
                              f(x["imp"], "%.2f"), f(x["ttc1"], "%.2f"), f(x["pre"], "%.3f"), f(x["brakes"], "%.0f")))
            tests = {}
            for arm in ("online", "clamp"):
                for vn in ("min-on 0.5 s", "moving avg 0.55 s"):
                    d1 = D[vn][0]; d0 = D["unfiltered"][0]
                    b = sum(1 for s in Sd if coll(d1.get((arm, s))) and not coll(d0.get((arm, s))))
                    c = sum(1 for s in Sd if coll(d0.get((arm, s))) and not coll(d1.get((arm, s))))
                    tests["%s %s vs unfiltered" % (arm, vn)] = dict(first_only=b, second_only=c, p=mcnemar(b, c))
            for vn in ("min-on 0.5 s", "moving avg 0.55 s"):
                d = D[vn][0]
                b = sum(1 for s in Sd if coll(d.get(("clamp", s))) and not coll(d.get(("online", s))))
                c = sum(1 for s in Sd if coll(d.get(("online", s))) and not coll(d.get(("clamp", s))))
                tests["clamp vs online, both %s" % vn] = dict(first_only=b, second_only=c, p=mcnemar(b, c))
            md += ["", "Exact McNemar (collisions, same seeds): " + "; ".join(
                "%s: %d vs %d, p = %.3g" % (k, v["first_only"], v["second_only"], v["p"]) for k, v in tests.items()), ""]
            R[nm] = dict(arms=rr, tests=tests)
        res[key] = R
json.dump(res, open("step13_filter_results.json", "w"), indent=1)
open("step13_filter_results.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
