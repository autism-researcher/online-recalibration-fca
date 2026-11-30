#!/usr/bin/env python3
"""RESS revision, Step 16b (Reviewer 3, comment 9): SENSITIVITY of the change-point-gated baseline to
the CUSUM reference value k. Identical to step16_cusum_diagnosis.py except that k = K_SENS (fixed before
running, 26 Nov 2026: k = 0.25, which is below sqrt(tau/(1-tau)) = 0.333 at tau = 0.10, so both sides of the
CUSUM can fire). h = 6 and the refit rule are unchanged. Self-checks 1 and 2 apply unchanged
(self-check 2 compares with final_pipeline.cusum at k = 0.25); self-check 3 does not apply, because the
submitted run used k = 0.5 (Step 16 already verified that case).

Original Step 16 description follows.

why does the CUSUM change-point-gated
baseline not prevent transient under-protection?

Settings fixed before any result was seen (26 Nov 2026). Nothing in the baseline is changed:
the change-point-gated batch refit is final_pipeline.cusum (two-sided CUSUM on the standardized
rate error, h = 6, k = 0.5, refit to the (1 - tau)-quantile of the last W = 600 scores on alarm).

Reported (tau = 0.10, all 547 segments):
  A. Safety panel for the change-point-gated batch and the periodic batch (not in the submitted
     safety tables): realized rate, composite missed danger, and on the external TTC/DRAC panel
     step-missed, episodes missed, release rate, false-alarm rate. Reference arms: fixed, online
     (gamma = 0.05), clamp (m = 0.02), from the same run.
  B. CUSUM diagnostics:
     - alarms after warm-up per segment, split into upper (rate too high) and lower (rate too low);
     - the largest value the lower statistic ever reaches (structural check: with tau = 0.10 the
       standardized error of a non-exceedance is -sqrt(tau/(1-tau)) = -0.333 > -k, so the lower
       statistic cannot grow; this is measured, not assumed);
     - boundary change at each alarm (new - old), and the share of alarms that raise the boundary;
     - for multi-step TTC<1.5 s and DRAC>3.4 episodes: share with an alarm inside the episode, delay
       from episode onset to the first alarm, share of releases that follow an alarm inside the same
       episode (alarm at or after the first intervention and before the first released step; an alarm at
       step t changes the boundary from step t+1), and the
       boundary change over the episode, B[end] - B[start], for change-point batch and online.
Self-checks (the script stops on failure):
  1. fixed, online and clamp reproduce the submitted run (counts exact, floats within 1e-12);
  2. the logged CUSUM reproduces final_pipeline.cusum exactly (identical boundary series);
  3. the change-point batch calibration metrics (rate deviation, mean-max and mean under-protection,
     centered and trailing references) equal the submitted run.

Usage:
  python step16_cusum_diagnosis.py COMPACT_CAUSAL WEIGHTS_JSON COMPACT_LABELS FINAL_CAUSAL_JSON OUT_JSON [--workers N]
"""
import json, sys, time, hashlib, os, platform, math
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

FLOAT_TOL = 1e-12
K_SENS = 0.25
C["CUSUM_K"] = K_SENS
EP_SSMS = ["TTC<1.5s", "DRAC>3.4"]


def cusum_logged(R, B0, tau, win, h, k):
    """Identical to final_pipeline.cusum, plus a log of alarms and the running maxima of both statistics."""
    T = len(R); bb = np.empty(T); B = B0; sp = sm = 0.0; sd = math.sqrt(tau * (1 - tau))
    alarms = []; sp_max = sm_max = 0.0
    for t in range(T):
        bb[t] = B; e = ((1.0 if R[t] > B else 0.0) - tau) / sd
        sp = max(0, sp + e - k); sm = max(0, sm - e - k)
        sp_max = max(sp_max, sp); sm_max = max(sm_max, sm)
        if t >= win and (sp > h or sm > h):
            side = "upper" if sp > h else "lower"
            Bn = float(np.quantile(R[t - win:t], 1 - tau))
            alarms.append((t, side, B, Bn)); B = Bn; sp = sm = 0.0
    return bb, alarms, sp_max, sm_max


def rate_dev(act, start, win, tau):
    c = np.cumsum(np.insert(act.astype(float), 0, 0.)); rr = (c[win:] - c[:-win]) / win
    keep = np.zeros(len(act), bool); keep[start:] = True
    return float(np.abs(rr - tau)[keep[:len(rr)]].mean())


