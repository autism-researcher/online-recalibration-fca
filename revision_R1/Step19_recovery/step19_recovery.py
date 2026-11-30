#!/usr/bin/env python3
"""RESS revision, Step 19 (Reviewer 2, Major comment 7; gamma-clamp interaction).

Question: does the clamp still matter when the online step size is small, and how does gamma
change the boundary's behaviour during and after a conflict?

For every fixed step size gamma (same grid as Step 1) and three arms
  fixed boundary (B = B0), unclamped online update, clamp (m = 0.02, N_s = 2500),
on all 547 segments at tau = 0.10, this script measures, on every multi-step danger
episode (TTC < 1.5 s and DRAC > 3.4 m/s^2 labels, steps after the warm-up):
  rise      = max(b[s..e]) - b[s]          boundary inflation during the conflict
  residual  = b[e] - b[s]                  inflation left when the conflict ends
  recovery  = first k >= 0 with b[e+k] <= b[s], in seconds (k / Hz); censored if the
              boundary does not return before the end of the segment
and, over all evaluated steps,
  realized intervention rate, share of steps with b above the trailing reference,
  mean length (seconds) of runs above the trailing reference.
b is the enforced boundary (B_eff for the clamp).

All metric definitions were fixed before any result was seen. Estimators, references,
episode extraction and data loading are imported unchanged from final_pipeline.py
(v1.3.0, SHA-256 4a48ba00...e05a).
Self-check: at gamma = 0.05 the rate deviation, under-protection (both references)
and realized rate of the online and clamp arms must equal the submitted final_causal.json.

Usage:
  python step19_recovery.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

GAMMAS = [0.002, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20]
REF_GAMMA = 0.05
LABELS = [("TTC<1.5s", "ttc", 1.5), ("DRAC>3.4", "drac", 3.4)]
EPS = 1e-12
FLOAT_TOL = 1e-12


def runs(mask):
    if not mask.any(): return np.empty(0, int)
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return np.flatnonzero(d == -1) - np.flatnonzero(d == 1)


def episode_stats(b, eps, hz):
    """Per multi-step episode: rise, residual, recovery seconds (np.inf if censored)."""
    rise, resid, rec = [], [], []
    L = len(b)
    for s, e in eps:
        if e <= s: continue
        base = b[s]
        rise.append(float(b[s:e + 1].max() - base))
        resid.append(float(b[e] - base))
        back = np.flatnonzero(b[e:] <= base + EPS)
        rec.append(float(back[0]) / hz if back.size else np.inf)
    return rise, resid, rec


def job(args):
    corpus, i, S, T_, D_, I_ = args
    tau, WIN, WARM, NS, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["MARGIN"]
    hz = C["HZ"][corpus]; L = len(S)
    keep = np.zeros(L, bool); keep[WARM:] = True
    B0 = float(np.quantile(S[:WIN], 1 - tau))
    Bc = fp.centered_B(S, WIN, tau); Bt = fp.trailing_B(S, WIN, tau)
    U = fp.U_past(S, NS, tau)
    eps = {}
    for name, var, th in LABELS:
        dg = (np.isfinite(T_) & (T_ < th)) if var == "ttc" else (D_ > th)
        eps[name] = fp.episodes(dg, I_, WARM)
    def measure(b, with_cal):
        above = (b > Bt) & ~np.isnan(Bt) & keep
        r = {"rate": float((S > b)[keep].mean()),
             "above_steps": int(above.sum()), "steps": int((keep & ~np.isnan(Bt)).sum()),
             "runs_s": (runs(above) / hz).tolist(), "ep": {}}
        if with_cal:
            r["cal"] = fp.calib(S, b, Bc, WARM, WIN, tau); r["cal_trail"] = fp.calib(S, b, Bt, WARM, WIN, tau)
        for name in eps:
            ri, re_, rc = episode_stats(b, eps[name], hz)
            r["ep"][name] = {"rise": ri, "resid": re_, "rec": [x if np.isfinite(x) else None for x in rc]}
        return r
    out = {"corpus": corpus, "segment": i, "fixed": measure(np.full(L, B0), False), "gamma": {}}
    for g in GAMMAS:
        out["gamma"][str(g)] = {"online": measure(fp.online(S, B0, g, tau), g == REF_GAMMA),
                                "clamp": measure(fp.clamp(S, U, B0, g, tau, M), g == REF_GAMMA)}
    return out


def check(rows, ref_rows):
    ref = {(r["corpus"], r["segment"]): r for r in ref_rows}
    if len(ref) != len(rows): raise SystemExit("segment count differs from submitted run")
    bad, seen = {}, 0.0
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]; g = r["gamma"][str(REF_GAMMA)]
        for a in ("online", "clamp"):
            for k, x, y in (("cal", g[a]["cal"], s["cal"][a]), ("cal_trail", g[a]["cal_trail"], s["cal_trail"][a]),
                            ("rate", [g[a]["rate"]], [s["rate"][a]])):
                for u, v in zip(x, y):
                    d = abs(u - v)
                    if d > FLOAT_TOL: bad[f"{a} {k}"] = max(bad.get(f"{a} {k}", 0.0), d)
                    else: seen = max(seen, d)
    return bad, seen


def summarize(R):
    """R: list of per-segment measure() dicts for one arm."""
    out = {"realized_rate": round(float(np.mean([x["rate"] for x in R])), 4),
           "share_above_trailing": round(sum(x["above_steps"] for x in R) / sum(x["steps"] for x in R), 4)}
    rl = np.concatenate([np.array(x["runs_s"], float) for x in R])
    out["run_above_mean_s"] = round(float(rl.mean()), 2) if rl.size else None
    out["run_above_p95_s"] = round(float(np.percentile(rl, 95)), 2) if rl.size else None
    for name, *_ in LABELS:
        ri = np.concatenate([np.array(x["ep"][name]["rise"], float) for x in R])
        rs = np.concatenate([np.array(x["ep"][name]["resid"], float) for x in R])
        rc = np.concatenate([np.array([np.inf if v is None else v for v in x["ep"][name]["rec"]], float) for x in R])
        n = int(ri.size)
        if n == 0: out[name] = {"episodes": 0}; continue
        out[name] = {"episodes": n,
                     "rise_mean": round(float(ri.mean()), 4), "rise_p90": round(float(np.percentile(ri, 90)), 4),
                     "rise_max": round(float(ri.max()), 4),
                     "share_rise_gt_0.05": round(float((ri > 0.05).mean()), 4),
                     "resid_mean": round(float(rs.mean()), 4),
                     "rec_median_s": float(np.median(rc)) if np.isfinite(np.median(rc)) else None,
                     "rec_p90_s": float(np.percentile(rc, 90)) if np.isfinite(np.percentile(rc, 90)) else None,
                     "rec_within_0s": round(float((rc == 0).mean()), 4),
                     "rec_within_5s": round(float((rc <= 5).mean()), 4),
                     "rec_within_30s": round(float((rc <= 30).mean()), 4),
                     "censored": round(float(np.isinf(rc).mean()), 4)}
    return out


def aggregate(rows):
    res = {"fixed": summarize([r["fixed"] for r in rows])}
    for g in map(str, GAMMAS):
        res[g] = {a: summarize([r["gamma"][g][a] for r in rows]) for a in ("online", "clamp")}
    return res


def sha256(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    folder, weights, labels, ref_path, out_path = sys.argv[1:6]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    t0 = time.time()
    data = {c: fp.load_compact(c, folder, weights, labels) for c in ("highd", "ngsim", "waymo")}
    SEG = C["SEG"]
    jobs = [(c, i, d["R"][i * SEG:(i + 1) * SEG], d["ttc"][i * SEG:(i + 1) * SEG],
             d["drac"][i * SEG:(i + 1) * SEG], d["tid"][i * SEG:(i + 1) * SEG])
            for c, d in data.items() for i in range(len(d["R"]) // SEG)]
    print(f"{len(jobs)} segments; gammas {GAMMAS}", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    bad, seen = check(rows, json.load(open(ref_path))["segments"])
    if bad:
        print("SELF-CHECK FAILED at gamma=0.05:", bad); out_path = out_path.replace(".json", "_SELFCHECK_FAILED.json")
    else:
        print(f"SELF-CHECK PASSED: gamma=0.05 reproduces the submitted run on all {len(rows)} segments "
              f"(largest float difference {seen:.2g}, tolerance {FLOAT_TOL:g})")
    res = aggregate(rows)
    manifest = {"gammas": GAMMAS, "labels": LABELS, "config": C, "self_check": {"passed": not bad, "max_float_diff": seen},
                "pipeline_sha256": sha256(fp.__file__), "script_sha256": sha256(os.path.abspath(__file__)),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res}, open(out_path, "w"), indent=1)
    print(json.dumps(res, indent=1)); print(f"done in {time.time() - t0:.0f}s -> {out_path}")
    if bad: sys.exit(1)
