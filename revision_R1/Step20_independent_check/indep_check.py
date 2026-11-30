#!/usr/bin/env python3
"""Independent re-implementation (does NOT import final_pipeline.py) of the main naturalistic results,
written from the paper's text (Sections 3 and 5, Appendix D), to confirm the frozen result files.

Different code paths on purpose:
  * slow quantile U_t: incremental sorted list (bisect) with explicit linear interpolation,
    instead of numpy.quantile on sliding windows;
  * references: explicit loops over 10-step blocks;
  * rate deviation: computed both on the paper's reading (trailing window ending at t, t >= warm-up)
    and on the pipeline's forward-window alignment, so any alignment effect is visible;
  * episodes / releases / composite counts: written from the definitions.
"""
import sys, glob, os, json, math, bisect
import numpy as np
from multiprocessing import Pool

D = sys.argv[1]; W_JSON = sys.argv[2]; OUT = sys.argv[3]
TAU, SEG, WARM, WIN, NS, M = 0.10, 15000, 1500, 600, 2500, 0.02
HZ = {"highd": 25.0, "ngsim": 10.0, "waymo": 10.0}


def lin_q(sorted_a, q):
    n = len(sorted_a); h = (n - 1) * q; lo = int(math.floor(h)); hi = min(lo + 1, n - 1)
    return sorted_a[lo] + (h - lo) * (sorted_a[hi] - sorted_a[lo])


def slow_U(R):
    """U[t] = (1-tau) quantile of R[max(0,t-NS) : t] (strictly past); first 50 scores for t < 50."""
    T = len(R); U = np.empty(T); s = []
    first = lin_q(sorted(R[:50].tolist()), 1 - TAU)
    for t in range(T):
        if t < 50:
            U[t] = first
        else:
            U[t] = lin_q(s, 1 - TAU)
        bisect.insort(s, R[t])
        if len(s) > NS:
            s.pop(bisect.bisect_left(s, R[t - NS]))
        if t + 1 < 50:
            pass
    return U


def run_online(R, B0, g):
    b = np.empty(len(R)); B = B0
    for t, r in enumerate(R):
        b[t] = B; I = 1.0 if r > B else 0.0
        B = min(1.0, max(0.0, B + g * (I - TAU)))
    return b


def run_clamp(R, U, B0, g, m):
    b = np.empty(len(R)); B = B0
    for t, r in enumerate(R):
        e = min(B, U[t] + m); b[t] = e; I = 1.0 if r > e else 0.0
        B = min(1.0, max(0.0, B + g * (I - TAU)))
    return b


def reference(R, kind):
    """Quantile of the W scores ending at t (trailing) or centered on t, recomputed every 10 steps."""
    T = len(R); ref = np.full(T, np.nan)
    if kind == "trail":
        for t in range(WIN - 1, T, 10):
            q = np.quantile(R[t - WIN + 1:t + 1], 1 - TAU)
            ref[t:min(t + 10, T)] = q
    else:
        h = WIN // 2
        for i in range(0, T - WIN + 1, 10):
            q = np.quantile(R[i:i + WIN], 1 - TAU)
            ref[h + i:min(h + i + 10, h + T - WIN + 1)] = q
    return ref


def up(b, ref):
    d = (b - ref)[WARM:]; d = d[~np.isnan(d)]; d = np.clip(d, 0, None)
    return float(d.max()), float(d.mean())


def ratedev(act):
    a = act.astype(float); c = np.concatenate([[0.0], np.cumsum(a)])
    trail = [(c[t + 1] - c[t + 1 - WIN]) / WIN for t in range(WARM, len(a))]          # window ending at t
    fwd = [(c[t + WIN] - c[t]) / WIN for t in range(WARM, len(a) - WIN + 1)]          # window starting at t
    return float(np.mean(np.abs(np.array(trail) - TAU))), float(np.mean(np.abs(np.array(fwd) - TAU)))


def episodes(danger, tid):
    eps = []; t = WARM; T = len(danger)
    while t < T:
        if danger[t]:
            s = t
            while t + 1 < T and danger[t + 1] and tid[t + 1] == tid[s]: t += 1
            eps.append((s, t))
        t += 1
    return eps


