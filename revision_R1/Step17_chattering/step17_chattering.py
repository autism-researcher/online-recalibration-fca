#!/usr/bin/env python3
"""RESS revision, Step 17 (Reviewer 3, comment 6): chattering of the binary intervention signal I_t.

Settings fixed before any result was seen (26 Nov 2026). Arms (tau = 0.10, all 547 segments):
fixed boundary, online (gamma = 0.05), online (gamma = 0.002), clamp (m = 0.02, gamma = 0.05),
change-point batch (CUSUM h = 6, k = 0.5 as submitted, and k = 0.25 as in Step 16b).
Measured after warm-up, never across a change of vehicle track:
  - switches per minute: number of changes of I_t (on->off or off->on) per minute of data;
  - on-runs: number, median length (s), share shorter than 0.5 s ("blips");
  - in multi-step TTC<1.5 s and DRAC>3.4 episodes: switches per episode (mean), share of episodes with an
    off->on->off->on pattern after the first intervention (i.e. at least one re-engagement).
Self-check (the script stops on failure): fixed, online and clamp reproduce the submitted realized rate and
TTC/DRAC episode counts (n, missed, multi, released) exactly.

Usage:
  python step17_chattering.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

EP_SSMS = ["TTC<1.5s", "DRAC>3.4"]


def runs_on(act, tid, keep):
    """lengths (steps) of maximal on-runs within one track, inside keep"""
    a = act & keep
    L = len(a); out = []; t = 0
    while t < L:
        if a[t]:
            s = t
            while t + 1 < L and a[t + 1] and tid[t + 1] == tid[s]: t += 1
            out.append(t - s + 1)
        t += 1
    return out


def switches(act, tid, keep):
    ch = (act[1:] != act[:-1]) & (tid[1:] == tid[:-1]) & keep[1:] & keep[:-1]
    return int(ch.sum())


def job(args):
    corpus, i, S, T_, D_, I_ = args
    tau, WIN, WARM, NS, G, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["GAMMA"], C["MARGIN"]
    hz = C["HZ"][corpus]; L = len(S)
    B0 = float(np.quantile(S[:WIN], 1 - tau)); U = fp.U_past(S, NS, tau)
    b = {"fixed": np.full(L, B0), "online": fp.online(S, B0, G, tau), "online_g0.002": fp.online(S, B0, 0.002, tau),
         "clamp": fp.clamp(S, U, B0, G, tau, M),
         "cp_batch_k0.5": fp.cusum(S, B0, tau, WIN, C["CUSUM_H"], 0.5),
         "cp_batch_k0.25": fp.cusum(S, B0, tau, WIN, C["CUSUM_H"], 0.25)}
    keep = np.zeros(L, bool); keep[WARM:] = True
    minutes = keep.sum() / hz / 60.0
    eps = {}
    for name, var, th in C["SSMS"]:
        dg = (np.isfinite(T_) & (T_ < th)) if var == "ttc" else (D_ > th)
        eps[name] = fp.episodes(dg, I_, WARM)
    out = {"corpus": corpus, "segment": i, "minutes": minutes, "arms": {}}
    for a, bb in b.items():
        act = S > bb
        rl = runs_on(act, I_, keep)
        r = {"rate": float(act[keep].mean()), "switches": switches(act, I_, keep),
             "on_runs": len(rl), "on_run_median_s": float(np.median(rl)) / hz if rl else None,
             "blips": int(sum(1 for x in rl if x / hz < 0.5)),
             "on_run_hist_s": np.histogram(np.array(rl, dtype=float) / hz, bins=[0, 0.25, 0.5, 1, 2, 5, 1e9])[0].tolist(),
             "ep": {}}
        for name in EP_SSMS:
            e = fp.ep_counts(act, eps[name], I_, hz); e.pop("delays")
            sw = []; reeng = 0; multi = 0
            for s0, e0 in eps[name]:
                if e0 <= s0: continue
                multi += 1; seg = act[s0:e0 + 1]
                k = int((seg[1:] != seg[:-1]).sum()); sw.append(k)
                f = np.flatnonzero(seg)
                if f.size:
                    tail = seg[f[0]:]; off = np.flatnonzero(~tail)
                    if off.size and tail[off[0]:].any(): reeng += 1
            e.update(switch_sum=int(sum(sw)), multi_eps=multi, reengaged=reeng)
            r["ep"][name] = e
        out["arms"][a] = r
    out["hz"] = hz
    return out


def check(rows, ref_rows):
    ref = {(r["corpus"], r["segment"]): r for r in ref_rows}
    if len(ref) != len(rows): raise SystemExit(f"segment count {len(rows)} != submitted {len(ref)}")
    bad = {}
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]
        for a in ("fixed", "online", "clamp"):
            x = r["arms"][a]
            if abs(x["rate"] - s["rate"][a]) > 1e-12: bad[f"{a} rate"] = bad.get(f"{a} rate", 0) + 1
            for name in EP_SSMS:
                for k in ("n", "missed", "multi", "released"):
                    if x["ep"][name][k] != s["ssm"][name][a][k]:
                        bad[f"{a} {name} {k}"] = bad.get(f"{a} {name} {k}", 0) + 1
    return bad


def aggregate(rows):
    res = {}
    mins = sum(r["minutes"] for r in rows)
    for a in rows[0]["arms"]:
        R = [r["arms"][a] for r in rows]
        hist = np.sum([x["on_run_hist_s"] for x in R], axis=0).tolist()
        runs = sum(x["on_runs"] for x in R)
        ent = {"realized_rate": round(float(np.mean([x["rate"] for x in R])), 3),
               "switches_per_min": round(sum(x["switches"] for x in R) / mins, 2),
               "on_runs": runs, "on_run_median_s_median_over_segments": float(np.median([x["on_run_median_s"] for x in R if x["on_run_median_s"] is not None])),
               "share_on_runs_below_0.5s": round(sum(x["blips"] for x in R) / runs, 3) if runs else None,
               "on_run_hist_s_bins": "[0,0.25) [0.25,0.5) [0.5,1) [1,2) [2,5) [5,inf)", "on_run_hist": hist, "ep": {}}
        for name in EP_SSMS:
            tot = lambda k: sum(x["ep"][name][k] for x in R)
            ent["ep"][name] = {"multi": tot("multi_eps"), "switches_per_episode": round(tot("switch_sum") / tot("multi_eps"), 2),
                               "share_reengaged": round(tot("reengaged") / tot("multi_eps"), 3),
                               "released": round(tot("released") / tot("multi"), 3)}
        res[a] = ent
    res["minutes_total"] = round(mins, 1)
    return res


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    folder, weights, labels, ref_path, out_path = sys.argv[1:6]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    t0 = time.time()
    data = {c: fp.load_compact(c, folder, weights, labels) for c in ("highd", "ngsim", "waymo")}
    ref = json.load(open(ref_path))
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]], d["ttc"][i * C["SEG"]:(i + 1) * C["SEG"]],
             d["drac"][i * C["SEG"]:(i + 1) * C["SEG"]], d["tid"][i * C["SEG"]:(i + 1) * C["SEG"]])
            for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    print(f"{len(jobs)} segments", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    bad = check(rows, ref["segments"])
    if bad:
        print("SELF-CHECK FAILED:", bad); raise SystemExit(1)
    print(f"SELF-CHECK PASSED: fixed/online/clamp reproduce the submitted rates and TTC/DRAC episode counts on all {len(rows)} segments")
    res = aggregate(rows)
    manifest = {"config": C, "pipeline_sha256": sha256(fp.__file__), "script_sha256": sha256(os.path.abspath(__file__)),
                "weights_sha256": sha256(weights), "reference_sha256": sha256(ref_path),
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows}, open(out_path, "w"))
    print(json.dumps(res, indent=1))
    print(f"done in {time.time() - t0:.0f}s -> {out_path}")
