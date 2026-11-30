#!/usr/bin/env python3
"""RESS revision, Step 6 (Reviewer 3, comment 8): does the unnormalized weight
sum (0.94) interact with the clip_[0,1] operator of the boundary update?

R(x_t) = sum_i w_i f_i(x_t) with f_i in [0,1] and sum_i w_i = 0.94, so R lies in
[0, 0.94], whereas the boundary is clipped to [0, 1]. A boundary in (0.94, 1]
can never be exceeded (no intervention possible), and the upper clip at 1 would
only bind after such a stretch. This script measures, on all 547 segments,
how often that happens.

For the unclamped online update and the clamp (m = 0.02), gamma in
{0.002, 0.05, 0.20} (the ends and centre of the Step 1 grid), it reports:
  * the largest risk score observed in the data (per corpus);
  * steps (after warm-up) at which the boundary B_t is >= 0.94, >= the
    segment's own maximum score, == 1 (upper clip binding) or == 0 (lower
    clip binding); for the clamp both the fast boundary B_t and the enforced
    boundary min(B_t, U_t + m) are reported;
  * the largest boundary value reached.

Self-check (stops on failure): at gamma = 0.05 the realized intervention
rates of online and clamp equal the submitted run per segment within 1e-12.
Estimators imported unchanged from final_pipeline.py v1.3.0.

Usage:
  python step06_clip_check.py COMPACT_CAUSAL WEIGHTS_JSON FINAL_CAUSAL_JSON OUT_DIR [--workers N]
"""
import json, sys, os, time, hashlib, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

GAMMAS = [0.002, 0.05, 0.20]
CAP = 0.94


def clamp_fast(R, U, B0, g, tau, m):
    """final_pipeline.clamp, additionally returning the fast boundary B_t."""
    L = len(R); eff = np.empty(L); fast = np.empty(L); B = B0
    for t in range(L):
        fast[t] = B; c = min(B, U[t] + m); eff[t] = c
        B = min(1., max(0., B + g * ((1. if R[t] > c else 0.) - tau)))
    return eff, fast


def stats(b, S, keep):
    v = b[keep]; smax = float(S.max())
    return {"ge_cap": int((v >= CAP).sum()), "ge_segmax": int((v >= smax).sum()),
            "eq_1": int((v == 1.0).sum()), "eq_0": int((v == 0.0).sum()), "max": float(v.max()), "n": int(v.size)}


def job(args):
    corpus, i, S = args
    tau, WIN, WARM, NS, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["MARGIN"]
    L = len(S); keep = np.zeros(L, bool); keep[WARM:] = True
    B0 = float(np.quantile(S[:WIN], 1 - tau)); U = fp.U_past(S, NS, tau)
    out = {"corpus": corpus, "segment": i, "smax": float(S.max()), "gamma": {}}
    for g in GAMMAS:
        on = fp.online(S, B0, g, tau); eff, fast = clamp_fast(S, U, B0, g, tau, M)
        assert np.array_equal(eff, fp.clamp(S, U, B0, g, tau, M))
        out["gamma"][str(g)] = {"online": stats(on, S, keep), "clamp_fast": stats(fast, S, keep),
                                "clamp_enforced": stats(eff, S, keep),
                                "rate_online": float((S > on)[keep].mean()), "rate_clamp": float((S > eff)[keep].mean())}
    return out


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    folder, weights, ref_path, out_dir = sys.argv[1:5]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    t0 = time.time(); os.makedirs(out_dir, exist_ok=True)
    w = json.load(open(weights, encoding="utf-8-sig"))
    data = {c: fp.load_compact(c, folder, weights) for c in ("highd", "ngsim", "waymo")}
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]]) for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    with Pool(workers) as pool:
        rows = list(pool.imap(job, jobs, chunksize=4))
    ref = {(r["corpus"], r["segment"]): r for r in json.load(open(ref_path))["segments"]}
    worst = 0.0
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]
        for a, k in (("online", "rate_online"), ("clamp", "rate_clamp")):
            worst = max(worst, abs(r["gamma"]["0.05"][k] - s["rate"][a]))
    if worst > 1e-12: raise SystemExit(f"SELF-CHECK FAILED: realized rates differ by up to {worst:.3g}")
    print(f"SELF-CHECK PASSED: gamma=0.05 realized rates equal the submitted run on all {len(rows)} segments "
          f"(largest difference {worst:.2g})")
    res = {"weights_sum": round(float(sum(w["weights"].values() if isinstance(w["weights"], dict) else w["weights"])), 6),
           "max_score": {c: float(d["R"][:(len(d["R"]) // C["SEG"]) * C["SEG"]].max()) for c, d in data.items()},
           "min_score": {c: float(d["R"][:(len(d["R"]) // C["SEG"]) * C["SEG"]].min()) for c, d in data.items()}, "gamma": {}}
    for g in map(str, GAMMAS):
        res["gamma"][g] = {}
        for a in ("online", "clamp_fast", "clamp_enforced"):
            X = [r["gamma"][g][a] for r in rows]; n = sum(x["n"] for x in X)
            res["gamma"][g][a] = {"steps": n, **{k: sum(x[k] for x in X) for k in ("ge_cap", "ge_segmax", "eq_1", "eq_0")},
                                  "segments_reaching_cap": sum(x["ge_cap"] > 0 for x in X), "max_boundary": max(x["max"] for x in X)}
    manifest = {"script_sha256": sha256(os.path.abspath(__file__)), "pipeline_sha256": sha256(fp.__file__),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "self_check": {"passed": True, "max_diff": worst}, "python": platform.python_version(),
                "numpy": np.__version__, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows}, open(os.path.join(out_dir, "step06_results.json"), "w"))
    L = ["# Step 6 (R3-8): weight sum 0.94 versus clip_[0,1]", "",
         f"Sum of frozen weights: {res['weights_sum']}. Observed risk score range per corpus: " +
         "; ".join(f"{c} [{res['min_score'][c]:.3f}, {res['max_score'][c]:.3f}]" for c in res["max_score"]), "",
         "Steps after warm-up (all 547 segments) at which the boundary is at or above 0.94, at or above the segment's maximum score, "
         "exactly 1 (upper clip binding) or exactly 0 (lower clip binding):", "",
         "| gamma | boundary | steps | >= 0.94 | >= segment max score | = 1 | = 0 | segments reaching 0.94 | largest value |",
         "|---|---|---|---|---|---|---|---|---|"]
    lab = {"online": "online (unclamped)", "clamp_fast": "clamp: fast B_t", "clamp_enforced": "clamp: enforced min(B_t, U_t+m)"}
    for g, e in res["gamma"].items():
        for a, x in e.items():
            L.append(f"| {g} | {lab[a]} | {x['steps']:,} | {x['ge_cap']:,} | {x['ge_segmax']:,} | {x['eq_1']:,} | {x['eq_0']:,} | "
                     f"{x['segments_reaching_cap']} | {x['max_boundary']:.3f} |")
    open(os.path.join(out_dir, "step06_summary.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
