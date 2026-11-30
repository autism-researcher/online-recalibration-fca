#!/usr/bin/env python3
"""RESS revision, Step 2b (Reviewer 2, Major comment 5): rate-coupled variants
of the Step 2 hold and hysteresis baselines.

Difference from Step 2: the boundary update learns from the ENFORCED (held /
hysteresis) decision instead of the raw exceedance,
    B_{t+1} = clip_[0,1]( B_t + gamma * (I_t - tau) ),  I_t = enforced decision,
so the realized intervention rate is driven toward tau = 0.10, exactly as the
paper's clamp is driven by its enforced decision.

Settings are those fixed for Step 2 (26 Nov 2026), unchanged:
  hold      H = 0.5, 1.0, 2.0 s  (steps = round(H * hz); a raw trigger R > B_t
            starts or extends the hold)
  hysteresis delta = 0.02, 0.05, 0.10 (on when R > B_t; once on, off only when
            R < B_t - delta)
  gamma = 0.05, tau = 0.10; state never carries across a change of vehicle track.

Self-checks (the script stops on failure):
  1. fixed, online and clamp reproduce the submitted run (counts exact, floats
     within 1e-12);
  2. H = 0 and delta = 0 reproduce the unclamped online update exactly
     (boundary and decisions).

Metrics and everything else are imported unchanged from final_pipeline.py
v1.3.0 and from step02_hold_hysteresis.py (Step 2).

Usage:
  python step02b_rate_coupled.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C
import step02_hold_hysteresis as s2

HOLDS_S, DELTAS = s2.HOLDS_S, s2.DELTAS


def hold_coupled(R, B0, g, tau, tid, k):
    L = len(R); b = np.empty(L); act = np.zeros(L, bool); B = B0; last = -1
    for t in range(L):
        b[t] = B
        if R[t] > B: last = t
        on = last >= 0 and tid[last] == tid[t] and t - last <= k
        act[t] = on
        B = min(1., max(0., B + g * ((1. if on else 0.) - tau)))
    return b, act


def hyst_coupled(R, B0, g, tau, tid, delta):
    L = len(R); b = np.empty(L); act = np.zeros(L, bool); B = B0; on = False
    for t in range(L):
        b[t] = B
        if t > 0 and tid[t] != tid[t - 1]: on = False
        on = (not (R[t] < B - delta)) if on else (R[t] > B)
        act[t] = on
        B = min(1., max(0., B + g * ((1. if on else 0.) - tau)))
    return b, act


def job(args):
    corpus, i, S, T_, D_, I_, thr = args
    tau, WIN, WARM, NS, G, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["GAMMA"], C["MARGIN"]
    hz = C["HZ"][corpus]; L = len(S)
    B0 = float(np.quantile(S[:WIN], 1 - tau)); U = fp.U_past(S, NS, tau)
    b_online = fp.online(S, B0, G, tau)
    acts = {"fixed": S > np.full(L, B0), "online": S > b_online, "clamp": S > fp.clamp(S, U, B0, G, tau, M)}
    b0h, a0h = hold_coupled(S, B0, G, tau, I_, 0); b0y, a0y = hyst_coupled(S, B0, G, tau, I_, 0.0)
    acts["hold_0"], acts["hyst_0"] = a0h, a0y
    for h in HOLDS_S: acts[f"hold_{h}"] = hold_coupled(S, B0, G, tau, I_, int(round(h * hz)))[1]
    for d in DELTAS:  acts[f"hyst_{d}"] = hyst_coupled(S, B0, G, tau, I_, d)[1]
    keep = np.zeros(L, bool); keep[WARM:] = True
    comp = (S > thr) & keep
    ssm = {}
    for name, var, th in C["SSMS"]:
        dg = (np.isfinite(T_) & (T_ < th)) if var == "ttc" else (D_ > th)
        ssm[name] = (dg, fp.episodes(dg, I_, WARM))
    out = {"corpus": corpus, "segment": i, "arms": {}}
    for a, act in acts.items():
        r = {"rate": float(act[keep].mean()), "rate_dev": s2.rate_dev(act, WARM, WIN, tau),
             "comp": [int((comp & ~act).sum()), int(comp.sum()), int((~comp & act & keep).sum()), int((~comp & keep).sum())],
             "ssm": {}}
        for name, (dg, eps) in ssm.items():
            e = fp.ep_counts(act, eps, I_, hz); e.pop("delays")
            e["step_missed"] = int((dg & keep & ~act).sum()); e["steps"] = int((dg & keep).sum())
            e["false_alarm"] = [int((~dg & keep & act).sum()), int((~dg & keep).sum())]
            r["ssm"][name] = e
        out["arms"][a] = r
    out["same_as_online"] = {"hold_0": bool(np.array_equal(a0h, acts["online"]) and np.array_equal(b0h, b_online)),
                             "hyst_0": bool(np.array_equal(a0y, acts["online"]) and np.array_equal(b0y, b_online))}
    return out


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
    if thr != ref["manifest"]["composite_threshold"]: raise SystemExit("composite threshold differs")
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]], d["ttc"][i * C["SEG"]:(i + 1) * C["SEG"]],
             d["drac"][i * C["SEG"]:(i + 1) * C["SEG"]], d["tid"][i * C["SEG"]:(i + 1) * C["SEG"]], thr)
            for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    print(f"{len(jobs)} segments; rate-coupled holds {HOLDS_S} s; deltas {DELTAS}", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    n, diff, maxf = s2.check(rows, ref["segments"])
    if diff:
        print("SELF-CHECK FAILED:")
        for k, (cnt, mx) in sorted(diff.items()): print(f"  {k}: {cnt} segments, max |diff| {mx:.3g}")
        raise SystemExit(1)
    print(f"SELF-CHECK PASSED: fixed/online/clamp reproduce the submitted run on all {n} segments "
          f"(counts exact; largest float difference {maxf:.2g}); H=0 and delta=0 equal the online update")
    res = s2.aggregate(rows)
    manifest = {"holds_s": HOLDS_S, "deltas": DELTAS, "feedback": "enforced decision", "config": C,
                "composite_threshold": thr, "pipeline_sha256": sha256(fp.__file__),
                "step02_sha256": sha256(s2.__file__), "script_sha256": sha256(os.path.abspath(__file__)),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "inputs": {os.path.relpath(p, os.path.dirname(os.path.normpath(folder))): sha256(p)
                           for d in data.values() for p in d["files"]},
                "self_check": {"passed": True, "segments": n, "max_float_diff": maxf, "float_tol": s2.FLOAT_TOL},
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows}, open(out_path, "w"))
    print(json.dumps(res, indent=1))
    print(f"done in {time.time() - t0:.0f}s -> {out_path}")
