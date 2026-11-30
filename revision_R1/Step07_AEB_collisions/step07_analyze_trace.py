#!/usr/bin/env python3
"""RESS revision, Step 7: analyse the per-tick AEB trace written by
step07_carla_aeb_trace.py.

Hypothesis under test (stated before the re-run): the fixed-TTC AEB rule brakes
only while TTC < 2 s and has no hold. Near standstill the closing speed falls
below 0.1 m/s, the harness then sets TTC to its 8 s cap, the rule releases the
brake, the nominal speed controller re-applies throttle, and the ego creeps into
the stopped lead vehicle at low speed.

For each seed it reports: collision (tick, ego speed and AEB state at contact);
the number of brake releases after the hazard trigger; whether the last release
before contact (or before the closest approach) happened with closing speed
<= 0.1 m/s and TTC at its cap; throttle and speed between that release and
contact.

Usage: python step07_analyze_trace.py aeb_lead_trace_ticks.csv aeb_lead_trace_summary.csv OUT_MD
"""
import csv, sys
from collections import defaultdict

ticks_path, summ_path, out = sys.argv[1:4]
T = defaultdict(list)
for r in csv.DictReader(open(ticks_path)):
    T[int(r["seed"])].append({k: float(v) for k, v in r.items()})
S = {int(r["seed"]): r for r in csv.DictReader(open(summ_path))}
TTC_CAP = max(x["ttc"] for v in T.values() for x in v)

rows = []
for seed, tr in sorted(T.items()):
    s = S[seed]; coll = s["collision"] == "1"
    post = [x for x in tr if x["t"] >= 8.0]                                  # after the lead starts braking (trigger 8 s)
    rel = [i for i in range(1, len(post)) if post[i - 1]["fire"] == 1 and post[i]["fire"] == 0]
    if coll and s["collision_tick"] != "":
        ck = int(s["collision_tick"]); end = next((i for i, x in enumerate(post) if x["k"] >= ck), len(post) - 1)
    else:
        end = min(range(len(post)), key=lambda i: post[i]["gap"])           # closest approach
    rel_before = [i for i in rel if i <= end]
    last = rel_before[-1] if rel_before else None
    e = {"seed": seed, "collision": coll, "releases_after_trigger": len(rel),
         "at_end": post[end], "last_release": None if last is None else post[last]}
    if last is not None:
        seg = post[last:end + 1]
        e["after_release"] = {"max_throttle": max(x["throttle"] for x in seg), "max_speed": max(x["speed"] for x in seg),
                              "seconds": round(seg[-1]["t"] - seg[0]["t"], 2),
                              "release_closing": post[last]["closing"], "release_ttc": post[last]["ttc"],
                              "release_gap": post[last]["gap"], "release_speed": post[last]["speed"]}
    rows.append(e)

coll = [e for e in rows if e["collision"]]
fits = lambda e: (e["last_release"] is not None and e["after_release"]["release_closing"] <= 0.1
                  and e["after_release"]["release_ttc"] >= TTC_CAP - 1e-9 and e["after_release"]["max_throttle"] > 0)
L = ["# Step 7: per-tick AEB trace, lead-braking scenario (re-run)", "",
     f"Seeds: {len(rows)}; collisions: {len(coll)}; TTC cap in the trace: {TTC_CAP:g} s.", "",
     "Hypothesis: contact follows a brake release at near-standstill (closing <= 0.1 m/s, TTC at its cap) "
     "and renewed throttle.", "",
     f"Collisions consistent with the hypothesis: {sum(fits(e) for e in coll)} of {len(coll)}.", "",
     "| seed | collision | brake releases after trigger | ego speed at contact / closest approach (m/s) | AEB on at that tick | "
     "last release: closing (m/s), TTC (s), gap (m), speed (m/s) | after release: max throttle, max speed (m/s), seconds to contact | fits |",
     "|---|---|---|---|---|---|---|---|"]
for e in rows:
    a, lr = e["at_end"], e.get("after_release")
    lrs = "-" if lr is None else f"{lr['release_closing']:.2f}, {lr['release_ttc']:.2f}, {lr['release_gap']:.2f}, {lr['release_speed']:.2f}"
    ars = "-" if lr is None else f"{lr['max_throttle']:.2f}, {lr['max_speed']:.2f}, {lr['seconds']:.2f}"
    L.append(f"| {e['seed']} | {'yes' if e['collision'] else 'no'} | {e['releases_after_trigger']} | {a['speed']:.2f} | "
             f"{'yes' if a['fire'] else 'no'} | {lrs} | {ars} | {'yes' if fits(e) else 'no'} |")
open(out, "w").write("\n".join(L) + "\n"); print("\n".join(L))
