#!/usr/bin/env python3
"""RESS revision, Step 7b: analyse the all-arms per-tick trace written by
step07b_carla_trace_all.py.

Questions (fixed before the run):
  Q1  When do each arm's collisions happen relative to the scenario phases:
      warm-up (t < 0, lead not yet driven), lead driving (0 <= t < trigger),
      lead braking (t >= trigger)? Ego and lead speed at contact.
  Q2  What does the lead vehicle actually do in each phase (speed)?
  Q3  Does a full brake command reach the vehicle (brake read back from CARLA),
      and what longitudinal deceleration results? Split by bumper gap
      (< 0.5 m vs >= 2 m) to see whether proximity to the lead matters.
  Q4  How does the harness gap (centre distance - 4.5 m) compare with the
      bumper-to-bumper gap from the bounding boxes?

Usage: python step07b_analyze.py PREFIX_ticks.csv PREFIX_summary.csv TRIGGER_S OUT_MD
"""
import csv, sys, statistics as st
from collections import defaultdict

ticks_path, summ_path, trig, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
ARMS = ["fixed", "online", "clamp", "aeb"]
T = defaultdict(list)
for r in csv.DictReader(open(ticks_path)):
    T[(r["arm"], int(r["seed"]))].append({k: (float(v) if v not in ("", None) and k != "arm" else v) for k, v in r.items()})
S = [r for r in csv.DictReader(open(summ_path)) if r["collision"] != ""]
med = lambda v: st.median(v) if v else float("nan")
phase = lambda t: "warm-up (t<0, lead parked)" if t < 0 else (f"lead driving (0<=t<{trig:g})" if t < trig else f"lead braking (t>={trig:g})")
L = [f"# Step 7b: all-arms per-tick trace ({len(S)} episodes)", ""]

L += ["## Q1 Collisions by arm and phase", "", "| arm | episodes | collisions | warm-up | lead driving | lead braking | ego speed at contact (median, range) m/s | lead speed at contact (median) m/s |",
      "|---|---|---|---|---|---|---|---|"]
for a in ARMS:
    r = [x for x in S if x["arm"] == a]; c = [x for x in r if x["collision"] == "1"]
    ph = defaultdict(int)
    for x in c: ph[phase(float(x["collision_t"]))] += 1
    es = [float(x["collision_ego_speed"]) for x in c]; hs = [float(x["collision_hazard_speed"]) for x in c]
    keys = sorted({phase(-1), phase(0), phase(trig)}, key=lambda s: ("warm" not in s, "braking" in s))
    L.append(f"| {a} | {len(r)} | {len(c)} | " + " | ".join(str(ph[k]) for k in keys) +
             (f" | {med(es):.2f} ({min(es):.2f}-{max(es):.2f}) | {med(hs):.2f} |" if c else " | - | - |"))

L += ["", "## Q2 Lead (hazard) speed by phase, all arms and seeds (m/s)", "", "| phase | median | 90th percentile | max |", "|---|---|---|---|"]
allt = [x for v in T.values() for x in v]
for lo, hi, lab in ((-1e9, 0, "warm-up"), (0, trig, "lead driving"), (trig, 1e9, "lead braking")):
    v = sorted(x["hazard_speed"] for x in allt if lo <= x["t"] < hi)
    if v: L.append(f"| {lab} | {med(v):.2f} | {v[int(0.9 * (len(v) - 1))]:.2f} | {max(v):.2f} |")

L += ["", "## Q3 Full brake commands: what reaches the vehicle and the resulting deceleration", "",
      "Ticks with commanded brake = 1.0 and ego speed > 0.5 m/s, before any collision.", "",
      "| arm | bumper gap | ticks | applied brake (min / median) | hand brake on | longitudinal acceleration median (m/s^2) | 10th-90th percentile |",
      "|---|---|---|---|---|---|---|"]
for a in ARMS:
    for lo, hi, lab in ((-1e9, 0.5, "< 0.5 m"), (2.0, 1e9, ">= 2 m")):
        v = [x for (arm, s), tr in T.items() if arm == a for x in tr
             if x["cmd_brake"] == 1.0 and x["ego_speed"] > 0.5 and x["collided_so_far"] == 0 and lo <= x["bumper_gap"] < hi]
        if not v: L.append(f"| {a} | {lab} | 0 | - | - | - | - |"); continue
        acc = sorted(x["ego_acc_fwd"] for x in v); ab = sorted(x["applied_brake"] for x in v)
        L.append(f"| {a} | {lab} | {len(v)} | {ab[0]:.2f} / {med(ab):.2f} | {sum(int(x['hand_brake']) for x in v)} | {med(acc):.2f} | "
                 f"{acc[int(0.1 * (len(acc) - 1))]:.2f} to {acc[int(0.9 * (len(acc) - 1))]:.2f} |")

L += ["", "## Q4 Harness gap versus bounding-box bumper gap", ""]
d = [x["gap_harness"] - x["bumper_gap"] for x in allt if x["gap_harness"] > 0]
L.append(f"harness gap minus bumper gap (ticks with harness gap > 0): median {med(d):.2f} m, range {min(d):.2f} to {max(d):.2f} m.")
open(out, "w").write("\n".join(L) + "\n"); print("\n".join(L))