def ep_stats(act, eps):
    n = len(eps); missed = sum(1 for s, e in eps if not act[s:e + 1].any())
    multi = rel = 0
    for s, e in eps:
        if e > s:
            multi += 1; a = act[s:e + 1]; f = np.flatnonzero(a)
            if f.size and (~a[f[0]:]).any(): rel += 1
    return n, missed, multi, rel


def job(args):
    c, i, R, ttc, drac, tid, thr = args
    B0 = float(np.quantile(R[:WIN], 1 - TAU))
    U = slow_U(R)
    b = {"fixed": np.full(len(R), B0), "online": run_online(R, B0, 0.05),
         "online_g0.002": run_online(R, B0, 0.002), "clamp": run_clamp(R, U, B0, 0.05, M)}
    rt, rc = reference(R, "trail"), reference(R, "cent")
    keep = np.zeros(len(R), bool); keep[WARM:] = True
    comp = (R > thr) & keep
    out = {"corpus": c, "seg": i, "arms": {}}
    dang = {"TTC<1.5s": np.isfinite(ttc) & (ttc < 1.5), "DRAC>3.4": drac > 3.4}
    eps = {k: episodes(v, tid) for k, v in dang.items()}
    for a, bb in b.items():
        act = R > bb
        o = {"up_trail": up(bb, rt), "up_cent": up(bb, rc), "ratedev": ratedev(act),
             "rate": float(act[keep].mean()),
             "comp": [int((comp & ~act).sum()), int(comp.sum()), int((~comp & act & keep).sum()), int((~comp & keep).sum())]}
        for k in dang:
            o[k] = ep_stats(act, eps[k])
            o[k + "_steps"] = [int((dang[k] & keep & ~act).sum()), int((dang[k] & keep).sum())]
        out["arms"][a] = o
    return out


def load(corpus):
    w = json.load(open(W_JSON)); hb = w["bounds"]["headway"]
    P = [np.load(p) for p in sorted(glob.glob(f"{D}/compact_causal/{corpus}_part*.npz"))]
    L = [np.load(p) for p in sorted(glob.glob(f"{D}/compact/{corpus}_part*.npz"))]
    R = np.concatenate([p["R"] for p in P]); tid = np.concatenate([p["tid"] for p in P]).astype(np.int64)
    assert np.array_equal(tid, np.concatenate([p["tid"] for p in L]).astype(np.int64))
    ttc = np.concatenate([p["ttc"] for p in L]); hw = np.concatenate([p["hw"] for p in L])
    gap = np.clip(hb["max"] - (hb["max"] - hb["min"]) * hw, hb["min"], hb["max"])     # headway feature -> metres
    drac = np.zeros(len(R))
    for k in range(len(R)):
        T_ = ttc[k]
        if not np.isfinite(T_) or gap[k] <= 0.1: continue
        vc = 1e3 if T_ <= 0.05 else gap[k] / T_                                       # closing speed
        drac[k] = vc * vc / (2.0 * gap[k])
    return R, ttc, drac, tid


if __name__ == "__main__":
    data = {c: load(c) for c in ("highd", "ngsim", "waymo")}
    post = np.concatenate([d[0][i * SEG + WARM:(i + 1) * SEG] for d in data.values() for i in range(len(d[0]) // SEG)])
    thr = float(np.quantile(post, 0.98)); print("composite threshold", thr, flush=True)
    jobs = [(c, i, d[0][i * SEG:(i + 1) * SEG], d[1][i * SEG:(i + 1) * SEG], d[2][i * SEG:(i + 1) * SEG],
             d[3][i * SEG:(i + 1) * SEG], thr) for c, d in data.items() for i in range(len(d[0]) // SEG)]
    print(len(jobs), "segments", flush=True)
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 2) as p:
        rows = []
        for k, r in enumerate(p.imap(job, jobs, chunksize=2)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(k + 1, flush=True)
    json.dump({"threshold": thr, "rows": rows}, open(OUT, "w"))
    print("done")
