#!/usr/bin/env python3
"""RESS revision, Step 2 (Reviewer 2, Major comment 5): latching-type baselines
against mid-conflict release.

Baselines (settings fixed before any result was seen, 26 Nov 2026):
  A  minimum hold (off-delay): the unclamped online update (gamma = 0.05) runs
     unchanged; once it intervenes, the intervention is held for at least H
     seconds after the last raw trigger.          H = 0.5, 1.0, 2.0 s
  B  hysteresis release: switch on when R > B_t (as now); once on, switch off
     only when R < B_t - delta.                   delta = 0.02, 0.05, 0.10
Shared rules:
  * The boundary update B_t is exactly the paper's (final_pipeline.online) and
    learns from raw exceedances R > B_t; hold / hysteresis act only on the
    output decision.
  * Hold and hysteresis state never carries across a change of vehicle track
    (a new track starts with the layer off).
  * H is converted to steps at each corpus's native rate (25 Hz HighD, 10 Hz
    NGSIM/Waymo): steps = round(H * hz).

Reported per arm (tau = 0.10, all 547 segments): realized intervention rate,
rate deviation of the realized decisions (W = 600 window, as in the paper),
composite missed danger and false alarms, and on the external TTC/DRAC panel:
step-missed, episodes missed, release rate (released / multi-step episodes),
false-alarm rate. Reference arms from the same run: fixed boundary, unclamped
online update, clamp (m = 0.02).

Self-checks (the script stops on failure):
  1. fixed, online and clamp reproduce the submitted run (counts exact,
     floats within 1e-12);
  2. H = 0 and delta = 0 give decisions identical to the unclamped update.

All estimators, metrics and protocol are imported unchanged from
final_pipeline.py v1.3.0 (SHA-256 4a48ba00...e05a).

Usage:
  python step02_hold_hysteresis.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

HOLDS_S = [0.5, 1.0, 2.0]
DELTAS = [0.02, 0.05, 0.10]
FLOAT_TOL = 1e-12


def hold(raw, tid, k):
    """act[t] = True if a raw trigger occurred at some s in [t-k, t] on the same track."""
    if k <= 0: return raw.copy()
    L = len(raw); idx = np.arange(L)
    last = np.where(raw, idx, -1)
    last = np.maximum.accumulate(last)                      # index of last trigger at or before t
    ok = last >= 0
    same = np.zeros(L, bool); same[ok] = tid[last[ok]] == tid[ok]
    return ok & same & (idx - last <= k)


def hysteresis(R, b, tid, delta):
    """On when R > b; once on, off only when R < b - delta; off at each new track."""
    L = len(R); act = np.zeros(L, bool); on = False
    for t in range(L):
        if t > 0 and tid[t] != tid[t - 1]: on = False
        if on: on = not (R[t] < b[t] - delta)
        else:  on = R[t] > b[t]
        act[t] = on
    return act


def rate_dev(act, start, win, tau):
    c = np.cumsum(np.insert(act.astype(float), 0, 0.)); rr = (c[win:] - c[:-win]) / win
    keep = np.zeros(len(act), bool); keep[start:] = True
    return float(np.abs(rr - tau)[keep[:len(rr)]].mean())


def job(args):
    corpus, i, S, T_, D_, I_, thr = args
    tau, WIN, WARM, NS, G, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["GAMMA"], C["MARGIN"]
    hz = C["HZ"][corpus]; L = len(S)
    B0 = float(np.quantile(S[:WIN], 1 - tau)); U = fp.U_past(S, NS, tau)
    b_fixed, b_online, b_clamp = np.full(L, B0), fp.online(S, B0, G, tau), fp.clamp(S, U, B0, G, tau, M)
    raw = S > b_online
    acts = {"fixed": S > b_fixed, "online": raw, "clamp": S > b_clamp,
            "hold_0": hold(raw, I_, 0), "hyst_0": hysteresis(S, b_online, I_, 0.0)}
    for h in HOLDS_S: acts[f"hold_{h}"] = hold(raw, I_, int(round(h * hz)))
    for d in DELTAS:  acts[f"hyst_{d}"] = hysteresis(S, b_online, I_, d)
    keep = np.zeros(L, bool); keep[WARM:] = True
    comp = (S > thr) & keep
    ssm = {}
    for name, var, th in C["SSMS"]:
        dg = (np.isfinite(T_) & (T_ < th)) if var == "ttc" else (D_ > th)
        ssm[name] = (dg, fp.episodes(dg, I_, WARM))
    out = {"corpus": corpus, "segment": i, "arms": {}}
    for a, act in acts.items():
        r = {"rate": float(act[keep].mean()), "rate_dev": rate_dev(act, WARM, WIN, tau),
             "comp": [int((comp & ~act).sum()), int(comp.sum()), int((~comp & act & keep).sum()), int((~comp & keep).sum())],
             "ssm": {}}
        for name, (dg, eps) in ssm.items():
            e = fp.ep_counts(act, eps, I_, hz); e.pop("delays")
            e["step_missed"] = int((dg & keep & ~act).sum()); e["steps"] = int((dg & keep).sum())
            e["false_alarm"] = [int((~dg & keep & act).sum()), int((~dg & keep).sum())]
            r["ssm"][name] = e
        out["arms"][a] = r
    out["same_as_online"] = {a: bool(np.array_equal(acts[a], raw)) for a in ("hold_0", "hyst_0")}
    return out


def check(rows, ref_rows):
    ref = {(r["corpus"], r["segment"]): r for r in ref_rows}
    if len(ref) != len(rows): raise SystemExit(f"segment count {len(rows)} != submitted {len(ref)}")
    diff, seen = {}, [0.0]
    def cmp(k, u, v):
        d = abs(u - v); exact = isinstance(u, int) and isinstance(v, int)
        if (exact and d) or (not exact and d > FLOAT_TOL):
            e = diff.setdefault(k, [0, 0.0]); e[0] += 1; e[1] = max(e[1], d)
        elif d: seen[0] = max(seen[0], d)
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]
        for a in ("fixed", "online", "clamp"):
            x = r["arms"][a]
            cmp(f"{a} realized rate", x["rate"], s["rate"][a])
            for j in range(4): cmp(f"{a} composite[{j}]", x["comp"][j], s["comp"][a][j])
            for name, *_ in C["SSMS"]:
                for k in ("n", "missed", "multi", "released", "step_missed"):
                    cmp(f"{a} {name} {k}", x["ssm"][name][k], s["ssm"][name][a][k])
                for j in range(2):
                    cmp(f"{a} {name} false_alarm[{j}]", x["ssm"][name]["false_alarm"][j], s["ssm"][name][a]["false_alarm"][j])
        for a, same in r["same_as_online"].items():
            if not same: e = diff.setdefault(f"{a} decisions differ from online", [0, 0.0]); e[0] += 1
    return len(rows), diff, seen[0]


def aggregate(rows):
    res = {}
    for a in rows[0]["arms"]:
        R = [r["arms"][a] for r in rows]
        tot_c = lambda j: sum(x["comp"][j] for x in R)
        ent = {"realized_rate": round(float(np.mean([x["rate"] for x in R])), 3),
               "rate_dev": round(float(np.mean([x["rate_dev"] for x in R])), 4),
               "composite_missed": round(tot_c(0) / tot_c(1), 3),
               "composite_false_alarm": round(tot_c(2) / tot_c(3), 3), "ssm": {}}
        for name, *_ in C["SSMS"]:
            tot = lambda k: sum(x["ssm"][name][k] for x in R)
            fa = [sum(x["ssm"][name]["false_alarm"][j] for x in R) for j in range(2)]
            ent["ssm"][name] = {"step_missed": round(tot("step_missed") / tot("steps"), 3),
                                "episodes_missed": round(tot("missed") / tot("n"), 4),
                                "released": round(tot("released") / tot("multi"), 3),
                                "full_coverage": round(tot("full") / tot("n"), 3),
                                "false_alarm": round(fa[0] / fa[1], 3),
                                "counts": {k: tot(k) for k in ("steps", "n", "multi", "missed", "released", "full")}}
        res[a] = ent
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
    if thr != ref["manifest"]["composite_threshold"]: raise SystemExit("composite threshold differs")
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]], d["ttc"][i * C["SEG"]:(i + 1) * C["SEG"]],
             d["drac"][i * C["SEG"]:(i + 1) * C["SEG"]], d["tid"][i * C["SEG"]:(i + 1) * C["SEG"]], thr)
            for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    print(f"{len(jobs)} segments; holds {HOLDS_S} s; deltas {DELTAS}", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    n, diff, maxf = check(rows, ref["segments"])
    if diff:
        print("SELF-CHECK FAILED:")
        for k, (cnt, mx) in sorted(diff.items()): print(f"  {k}: {cnt} segments, max |diff| {mx:.3g}")
        raise SystemExit(1)
    print(f"SELF-CHECK PASSED: fixed/online/clamp reproduce the submitted run on all {n} segments "
          f"(counts exact; largest float difference {maxf:.2g}); H=0 and delta=0 equal the online update")
    res = aggregate(rows)
    manifest = {"holds_s": HOLDS_S, "deltas": DELTAS, "config": C, "composite_threshold": thr,
                "pipeline_sha256": sha256(fp.__file__), "script_sha256": sha256(os.path.abspath(__file__)),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "inputs": {os.path.relpath(p, os.path.dirname(os.path.normpath(folder))): sha256(p)
                           for d in data.values() for p in d["files"]},
                "self_check": {"passed": True, "segments": n, "max_float_diff": maxf, "float_tol": FLOAT_TOL},
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows}, open(out_path, "w"))
    print(json.dumps(res, indent=1))
    print(f"done in {time.time() - t0:.0f}s -> {out_path}")
