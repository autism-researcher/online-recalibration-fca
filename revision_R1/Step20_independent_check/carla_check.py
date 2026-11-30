#!/usr/bin/env python3
"""Independent check of the frozen CARLA result files from the tick logs (does not import the harness).
1. Recompute per episode: collision (any geometric or sensor contact), conflict onset time, pre-event
   intervention rate (0 <= t < onset, or t >= 0 if no onset), and compare with *_summary.csv.
2. Replay each supervisor from its definition on the logged risk scores and compare the decisions and
   boundaries with the logged ones: fixed (R > B0); online ACI (decide at B, then B <- clip(B + g(I - tau)));
   clamp (slow window pre-filled with the calibration scores, current score appended, U = 0.9-quantile,
   B_eff = min(B, U + m), decide at B_eff, then update B).
"""
import sys, csv, json, collections
import numpy as np

TAU, G, M, SLOW, T_ON = 0.10, float(sys.argv[2]) if len(sys.argv) > 2 else 0.05, 0.02, 2500, -2.0
base = sys.argv[1]
calib = json.load(open(base + "_calib.json")); B0 = calib["B0"]; cal = calib["calib_R"]
summ = {(r["arm"], int(r["seed"])): r for r in csv.DictReader(open(base + "_summary.csv"))}
ep = collections.defaultdict(list)
for r in csv.DictReader(open(base + "_ticks.csv")):
    ep[(r["arm"], int(r["seed"]))].append(r)

f = lambda x: float(x) if x not in ("", None) else None
mis = collections.Counter(); n = collections.Counter(); worst = collections.defaultdict(float); dec = collections.Counter()
for (arm, seed), rows in ep.items():
    s = summ[(arm, seed)]
    if s.get("status", "ok") != "ok": continue
    n[arm] += 1
    t = np.array([float(r["t"]) for r in rows])
    coll = any(int(r["geo_contact"]) or int(r["sensor_contact"]) for r in rows)
    if int(float(s["collision"] or 0)) != int(coll): mis[(arm, "collision")] += 1
    on = [float(r["t"]) for r in rows if int(r["onset"])]
    on_t = on[0] if on else None
    so = f(s["onset_t"])
    if (on_t is None) != (so is None) or (on_t is not None and abs(on_t - so) > 1e-6): mis[(arm, "onset_t")] += 1
    fire = np.array([int(r["fire"]) for r in rows])
    pm = (t >= 0) & ((t < on_t) if on_t is not None else True)
    pr = fire[pm].mean() if pm.any() else None
    sp = f(s["pre_event_rate"])
    if (pr is None) != (sp is None) or (pr is not None and abs(pr - sp) > 1e-9): mis[(arm, "pre_event_rate")] += 1
    # supervisor replay
    if arm not in ("fixed", "online", "clamp"): continue
    B = B0; dq = collections.deque(cal[-SLOW:], maxlen=SLOW)
    for r in rows:
        tt = float(r["t"])
        if tt < T_ON - 1e-9:
            continue
        R = float(r["risk"])
        if arm == "fixed":
            I = R > B0; Blog = B0
        elif arm == "online":
            I = R > B; B = min(1.0, max(0.0, B + G * ((1.0 if I else 0.0) - TAU))); Blog = B
        else:
            dq.append(R)
            U = float(np.quantile(dq, 1 - TAU)) if len(dq) > 20 else B
            Be = min(B, U + M); I = R > Be
            B = min(1.0, max(0.0, B + G * ((1.0 if I else 0.0) - TAU))); Blog = Be
            worst[(arm, "B_fast")] = max(worst[(arm, "B_fast")], abs(B - float(r["B_fast"])))
        dec[(arm, "ticks")] += 1
        if int(I) != int(r["fire"]):
            dec[(arm, "decision mismatch")] += 1
            thr = Blog if arm != "online" else (B - G * ((1.0 if I else 0.0) - TAU))
            gap = abs(R - (B0 if arm == "fixed" else thr))
            dec[(arm, "of which tie |R-B|<1e-5")] += int(gap < 1e-5)
            if gap >= 1e-5: print("   NON-TIE", base, arm, r["seed"], r["t"], R, thr)
        # resynchronise with the logged state (the logged risk is rounded to 5 decimals)
        if arm == "online": B = float(r["B_eff"])
        if arm == "clamp": B = float(r["B_fast"])
        worst[(arm, "B_eff")] = max(worst[(arm, "B_eff")], abs(Blog - float(r["B_eff"])))
print(base, "B0 %.6f, episodes per arm %s" % (B0, dict(n)))
print("  summary mismatches:", dict(mis) if mis else "none")
print("  supervisor replay:", {k: v for k, v in dec.items()}, {k: "%.1e" % v for k, v in worst.items()})
