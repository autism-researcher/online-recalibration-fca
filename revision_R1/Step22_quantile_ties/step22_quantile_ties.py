r"""Step 22 (Elicit M3): ties at the (1 - tau) quantile of the causal risk score.
For each corpus, 5,000 random windows of W = 600 (rate window, references) and N_s = 2,500 (slow window) steps from
the concatenated per-track score stream. Reports: share of score values that repeat; share of windows in which the
order-statistic quantile (Eq. 4, numpy method "inverted_cdf") occurs more than once; largest tied mass; and the
exceedance gap |mean(R > q) - tau| for that quantile and for NumPy's default linear interpolation (used by all
pipeline quantiles: B0, U_t, references).
Usage: python step22_quantile_ties.py ..\data\compact_causal step22_results.json
"""
import glob, json, os, sys
import numpy as np
src, out = sys.argv[1], sys.argv[2]
TAU = 0.10
rng = np.random.default_rng(0)
res = {"tau": TAU, "n_windows": 5000, "seed": 0}
for c in ("highd", "ngsim", "waymo"):
    R = np.concatenate([np.load(f)["R"] for f in sorted(glob.glob(os.path.join(src, c + "*.npz")))])
    _, cnt = np.unique(R, return_counts=True)
    r = {"n_scores": int(len(R)), "share_values_repeated": float(cnt[cnt > 1].sum() / len(R))}
    for W in (600, 2500):
        st = rng.integers(0, len(R) - W, 5000)
        tied, mass, g_ord, g_lin = 0, [], [], []
        for s in st:
            w = R[s:s + W]
            q = np.quantile(w, 1 - TAU, method="inverted_cdf"); m = int((w == q).sum())
            tied += m > 1; mass.append(m / W); g_ord.append(abs((w > q).mean() - TAU))
            ql = np.quantile(w, 1 - TAU); g_lin.append(abs((w > ql).mean() - TAU))
        r["W%d" % W] = {"share_windows_tied": tied / 5000, "max_tied_mass": float(max(mass)),
                        "gap_order_mean": float(np.mean(g_ord)), "gap_order_max": float(np.max(g_ord)),
                        "gap_linear_mean": float(np.mean(g_lin)), "gap_linear_max": float(np.max(g_lin))}
    res[c] = r
    print(c, json.dumps(r))
json.dump(res, open(out, "w"), indent=1)
