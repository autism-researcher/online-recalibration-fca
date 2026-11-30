#!/usr/bin/env python3
"""Step 13 addendum A12 analysis (pre-specified in carla_v2_design_addendum_A12.md). Stdlib only.
Run in Step13_CARLA_v2:  python step13_gamma_analyze.py   -> step13_gamma_results.md / .json"""
import csv, json, os
from math import factorial

INV = {4, 7, 15, 20, 24, 32, 34, 40, 45, 46, 47}   # crossing validity (frozen no-supervisor arm)
SCEN = [("lead_brake", "lead"), ("cut_in", "cut"), ("crossing", "cross")]
SCORES = [("full", ""), ("exo", "_exo")]

def comb(n, k): return factorial(n) // (factorial(k) * factorial(n - k))
def mcnemar(b, c):
    n = b + c
    if n == 0: return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2.0 ** n)
def fnum(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def load(path):
    return {(r["arm"], int(r["seed"])): r for r in csv.DictReader(open(path))}
def coll(r): return int(r["collision"] or 0) if r else 0
def reached(r): return 1 if r and r.get("onset_t") not in ("", None) else 0
def med(v):
    v = sorted(x for x in v if x is not None)
    if not v: return None
    n = len(v); return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])

def b_rise(ticks_path, arm_name):
    """per seed: max B_eff during the conflict (onset .. end) minus B_eff at onset"""
    out = {}; cur = {}
    for r in csv.DictReader(open(ticks_path)):
        if r["arm"] != arm_name: continue
        s = int(r["seed"]); st = cur.setdefault(s, {"b0": None, "bmax": None, "done": False})
        if st["done"]: continue
        on = r.get("onset") in ("1", "True", "true")
        b = fnum(r["B_eff"])
        if on and b is not None:
            if st["b0"] is None: st["b0"] = b
            st["bmax"] = b if st["bmax"] is None else max(st["bmax"], b)
        if r.get("geo_contact") in ("1", "True", "true") or r.get("sensor_contact") in ("1", "True", "true"):
            st["done"] = True
    for s, st in cur.items():
        if st["b0"] is not None: out[s] = st["bmax"] - st["b0"]
    return out

res = {}; md = ["# Step 13 addendum A12: gamma = 0.002 in closed loop (R2-M7, R2-M8)", ""]
for scen, short in SCEN:
    for score, suf in SCORES:
        key = "%s_%s" % (scen, score)
        fz = "full_%s_A%s" % (short, suf); gz = "g0002_%s_A%s" % (short, suf)
        if not os.path.exists(gz + "_summary.csv"):
            md.append("## %s: %s missing" % (key, gz)); continue
        F = load(fz + "_summary.csv"); G = load(gz + "_summary.csv")
        b0f = json.load(open(fz + "_calib.json"))["B0"]; b0g = json.load(open(gz + "_calib.json"))["B0"]
        cfg = json.load(open(gz + "_config.json"))
        seeds = sorted({s for (_, s) in G})
        sets = {"all": seeds}
        if scen == "crossing": sets["valid"] = [s for s in seeds if s not in INV]
        R = {"B0_frozen": b0f, "B0_g0002": b0g, "B0_equal": abs(b0f - b0g) < 1e-12,
             "gamma_in_config": cfg["CFG"]["GAMMA"]}
        arms = {"online g0.05": ("F", "online"), "clamp g0.05": ("F", "clamp"),
                "online g0.002": ("G", "online"), "clamp g0.002": ("G", "clamp"), "none": ("F", "none")}
        md += ["## %s (B0 frozen %.6f, A12 %.6f, equal: %s; gamma %s)" % (key, b0f, b0g, R["B0_equal"], R["gamma_in_config"]), ""]
        for nm, S in sets.items():
            md += ["Seeds: %s (%d)" % (nm, len(S)), "",
                   "| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |",
                   "|---|---|---|---|---|---|"]
            rr = {}
            for an, (src, arm) in arms.items():
                D = F if src == "F" else G
                rows = [D.get((arm, s)) for s in S]
                rise = {}
                if arm in ("online", "clamp"):
                    rise = b_rise((fz if src == "F" else gz) + "_ticks.csv", arm)
                rr[an] = dict(coll=sum(coll(r) for r in rows), reached=sum(reached(r) for r in rows),
                              pre=med([fnum(r.get("pre_event_rate")) for r in rows if r]),
                              imp=med([fnum(r.get("v_ego_contact")) for r in rows if r and coll(r)]),
                              rise=med([rise.get(s) for s in S]))
                x = rr[an]
                md.append("| %s | %d/%d | %d | %s | %s | %s |" % (an, x["coll"], len(S), x["reached"],
                          "-" if x["pre"] is None else "%.3f" % x["pre"], "-" if x["imp"] is None else "%.2f" % x["imp"],
                          "-" if x["rise"] is None else "%.3f" % x["rise"]))
            tests = {}
            for a1, a2 in [("online g0.002", "online g0.05"), ("online g0.002", "clamp g0.05"), ("clamp g0.002", "clamp g0.05"), ("online g0.002", "clamp g0.002")]:
                d1 = F if arms[a1][0] == "F" else G; d2 = F if arms[a2][0] == "F" else G
                b = sum(1 for s in S if coll(d1.get((arms[a1][1], s))) and not coll(d2.get((arms[a2][1], s))))
                c = sum(1 for s in S if coll(d2.get((arms[a2][1], s))) and not coll(d1.get((arms[a1][1], s))))
                tests["%s vs %s" % (a1, a2)] = dict(first_only=b, second_only=c, p=mcnemar(b, c))
            md += ["", "Exact McNemar (collisions, same seeds): " + "; ".join(
                "%s: %d vs %d, p = %.3g" % (k, v["first_only"], v["second_only"], v["p"]) for k, v in tests.items()), ""]
            R[nm] = dict(arms=rr, tests=tests)
        res[key] = R
json.dump(res, open("step13_gamma_results.json", "w"), indent=1)
open("step13_gamma_results.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
