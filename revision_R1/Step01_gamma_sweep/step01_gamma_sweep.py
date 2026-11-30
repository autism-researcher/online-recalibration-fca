#!/usr/bin/env python3
"""RESS revision, Step 1 (Reviewer 2, Major comment 7): step-size sweep.

For each fixed step size gamma, runs the unclamped online update and the
clamped update (m = 0.02, N_s = 2500) on every one of the 547 segments and
reports, at the target tau = 0.10:
  rate deviation, mean-max and mean under-protection (trailing and centered
  references), realized intervention rate, composite missed danger, and, on
  the external TTC/DRAC panel, step-missed, episodes missed and the release
  rate (released / multi-step episodes).

Every estimator, metric and protocol is imported unchanged from
final_pipeline.py (v1.3.0, SHA-256 4a48ba00...e05a, the script that produced
the submitted results). Nothing in that file is modified.

The gamma grid was fixed before any result was seen:
  0.002, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20
(0.01-0.20 is the grid of the submitted Fig. 6A; 0.002 and 0.005 extend it to
the smaller steps the reviewer mentions).

Self-check: at gamma = 0.05 every per-segment number must equal the submitted
final_causal.json exactly; the script stops if any differs.

Usage:
  python step01_gamma_sweep.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

GAMMAS = [0.002, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20]
REF_GAMMA = 0.05
# Self-check tolerance: integers (counts) must match exactly; floats may differ by
# at most FLOAT_TOL in absolute value. numpy 1.x and 2.x sum long arrays in a
# different order, which changes averages in the last bit (observed max 2e-17).
FLOAT_TOL = 1e-12


def job(args):
    corpus, i, S, T_, D_, I_, thr = args
    tau, WIN, WARM, NS, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["MARGIN"]
    hz = C["HZ"][corpus]; L = len(S)
    B0 = float(np.quantile(S[:WIN], 1 - tau))
    Bc = fp.centered_B(S, WIN, tau); Bt = fp.trailing_B(S, WIN, tau)
    U = fp.U_past(S, NS, tau)
    keep = np.zeros(L, bool); keep[WARM:] = True
    comp = (S > thr) & keep
    ssm_eps = {}
    for name, var, th in C["SSMS"]:
        dg = (np.isfinite(T_) & (T_ < th)) if var == "ttc" else (D_ > th)
        ssm_eps[name] = (dg, fp.episodes(dg, I_, WARM))
    out = {"corpus": corpus, "segment": i, "gamma": {}}
    for g in GAMMAS:
        arms = {"online": fp.online(S, B0, g, tau), "clamp": fp.clamp(S, U, B0, g, tau, M)}
        row = {}
        for a, b in arms.items():
            act = S > b
            r = {"cal": fp.calib(S, b, Bc, WARM, WIN, tau),
                 "cal_trail": fp.calib(S, b, Bt, WARM, WIN, tau),
                 "rate": float(act[keep].mean()),
                 "comp": [int((comp & ~act).sum()), int(comp.sum())], "ssm": {}}
            for name, (dg, eps) in ssm_eps.items():
                e = fp.ep_counts(act, eps, I_, hz); e.pop("delays")
                e["step_missed"] = int((dg & keep & ~act).sum()); e["steps"] = int((dg & keep).sum())
                r["ssm"][name] = e
            row[a] = r
        out["gamma"][str(g)] = row
    return out


def check_against_submitted(rows, ref_rows):
    """Exact per-segment equality with the submitted run at gamma = 0.05."""
    ref = {(r["corpus"], r["segment"]): r for r in ref_rows}
    if len(ref) != len(rows): raise SystemExit(f"segment count {len(rows)} != submitted {len(ref)}")
    diff = {}   # quantity -> [segments beyond tolerance, max |difference|]
    seen = [0.0]  # largest float difference within tolerance
    def cmp(name, x, y):
        xs, ys = (x, y) if isinstance(x, list) else ([x], [y])
        for j, (u, v) in enumerate(zip(xs, ys)):
            k = f"{name}[{j}]" if len(xs) > 1 else name
            d = abs(u - v)
            exact = isinstance(u, int) and isinstance(v, int)
            if (exact and d != 0) or (not exact and d > FLOAT_TOL):
                e = diff.setdefault(k, [0, 0.0]); e[0] += 1; e[1] = max(e[1], d)
            elif d: seen[0] = max(seen[0], d)
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]; g = r["gamma"][str(REF_GAMMA)]
        for a in ("online", "clamp"):
            cmp(f"{a} cal(centered) [rate_dev,meanmax_up,mean_up]", g[a]["cal"], s["cal"][a])
            cmp(f"{a} cal(trailing) [rate_dev,meanmax_up,mean_up]", g[a]["cal_trail"], s["cal_trail"][a])
            cmp(f"{a} realized rate", g[a]["rate"], s["rate"][a])
            cmp(f"{a} composite missed", g[a]["comp"][0], s["comp"][a][0])
            for name, *_ in C["SSMS"]:
                for k in ("n", "missed", "multi", "released", "step_missed"):
                    cmp(f"{a} {name} {k}", g[a]["ssm"][name][k], s["ssm"][name][a][k])
    return len(rows), diff, seen[0]


def aggregate(rows):
    res = {}
    for g in map(str, GAMMAS):
        res[g] = {}
        for a in ("online", "clamp"):
            R = [r["gamma"][g][a] for r in rows]
            cal = np.mean([x["cal"] for x in R], axis=0); calt = np.mean([x["cal_trail"] for x in R], axis=0)
            ent = {"rate_dev": round(float(cal[0]), 4),
                   "meanmax_up_trailing": round(float(calt[1]), 3), "meanmax_up_centered": round(float(cal[1]), 3),
                   "mean_up_trailing": round(float(calt[2]), 4), "mean_up_centered": round(float(cal[2]), 4),
                   "realized_rate": round(float(np.mean([x["rate"] for x in R])), 3),
                   "composite_missed": round(sum(x["comp"][0] for x in R) / sum(x["comp"][1] for x in R), 3), "ssm": {}}
            for name, *_ in C["SSMS"]:
                tot = lambda k: sum(x["ssm"][name][k] for x in R)
                ent["ssm"][name] = {"step_missed": round(tot("step_missed") / tot("steps"), 3),
                                    "episodes_missed": round(tot("missed") / tot("n"), 3),
                                    "released": round(tot("released") / tot("multi"), 3),
                                    "counts": {k: tot(k) for k in ("steps", "n", "multi", "missed", "released")}}
            res[g][a] = ent
    return res


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    folder, weights, labels, ref_path, out_path = sys.argv[1:6]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    t0 = time.time()
    data = {c: fp.load_compact(c, folder, weights, labels) for c in ("highd", "ngsim", "waymo")}
    pooled = np.concatenate([d["R"][i * C["SEG"] + C["WARM"]:(i + 1) * C["SEG"]]
                             for d in data.values() for i in range(len(d["R"]) // C["SEG"])])
    thr = float(np.quantile(pooled, C["COMPOSITE_Q"])); del pooled
    ref = json.load(open(ref_path))
    if abs(thr - ref["manifest"]["composite_threshold"]) > 0: raise SystemExit("composite threshold differs")
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]], d["ttc"][i * C["SEG"]:(i + 1) * C["SEG"]],
             d["drac"][i * C["SEG"]:(i + 1) * C["SEG"]], d["tid"][i * C["SEG"]:(i + 1) * C["SEG"]], thr)
            for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    print(f"{len(jobs)} segments; gammas {GAMMAS}", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    n, diff, maxf = check_against_submitted(rows, ref["segments"])
    if diff:
        print(f"SELF-CHECK FAILED at gamma={REF_GAMMA}: quantities that differ from the submitted run")
        print("  (segments differing out of %d, largest absolute difference)" % n)
        for k, (cnt, mx) in sorted(diff.items()):
            print(f"  {k}: {cnt} segments, max |diff| {mx:.3g}")
        check = {"passed": False, "segments": n,
                 "differences": {k: {"segments": c, "max_abs_diff": m} for k, (c, m) in diff.items()}}
        out_path = out_path.replace(".json", "_SELFCHECK_FAILED.json")
    else:
        print(f"SELF-CHECK PASSED: gamma={REF_GAMMA} reproduces the submitted run on all {n} segments "
              f"(counts exact; largest float difference {maxf:.2g}, tolerance {FLOAT_TOL:g})")
        check = {"passed": True, "segments": n, "max_float_diff": maxf, "float_tol": FLOAT_TOL}
    res = aggregate(rows)
    manifest = {"gammas": GAMMAS, "config": C, "composite_threshold": thr,
                "pipeline_sha256": sha256(fp.__file__), "script_sha256": sha256(os.path.abspath(__file__)),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "inputs": {os.path.relpath(p, os.path.dirname(os.path.normpath(folder))): sha256(p)
                           for d in data.values() for p in d["files"]},
                "self_check": check,
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows}, open(out_path, "w"))
    print(json.dumps(res, indent=1))
    print(f"done in {time.time() - t0:.0f}s -> {out_path}")
    if diff: sys.exit(1)
