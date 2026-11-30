#!/usr/bin/env python3
"""RESS revision, Step 5 (Reviewer 3, comment 4): results without NGSIM
(HighD + Waymo) and per corpus, so the free-flowing / urban evidence can be
shown prominently.

No new simulation. Reads
  * numbers.json (submitted, from make_tables.py v1.3.0): fixed boundary,
    unclamped online, rate-matched online, clamp and fixed-TTC AEB, with their
    segment-clustered bootstrap intervals (seed 0, 2,000 draws);
  * step01_results.json (Step 1, self-checked): the unclamped online update at
    gamma = 0.002, to which the same interval convention is applied here
    (make_tables.ratio_ci / mean_ci logic, seed 0, 2,000 draws).

Groups: highd (117 segments, free-flowing German motorway), waymo (30, US
urban), no_ngsim (HighD + Waymo, 147).

Self-check (stops on failure): the gamma = 0.05 online values recomputed from
the Step 1 per-segment rows equal the submitted numbers.json point estimates
for every group, measure and quantity (within 1e-12).

Usage:
  python step05_free_flow_subset.py NUMBERS_JSON STEP01_RESULTS_JSON OUT_DIR
"""
import json, sys, os, hashlib, time, platform
import numpy as np

SSMS = ["TTC<1.5s", "TTC<1.0s", "DRAC>3.4", "DRAC>7.5"]
GROUPS = {"highd": ("highd",), "waymo": ("waymo",), "no_ngsim": ("highd", "waymo")}
NB, SEED, TOL = 2000, 0, 1e-12
ARMS = [("fixed", "fixed boundary"), ("online", "online (unclamped), gamma=0.05"),
        ("online_g0.002", "online (unclamped), gamma=0.002"), ("online_match", "online, rate-matched (tau=0.14)"),
        ("clamp", "online + clamp (proposed)"), ("aeb", "fixed-TTC AEB")]


