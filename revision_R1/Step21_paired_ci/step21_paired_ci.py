"""Step 21 (Elicit M4): paired bootstrap CI of the clamp-vs-online reduction in mean-max under-protection.
Input: ../Step01_gamma_sweep/step01_results.json (per-segment results; gamma = 0.05 is the submitted run).
Per segment, cal_trail / cal = [rate deviation, max under-protection, mean under-protection] (trailing / centered).
Percentile bootstrap over segments, 2,000 resamples, numpy default_rng(0); corpus-stratified version as a check.
Usage: python step21_paired_ci.py ../Step01_gamma_sweep/step01_results.json step21_results.json
"""
import json, sys
import numpy as np
src, out = sys.argv[1], sys.argv[2]
S = json.load(open(src))["segments"]
corp = np.array([s["corpus"] for s in S])
res = {"source": src, "n_segments": len(S), "n_boot": 2000, "seed": 0}
rng = np.random.default_rng(0)
idx = rng.integers(0, len(S), (2000, len(S)))
for ref, key in (("trailing", "cal_trail"), ("centered", "cal")):
    on = np.array([s["gamma"]["0.05"]["online"][key][1] for s in S])
    cl = np.array([s["gamma"]["0.05"]["clamp"][key][1] for s in S])
    d = on - cl
    ci = lambda x: [float(v) for v in np.percentile(x[idx].mean(1), [2.5, 97.5])]
    strat = []
    for b in range(2000):
        r = np.random.default_rng(1000 + b)
        ii = np.concatenate([r.choice(np.where(corp == c)[0], (corp == c).sum()) for c in ("highd", "ngsim", "waymo")])
        strat.append(d[ii].mean())
    res[ref] = {"online_mean": float(on.mean()), "online_ci": ci(on), "clamp_mean": float(cl.mean()), "clamp_ci": ci(cl),
                "diff_mean": float(d.mean()), "diff_ci": ci(d), "diff_ci_corpus_stratified": [float(v) for v in np.percentile(strat, [2.5, 97.5])],
                "segments_clamp_lower": int((cl < on).sum())}
json.dump(res, open(out, "w"), indent=1)
for ref in ("trailing", "centered"):
    r = res[ref]
    print(ref, "online %.3f %s clamp %.3f %s diff %.3f %s strat %s clamp lower in %d/%d" % (
        r["online_mean"], np.round(r["online_ci"], 3), r["clamp_mean"], np.round(r["clamp_ci"], 3), r["diff_mean"],
        np.round(r["diff_ci"], 3), np.round(r["diff_ci_corpus_stratified"], 3), r["segments_clamp_lower"], len(S)))