def job(args):
    corpus, i, S, T_, D_, I_, thr = args
    tau, WIN, WARM, NS, G, M = C["TAU"], C["WIN"], C["WARM"], C["NS"], C["GAMMA"], C["MARGIN"]
    hz = C["HZ"][corpus]; L = len(S)
    B0 = float(np.quantile(S[:WIN], 1 - tau)); U = fp.U_past(S, NS, tau)
    b = {"fixed": np.full(L, B0), "online": fp.online(S, B0, G, tau), "clamp": fp.clamp(S, U, B0, G, tau, M),
         "batch": fp.batch(S, B0, tau, WIN, C["BATCH_PERIOD"])}
    bcp, alarms, sp_max, sm_max = cusum_logged(S, B0, tau, WIN, C["CUSUM_H"], C["CUSUM_K"])
    same_cusum = bool(np.array_equal(bcp, fp.cusum(S, B0, tau, WIN, C["CUSUM_H"], C["CUSUM_K"])))
    b["cp_batch"] = bcp
    Bc = fp.centered_B(S, WIN, tau); Bt = fp.trailing_B(S, WIN, tau)
    acts = {a: S > v for a, v in b.items()}
    keep = np.zeros(L, bool); keep[WARM:] = True
    comp = (S > thr) & keep
    out = {"corpus": corpus, "segment": i, "same_cusum": same_cusum, "arms": {},
           "cp_cal": fp.calib(S, bcp, Bc, WARM, WIN, tau), "cp_cal_trail": fp.calib(S, bcp, Bt, WARM, WIN, tau)}
    ssm = {}
    for name, var, th in C["SSMS"]:
        dg = (np.isfinite(T_) & (T_ < th)) if var == "ttc" else (D_ > th)
        ssm[name] = (dg, fp.episodes(dg, I_, WARM))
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
    # CUSUM diagnostics
    post = [x for x in alarms if x[0] >= WARM]
    diag = {"alarms_upper": sum(1 for x in post if x[1] == "upper"),
            "alarms_lower": sum(1 for x in post if x[1] == "lower"),
            "sp_max": sp_max, "sm_max": sm_max,
            "dB": [round(x[3] - x[2], 6) for x in post], "ep": {}}
    at = np.array([x[0] for x in alarms], dtype=np.int64)
    act = acts["cp_batch"]
    for name in EP_SSMS:
        dg, eps = ssm[name]
        d = {"multi": 0, "with_alarm": 0, "alarm_delay_s": [], "released": 0, "released_after_alarm": 0,
             "dB_cp": [], "dB_online": []}
        for s, e in eps:
            if e <= s: continue
            d["multi"] += 1
            inside = at[(at >= s) & (at <= e)] if at.size else at
            if inside.size:
                d["with_alarm"] += 1; d["alarm_delay_s"].append(round((int(inside[0]) - s) / hz, 3))
            d["dB_cp"].append(round(float(bcp[e] - bcp[s]), 6))
            d["dB_online"].append(round(float(b["online"][e] - b["online"][s]), 6))
            a = act[s:e + 1]; f = np.flatnonzero(a)
            if f.size and (~a[f[0]:]).any():
                d["released"] += 1
                t_rel = s + f[0] + int(np.flatnonzero(~a[f[0]:])[0])
                # an alarm at step t sets the boundary from step t+1 on, so an alarm can cause the release at
                # t_rel only if it occurred at or after the first intervention and before t_rel
                if inside.size and ((inside >= s + f[0]) & (inside < t_rel)).any():
                    d["released_after_alarm"] += 1
        diag["ep"][name] = d
    out["diag"] = diag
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
        if not r["same_cusum"]:
            e = diff.setdefault("logged CUSUM differs from final_pipeline.cusum", [0, 0.0]); e[0] += 1
    return len(rows), diff, seen[0]


def med(v):
    return None if not v else float(np.median(v))


def aggregate(rows):
    res = {"arms": {}}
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
                                "false_alarm": round(fa[0] / fa[1], 3),
                                "counts": {k: tot(k) for k in ("steps", "n", "multi", "missed", "released")}}
        res["arms"][a] = ent
    D = [r["diag"] for r in rows]
    dB = [x for d in D for x in d["dB"]]
    au = sum(d["alarms_upper"] for d in D); al = sum(d["alarms_lower"] for d in D)
    res["cusum"] = {"segments": len(D), "alarms_upper": au, "alarms_lower": al,
                    "alarms_per_segment_median": med([d["alarms_upper"] + d["alarms_lower"] for d in D]),
                    "sm_max_overall": max(d["sm_max"] for d in D), "sp_max_overall": max(d["sp_max"] for d in D),
                    "dB_median": med(dB), "dB_share_positive": round(sum(1 for x in dB if x > 0) / len(dB), 3) if dB else None,
                    "ep": {}}
    for name in EP_SSMS:
        E = [d["ep"][name] for d in D]
        tot = lambda k: sum(e[k] for e in E)
        dl = [x for e in E for x in e["alarm_delay_s"]]
        dcp = [x for e in E for x in e["dB_cp"]]; don = [x for e in E for x in e["dB_online"]]
        res["cusum"]["ep"][name] = {
            "multi": tot("multi"), "with_alarm": tot("with_alarm"),
            "share_with_alarm": round(tot("with_alarm") / tot("multi"), 3),
            "alarm_delay_s_median": med(dl), "alarm_delay_s_p90": None if not dl else float(np.quantile(dl, 0.9)),
            "released": tot("released"), "released_after_alarm": tot("released_after_alarm"),
            "share_releases_after_alarm": round(tot("released_after_alarm") / tot("released"), 3) if tot("released") else None,
            "dB_episode_cp_median": med(dcp), "dB_episode_online_median": med(don),
            "dB_episode_cp_share_positive": round(sum(1 for x in dcp if x > 0) / len(dcp), 3) if dcp else None}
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
    print(f"{len(jobs)} segments; CUSUM h={C['CUSUM_H']} k={C['CUSUM_K']}", flush=True)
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
    print(f"SELF-CHECK PASSED (k = {K_SENS}): fixed/online/clamp reproduce the submitted run "
          f"on all {n} segments (counts exact; largest float difference {maxf:.2g}); logged CUSUM = final_pipeline.cusum at k = {K_SENS}")
    res = aggregate(rows)
    manifest = {"k_sensitivity": K_SENS, "config": C, "composite_threshold": thr, "pipeline_sha256": sha256(fp.__file__),
                "script_sha256": sha256(os.path.abspath(__file__)), "weights_sha256": sha256(weights),
                "reference_sha256": sha256(ref_path),
                "inputs": {os.path.relpath(p, os.path.dirname(os.path.normpath(folder))): sha256(p)
                           for d in data.values() for p in d["files"]},
                "self_check": {"passed": True, "segments": n, "max_float_diff": maxf, "float_tol": FLOAT_TOL},
                "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows}, open(out_path, "w"))
    print(json.dumps(res, indent=1))
    print(f"done in {time.time() - t0:.0f}s -> {out_path}")