def ratio_ci(num, den, rng):
    num = np.asarray(num, float); den = np.asarray(den, float)
    if den.sum() == 0: return [None, None, None]
    k = len(num); bs = []
    for _ in range(NB):
        s = rng.integers(0, k, k)
        if den[s].sum() > 0: bs.append(num[s].sum() / den[s].sum())
    return [float(num.sum() / den.sum()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def mean_ci(x, rng):
    x = np.asarray(x, float); bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(NB)]
    return [float(x.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def from_step01(R, g, rng):
    """Same quantities as numbers.json, from Step 1 per-segment rows at step size g."""
    x = [r["gamma"][g]["online"] for r in R]
    out = {"rate": float(np.mean([v["rate"] for v in x])),
           "cal": [float(np.mean([v["cal"][j] for v in x])) for j in range(3)],
           "cal_trail": [float(np.mean([v["cal_trail"][j] for v in x])) for j in range(3)],
           "meanmax_trail_ci": mean_ci([v["cal_trail"][1] for v in x], rng),
           "comp_missed": ratio_ci([v["comp"][0] for v in x], [v["comp"][1] for v in x], rng), "ssm": {}}
    for n in SSMS:
        s = [v["ssm"][n] for v in x]
        out["ssm"][n] = {"step_missed": ratio_ci([v["step_missed"] for v in s], [v["steps"] for v in s], rng),
                         "ep_missed": ratio_ci([v["missed"] for v in s], [v["n"] for v in s], rng),
                         "released": ratio_ci([v["released"] for v in s], [v["multi"] for v in s], rng),
                         "steps": sum(v["steps"] for v in s), "episodes": sum(v["n"] for v in s)}
    return out


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    num_path, s1_path, out_dir = sys.argv[1:4]
    os.makedirs(out_dir, exist_ok=True)
    N = json.load(open(num_path)); S1 = json.load(open(s1_path))
    if not S1["manifest"]["self_check"]["passed"]: raise SystemExit("Step 1 results did not pass their self-check")
    rows = S1["segments"]; rng = np.random.default_rng(SEED)
    # ---- self-check: gamma = 0.05 from Step 1 rows vs submitted numbers.json
    bad, worst = [], 0.0
    def cmp(tag, u, v):
        global worst
        d = abs(u - v); worst = max(worst, d)
        if d > TOL: bad.append(f"{tag}: {u} vs {v}")
    for g, cs in GROUPS.items():
        R = [r for r in rows if r["corpus"] in cs]; e = from_step01(R, "0.05", np.random.default_rng(SEED))
        cmp(f"{g} rate", e["rate"], N[f"rate.{g}"]["online"])
        for j in range(3):
            cmp(f"{g} cal[{j}]", e["cal"][j], N[f"cal.{g}"]["online"][j])
            cmp(f"{g} cal_trail[{j}]", e["cal_trail"][j], N[f"cal_trail.{g}"]["online"][j])
        cmp(f"{g} comp missed", e["comp_missed"][0], N[f"comp.{g}"]["online"]["missed"][0])
        for n in SSMS:
            for k in ("step_missed", "ep_missed", "released"):
                if N[f"ssm.{g}"][n]["online"][k][0] is None: continue
                cmp(f"{g} {n} {k}", e["ssm"][n][k][0], N[f"ssm.{g}"][n]["online"][k][0])
    if bad:
        print(f"SELF-CHECK FAILED ({len(bad)}):"); [print("  " + b) for b in bad[:20]]; raise SystemExit(1)
    print(f"SELF-CHECK PASSED: gamma=0.05 from Step 1 rows equals the submitted numbers for highd, waymo and "
          f"HighD+Waymo (largest difference {worst:.2g}, tolerance {TOL:g})")
    # ---- assemble
    res = {}
    for g, cs in GROUPS.items():
        R = [r for r in rows if r["corpus"] in cs]; small = from_step01(R, "0.002", rng)
        ent = {"segments": len(R)}
        for a, _ in ARMS:
            if a == "online_g0.002":
                ent[a] = {"rate": small["rate"], "rate_dev": small["cal"][0], "meanmax_trail": small["cal_trail"][1],
                          "meanmax_centered": small["cal"][1], "comp_missed": small["comp_missed"],
                          "ssm": {n: {k: small["ssm"][n][k] for k in ("step_missed", "ep_missed", "released")} for n in SSMS}}
            else:
                cal = N[f"cal.{g}"].get(a); calt = N[f"cal_trail.{g}"].get(a)
                ent[a] = {"rate": N[f"rate.{g}"][a], "rate_dev": cal[0] if cal else None,
                          "meanmax_trail": calt[1] if calt else None, "meanmax_centered": cal[1] if cal else None,
                          "comp_missed": N[f"comp.{g}"][a]["missed"],
                          "ssm": {n: {k: N[f"ssm.{g}"][n][a][k] for k in ("step_missed", "ep_missed", "released")} for n in SSMS}}
        ent["counts"] = {n: {"steps": N[f"ssm.{g}"][n]["steps"], "episodes": N[f"ssm.{g}"][n]["episodes"]} for n in SSMS}
        res[g] = ent
    manifest = {"numbers_sha256": sha256(num_path), "step01_sha256": sha256(s1_path),
                "script_sha256": sha256(os.path.abspath(__file__)), "bootstrap": {"draws": NB, "seed": SEED},
                "self_check": {"passed": True, "max_diff": worst, "tol": TOL},
                "python": platform.python_version(), "numpy": np.__version__, "created": time.strftime("%Y-%m-%d %H:%M:%S")}
    json.dump({"manifest": manifest, "results": res}, open(os.path.join(out_dir, "step05_results.json"), "w"), indent=1)
    f = lambda v: "-" if v is None else f"{v:.3f}"
    ci = lambda c: "-" if c[0] is None else f"{c[0]:.3f} [{c[1]:.3f}, {c[2]:.3f}]"
    L = ["# Step 5 (R3-4): HighD + Waymo (no NGSIM) and per corpus", "",
         "Point estimate [segment-clustered 95% bootstrap interval]. AEB has no boundary, so no calibration values.", ""]
    for g, title in (("no_ngsim", "HighD + Waymo (147 segments)"), ("highd", "HighD only (117 segments, free-flowing motorway)"),
                     ("waymo", "Waymo only (30 segments, urban)")):
        e = res[g]
        L += [f"## {title}", "", "Danger steps / episodes: " + "; ".join(
            f"{n} {e['counts'][n]['steps']:,} / {e['counts'][n]['episodes']:,}" for n in SSMS), "",
            "| arm | realized rate | rate dev. | mean-max UP trailing | mean-max UP centered | composite missed |",
            "|---|---|---|---|---|---|"]
        for a, lab in ARMS:
            x = e[a]; rd = "-" if x["rate_dev"] is None else f"{x['rate_dev']:.4f}"
            L.append(f"| {lab} | {x['rate']:.3f} | {rd} | {f(x['meanmax_trail'])} | {f(x['meanmax_centered'])} | {ci(x['comp_missed'])} |")
        for k, kl in (("step_missed", "step missed"), ("ep_missed", "episodes missed"), ("released", "released (of multi-step episodes)")):
            L += ["", f"{kl}:", "", "| arm | " + " | ".join(SSMS) + " |", "|---|" + "---|" * len(SSMS)]
            for a, lab in ARMS:
                L.append(f"| {lab} | " + " | ".join(ci(e[a]["ssm"][n][k]) for n in SSMS) + " |")
        L.append("")
    open(os.path.join(out_dir, "step05_summary.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
