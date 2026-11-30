#!/usr/bin/env python3
"""Step 13 addendum A14 analysis (pre-specified in carla_v2_design_addendum_A14.md). Stdlib only.
Run in Step13_CARLA_v2:  python step13_graded_analyze.py   -> step13_graded_results.md / .json"""
import csv, json, os
from math import factorial

INV = {4, 7, 15, 20, 24, 32, 34, 40, 45, 46, 47}
SCEN = [("lead_brake", "lead"), ("cut_in", "cut"), ("crossing", "cross")]
SCORES = [("full", ""), ("exo", "_exo")]
VARIANTS = [("binary", "full"), ("graded", "grad"), ("graded + release limit", "gradrl")]
ARMS = ("fixed", "online", "clamp")
LIGHT = 0.1          # a brake command above this counts as a brake application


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
def coll(r): return int(float(r["collision"] or 0)) if r else 0
def reached(r): return 1 if r and r.get("onset_t") not in ("", None) else 0
def load(p): return {(r["arm"], int(r["seed"])): r for r in csv.DictReader(open(p))}


def tick_measures(ticks, summ, arm):
    """Per seed, from supervisor start (t >= -2 s):
       pre-event (t < onset; whole episode if the conflict was not reached): mean brake command,
       share of ticks with brake > LIGHT, brake applications (rising edges above LIGHT), standstill share;
       after onset: minimum in-path TTC."""
    acc = {}
    for r in csv.DictReader(open(ticks)):
        if r["arm"] != arm: continue
        t = float(r["t"])
        if t < -2.0: continue
        s = int(r["seed"]); a = acc.setdefault(s, dict(n=0, bsum=0.0, light=0, onsets=0, prev=0, stand=0, ttcmin=None))
        on = fnum(summ.get((arm, s), {}).get("onset_t"))
        br = float(r["brake"]); hi = 1 if br > LIGHT else 0
        if on is None or t < on:
            a["n"] += 1; a["bsum"] += br; a["light"] += hi; a["stand"] += int(float(r["speed"]) < 0.5)
            if hi and not a["prev"]: a["onsets"] += 1
        else:
            if int(r["inpath"]):
                v = float(r["ttc"]); a["ttcmin"] = v if a["ttcmin"] is None else min(a["ttcmin"], v)
        a["prev"] = hi
    out = {}
    for s, a in acc.items():
        n = max(1, a["n"])
        out[s] = dict(mean_cmd=a["bsum"] / n, light_share=a["light"] / n, onsets=a["onsets"],
                      stand=a["stand"] / n, ttcmin=a["ttcmin"])
    return out


res = {}; md = ["# Step 13 addendum A14: graded supervisory-to-brake interface in closed loop (R3-6)", ""]
for scen, short in SCEN:
    for score, suf in SCORES:
        key = "%s_%s" % (scen, score); D = {}; ok = True
        for vn, pre in VARIANTS:
            base = "%s_%s_A%s" % (pre, short, suf)
            if not os.path.exists(base + "_summary.csv"): ok = False; md.append("## %s: %s missing" % (key, base)); break
            D[vn] = (load(base + "_summary.csv"), base)
        if not ok: continue
        b0 = {vn: json.load(open(D[vn][1] + "_calib.json"))["B0"] for vn in D}
        seeds = sorted({s for (_, s) in D["graded"][0]})
        sets = {"all": seeds}
        if scen == "crossing": sets["valid"] = [s for s in seeds if s not in INV]
        TM = {(arm, vn): tick_measures(base + "_ticks.csv", Dd, arm) for vn, (Dd, base) in D.items() for arm in ARMS}
        md += ["## %s (B0: %s)" % (key, ", ".join("%s %.6f" % (k, v) for k, v in b0.items())), ""]
        R = {"B0": b0}
        for nm, Sd in sets.items():
            md += ["Seeds: %s (%d)" % (nm, len(Sd)), "",
                   "| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) "
                   "| Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) "
                   "| Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |",
                   "|---|---|---|---|---|---|---|---|---|---|---|"]
            rr = {}
            for arm in ARMS:
                for vn, (Dd, base) in D.items():
                    rows = [Dd.get((arm, s)) for s in Sd]; tm = TM[(arm, vn)]
                    x = dict(coll=sum(coll(r) for r in rows), reached=sum(reached(r) for r in rows),
                             imp=med([fnum(r.get("v_ego_contact")) for r in rows if r and coll(r)]),
                             ttcmin=med([tm[s]["ttcmin"] for s in Sd if s in tm]),
                             cmd=med([tm[s]["mean_cmd"] for s in Sd if s in tm]),
                             light=med([tm[s]["light_share"] for s in Sd if s in tm]),
                             onsets=med([tm[s]["onsets"] for s in Sd if s in tm]),
                             stand=med([tm[s]["stand"] for s in Sd if s in tm]),
                             dec=med([fnum(r.get("max_ego_decel")) for r in rows if r]))
                    rr["%s|%s" % (arm, vn)] = x
                    f = lambda v, p: "-" if v is None else p % v
                    md.append("| %s | %s | %d/%d | %d | %s | %s | %s | %s | %s | %s | %s |" % (
                        arm, vn, x["coll"], len(Sd), x["reached"], f(x["imp"], "%.2f"), f(x["ttcmin"], "%.2f"),
                        f(x["cmd"], "%.3f"), f(x["light"], "%.3f"), f(x["onsets"], "%.0f"), f(x["stand"], "%.2f"),
                        f(x["dec"], "%.1f")))
            tests = {}
            for arm in ARMS:
                for vn in ("graded", "graded + release limit"):
                    d1 = D[vn][0]; d0 = D["binary"][0]
                    b = sum(1 for s in Sd if coll(d1.get((arm, s))) and not coll(d0.get((arm, s))))
                    c = sum(1 for s in Sd if coll(d0.get((arm, s))) and not coll(d1.get((arm, s))))
                    tests["%s %s vs binary" % (arm, vn)] = dict(first_only=b, second_only=c, p=mcnemar(b, c))
            for vn in ("graded", "graded + release limit"):
                d = D[vn][0]
                for other in ("online", "fixed"):
                    b = sum(1 for s in Sd if coll(d.get(("clamp", s))) and not coll(d.get((other, s))))
                    c = sum(1 for s in Sd if coll(d.get((other, s))) and not coll(d.get(("clamp", s))))
                    tests["clamp vs %s, both %s" % (other, vn)] = dict(first_only=b, second_only=c, p=mcnemar(b, c))
            md += ["", "Exact McNemar (collisions, same seeds): " + "; ".join(
                "%s: %d vs %d, p = %.3g" % (k, v["first_only"], v["second_only"], v["p"]) for k, v in tests.items()), ""]
            R[nm] = dict(arms=rr, tests=tests)
        res[key] = R
json.dump(res, open("step13_graded_results.json", "w"), indent=1)
open("step13_graded_results.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
