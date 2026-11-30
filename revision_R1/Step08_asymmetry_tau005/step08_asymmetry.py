#!/usr/bin/env python3
"""RESS revision, Step 8 (Reviewer 3, comment 7): the step asymmetry at tau = 0.05.

The online update is B <- clip(B + gamma * (1[R > B] - tau)): an exceedance raises
B by gamma*(1 - tau), a non-exceedance lowers it by gamma*tau. The ratio is
(1 - tau)/tau: 9:1 at tau = 0.10 and 19:1 at tau = 0.05.

This script checks the arithmetic and measures, on all 547 segments at gamma = 0.05,
for tau = 0.05 and tau = 0.10, the unclamped online update and the clamp
(m = 0.02, N_s = 2500):
  rate deviation, mean-max and mean under-protection (trailing and centered
  references), realized rate, and threshold excursions above the trailing
  reference (share of steps with B above it, mean and 95th-percentile run length
  in steps, and mean-max excursion height).

Estimators, references and metrics are imported unchanged from final_pipeline.py
(v1.3.0, SHA-256 4a48ba00...e05a). Self-check: at tau = 0.10 the rate deviation,
under-protection and realized rate must equal the submitted final_causal.json.

Usage:
  python step08_asymmetry.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

TAUS = [0.05, 0.10]
GAMMA = C["GAMMA"] if "GAMMA" in C else 0.05
FLOAT_TOL = 1e-12


def runs(mask):
    """Lengths of consecutive True runs."""
    if not mask.any(): return np.empty(0, int)
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return np.flatnonzero(d == -1) - np.flatnonzero(d == 1)


def job(args):
    corpus, i, S = args
    WIN, WARM, NS, M = C["WIN"], C["WARM"], C["NS"], C["MARGIN"]
    L = len(S); keep = np.zeros(L, bool); keep[WARM:] = True
    out = {"corpus": corpus, "segment": i, "tau": {}}
    for tau in TAUS:
        B0 = float(np.quantile(S[:WIN], 1 - tau))
        Bc = fp.centered_B(S, WIN, tau); Bt = fp.trailing_B(S, WIN, tau)
        U = fp.U_past(S, NS, tau)
        arms = {"online": fp.online(S, B0, GAMMA, tau), "clamp": fp.clamp(S, U, B0, GAMMA, tau, M)}
        row = {}
        for a, b in arms.items():
            above = (b > Bt) & ~np.isnan(Bt) & keep
            rl = runs(above)
            row[a] = {"cal": fp.calib(S, b, Bc, WARM, WIN, tau),
                      "cal_trail": fp.calib(S, b, Bt, WARM, WIN, tau),
                      "rate": float((S > b)[keep].mean()),
                      "above_steps": int(above.sum()), "steps": int((keep & ~np.isnan(Bt)).sum()),
                      "runs": rl.tolist()}
        out["tau"][str(tau)] = row
    return out


def check(rows, ref_rows):
    ref = {(r["corpus"], r["segment"]): r for r in ref_rows}
    if len(ref) != len(rows): raise SystemExit("segment count differs from submitted run")
    bad, seen = {}, 0.0
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]; g = r["tau"]["0.1"]
        for a in ("online", "clamp"):
            for k, x, y in (("cal", g[a]["cal"], s["cal"][a]), ("cal_trail", g[a]["cal_trail"], s["cal_trail"][a]),
                            ("rate", [g[a]["rate"]], [s["rate"][a]])):
                for u, v in zip(x, y):
                    d = abs(u - v)
                    if d > FLOAT_TOL: bad[f"{a} {k}"] = max(bad.get(f"{a} {k}", 0.0), d)
                    else: seen = max(seen, d)
    return bad, seen


def aggregate(rows):
    res = {}
    for t in map(str, TAUS):
        tau = float(t); res[t] = {"step_up": round(GAMMA * (1 - tau), 6), "step_down": round(GAMMA * tau, 6),
                                  "ratio": round((1 - tau) / tau, 6)}
        for a in ("online", "clamp"):
            R = [r["tau"][t][a] for r in rows]
            cal = np.mean([x["cal"] for x in R], axis=0); calt = np.mean([x["cal_trail"] for x in R], axis=0)
            rl = np.concatenate([np.array(x["runs"], int) for x in R])
            res[t][a] = {"rate_dev": round(float(cal[0]), 4),
                         "meanmax_up_trailing": round(float(calt[1]), 4), "meanmax_up_centered": round(float(cal[1]), 4),
                         "mean_up_trailing": round(float(calt[2]), 5), "mean_up_centered": round(float(cal[2]), 5),
                         "realized_rate": round(float(np.mean([x["rate"] for x in R])), 4),
                         "share_above_trailing": round(sum(x["above_steps"] for x in R) / sum(x["steps"] for x in R), 4),
                         "excursions": int(rl.size),
                         "run_mean_steps": round(float(rl.mean()), 1) if rl.size else None,
                         "run_p95_steps": float(np.percentile(rl, 95)) if rl.size else None,
                         "run_max_steps": int(rl.max()) if rl.size else None}
    return res


def sha256(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    folder, weights, labels, ref_path, out_path = sys.argv[1:6]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    t0 = time.time()
    data = {c: fp.load_compact(c, folder, weights, labels) for c in ("highd", "ngsim", "waymo")}
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]]) for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    print(f"{len(jobs)} segments; taus {TAUS}; gamma {GAMMA}", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    bad, seen = check(rows, json.load(open(ref_path))["segments"])
    if bad:
        print("SELF-CHECK FAILED at tau=0.10:", bad); out_path = out_path.replace(".json", "_SELFCHECK_FAILED.json")
    else:
        print(f"SELF-CHECK PASSED: tau=0.10 reproduces the submitted run on all {len(rows)} segments "
              f"(largest float difference {seen:.2g}, tolerance {FLOAT_TOL:g})")
    res = aggregate(rows)
    manifest = {"taus": TAUS, "gamma": GAMMA, "config": C, "self_check": {"passed": not bad, "max_float_diff": seen},
                "pipeline_sha256": sha256(fp.__file__), "script_sha256": sha256(os.path.abspath(__file__)),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res}, open(out_path, "w"), indent=1)
    print(json.dumps(res, indent=1)); print(f"done in {time.time() - t0:.0f}s -> {out_path}")
    if bad: sys.exit(1)
