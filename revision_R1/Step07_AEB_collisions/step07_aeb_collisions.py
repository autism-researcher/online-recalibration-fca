#!/usr/bin/env python3
"""RESS revision, Step 7 (Reviewer 3, comment 10): what the released CARLA logs
show about the fixed-TTC AEB collisions in the lead-braking scenario.

Reads only the submitted per-seed logs cs_lead_b.csv, cs_cut_b.csv,
cs_cross_b.csv (columns: scenario, arm, seed, collision, min_ttc, max_drac, pet).
The logs hold one summary row per seed; no per-tick trace exists.

Usage: python step07_aeb_collisions.py REPO_DIR OUT_MD
"""
import csv, os, sys, statistics as st
repo, out = sys.argv[1:3]
L = ["# Step 7 (R3-10): fixed-TTC AEB collisions in the lead-braking scenario", "",
     "Source: per-seed summary logs (one row per seed; no per-tick trace).", ""]
for f in ("cs_lead_b.csv", "cs_cut_b.csv", "cs_cross_b.csv"):
    rows = list(csv.DictReader(open(os.path.join(repo, f))))
    L += [f"## {f}", "", "| arm | seeds | collisions | max DRAC in collision seeds (m/s^2) | median max DRAC, no-collision seeds | seeds with min TTC = 0 |", "|---|---|---|---|---|---|"]
    for a in ("fixed", "online", "clamp", "aeb"):
        r = [x for x in rows if x["arm"] == a and x["collision"] != ""]
        c = [x for x in r if x["collision"] == "1"]; nc = [float(x["max_drac"]) for x in r if x["collision"] == "0"]
        cd = ", ".join(f"seed {x['seed']}: {float(x['max_drac']):.2f}" for x in c[:6]) + (" ..." if len(c) > 6 else "")
        if len(c) > 6: cd = f"median {st.median(float(x['max_drac']) for x in c):.1f}, range {min(float(x['max_drac']) for x in c):.1f}-{max(float(x['max_drac']) for x in c):.1f}"
        L.append(f"| {a} | {len(r)} | {len(c)} | {cd or '-'} | {st.median(nc):.2f} | {sum(float(x['min_ttc']) == 0 for x in r)} |" if nc else
                 f"| {a} | {len(r)} | {len(c)} | {cd or '-'} | - | {sum(float(x['min_ttc']) == 0 for x in r)} |")
    L.append("")
open(out, "w").write("\n".join(L) + "\n"); print("\n".join(L))
