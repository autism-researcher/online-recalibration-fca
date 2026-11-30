#!/usr/bin/env python3
"""RESS revision, Step 3 (Reviewer 2, minor comment 3): add the proposed clamp
to Table 2 (rate deviation across target rates and per corpus) and to Fig. 3.

Computes, for every segment and tau in {0.05, 0.10, 0.15, 0.20}, the rate
deviation and realized intervention rate of the clamp (m = 0.02, N_s = 2500,
gamma = 0.05), next to the four arms already in Table 2 (fixed, periodic batch,
change-point-gated batch, unclamped online). Estimators and metrics are imported
unchanged from final_pipeline.py v1.3.0. B0 for each tau is the (1-tau)-quantile
of the segment's first 600 scores, exactly as in the submitted tau sweep.

Self-checks (the script stops on failure):
  1. fixed / batch / change-point batch / online rate deviations at all four
     tau equal the submitted tau sweep (final_causal.json) within 1e-12;
  2. at tau = 0.10 the clamp's rate deviation equals the submitted value per
     segment within 1e-12;
  3. at tau = 0.05 and 0.15 the clamp's segment-averaged rate deviation and
     realized rate equal the submitted trade-off sweep (tradeoff_sweep.json)
     within 1e-12.

Then redraws Fig. 3 with the clamp added (panels A, B and C), from the
submitted per-segment values (final_causal.json) only.

Usage:
  python step03_clamp_rate_table.py COMPACT_CAUSAL WEIGHTS_JSON FINAL_CAUSAL_JSON TRADEOFF_JSON OUT_DIR [--workers N]
"""
import json, sys, time, hashlib, os, platform
import numpy as np
from multiprocessing import Pool
import final_pipeline as fp
from final_pipeline import C

TAUS = C["TAUS"]          # [0.05, 0.10, 0.15, 0.20], as in the submitted Table 2
FLOAT_TOL = 1e-12
ARMS = ("fixed", "batch", "cp_batch", "online", "clamp")
LABEL = {"fixed": "fixed boundary", "batch": "periodic batch", "cp_batch": "change-point batch",
         "online": "online (unclamped)", "clamp": "online + clamp (proposed)"}


def job(args):
    corpus, i, S = args
    WIN, WARM, NS, G, M = C["WIN"], C["WARM"], C["NS"], C["GAMMA"], C["MARGIN"]
    L = len(S); keep = np.zeros(L, bool); keep[WARM:] = True
    out = {"corpus": corpus, "segment": i, "tau": {}}
    for tt in TAUS:
        b0 = float(np.quantile(S[:WIN], 1 - tt)); Bc = fp.centered_B(S, WIN, tt)
        b = {"fixed": np.full(L, b0), "batch": fp.batch(S, b0, tt, WIN, C["BATCH_PERIOD"]),
             "cp_batch": fp.cusum(S, b0, tt, WIN, C["CUSUM_H"], C["CUSUM_K"]),
             "online": fp.online(S, b0, G, tt), "clamp": fp.clamp(S, fp.U_past(S, NS, tt), b0, G, tt, M)}
        out["tau"][str(tt)] = {a: {"rate_dev": fp.calib(S, v, Bc, WARM, WIN, tt)[0],
                                   "rate": float((S > v)[keep].mean())} for a, v in b.items()}
    return out


def check(rows, ref_rows, trade):
    ref = {(r["corpus"], r["segment"]): r for r in ref_rows}
    if len(ref) != len(rows): raise SystemExit("segment count differs from the submitted run")
    worst, bad = 0.0, []
    for r in rows:
        s = ref[(r["corpus"], r["segment"])]
        for tt in TAUS:
            for a in ("fixed", "batch", "cp_batch", "online"):
                d = abs(r["tau"][str(tt)][a]["rate_dev"] - s["tau_sweep"][str(tt)][a]); worst = max(worst, d)
                if d > FLOAT_TOL: bad.append(f"{a} tau={tt} {r['corpus']}#{r['segment']}")
        d = abs(r["tau"]["0.1"]["clamp"]["rate_dev"] - s["cal"]["clamp"][0]); worst = max(worst, d)
        if d > FLOAT_TOL: bad.append(f"clamp tau=0.1 {r['corpus']}#{r['segment']}")
    for tt in (0.05, 0.10, 0.15):
        t = trade["summary"][f"tau{tt}|clamp_m{C['MARGIN']}_ns{C['NS']}"]
        for k, kk in (("rate_dev", "rate_dev"), ("rate", "rate")):
            d = abs(np.mean([r["tau"][str(tt)]["clamp"][k] for r in rows]) - t[kk]); worst = max(worst, d)
            if d > FLOAT_TOL: bad.append(f"clamp tau={tt} mean {k} vs trade-off sweep")
    return bad, worst


def table(rows):
    res = {"tau": {}, "corpus_tau0.10": {}}
    for tt in TAUS:
        res["tau"][str(tt)] = {a: {"rate_dev": round(float(np.mean([r["tau"][str(tt)][a]["rate_dev"] for r in rows])), 4),
                                   "realized_rate": round(float(np.mean([r["tau"][str(tt)][a]["rate"] for r in rows])), 3)}
                               for a in ARMS}
    for c in ("highd", "ngsim", "waymo"):
        R = [r for r in rows if r["corpus"] == c]
        res["corpus_tau0.10"][c] = {"segments": len(R), **{a: {
            "rate_dev": round(float(np.mean([r["tau"]["0.1"][a]["rate_dev"] for r in R])), 4),
            "realized_rate": round(float(np.mean([r["tau"]["0.1"][a]["rate"] for r in R])), 3)} for a in ARMS}}
    return res


def fig3(ref_rows, out):
    """Fig. 3 of the submitted paper (make_figures.fig_rate) with the clamp added.
    Same data source (final_causal.json per-segment cal[...][0]), styles and scales."""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    GOLD, GOLD_E = "#FFE08A", "#B8860B"; BLUE, BLUE_E = "#9DC3E6", "#2E75B6"; GREY, GREY_E = "#D9D9D9", "#7F7F7F"
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "legend.fontsize": 8, "savefig.dpi": 300})
    rows = ref_rows
    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.4))
    data = [[r["cal"][a][0] for r in rows] for a in ("fixed", "batch", "online", "clamp")]
    bp = ax[0].boxplot(data, whis=(5, 95), showfliers=False, patch_artist=True, widths=0.55)
    for p, (fc, ec, h) in zip(bp["boxes"], [(GREY, GREY_E, ""), ("white", GREY_E, ".."), (GOLD, GOLD_E, "//"), (BLUE, BLUE_E, "")]):
        p.set(facecolor=fc, edgecolor=ec, hatch=h)
    for med in bp["medians"]: med.set(color="black", lw=1.5)
    ax[0].set_xticks([1, 2, 3, 4], ["fixed", "batch", "online\n(unclamped)", "online +\nclamp"])
    ax[0].set_yscale("log"); ax[0].set_ylabel("per-segment rate deviation (log scale)")
    ax[0].set_title("(A) Rate deviation per segment")
    x = np.array([r["cal"]["fixed"][0] for r in rows])
    y_on = np.array([r["cal"]["online"][0] for r in rows]); y_cl = np.array([r["cal"]["clamp"][0] for r in rows])
    ax[1].scatter(x, y_cl, s=10, color=BLUE, edgecolor=BLUE_E, lw=0.5, label="online + clamp")
    ax[1].scatter(x, y_on, s=10, color=GOLD, edgecolor=GOLD_E, lw=0.5, label="online (unclamped)")
    lo = min(x.min(), y_on.min(), y_cl.min()) * 0.5; hi = max(x.max(), y_on.max(), y_cl.max()) * 1.5
    ax[1].plot([lo, hi], [lo, hi], "--", color="grey"); ax[1].set_xlim(lo, hi); ax[1].set_ylim(lo, hi)
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].set_xlabel("fixed-boundary deviation (log scale)"); ax[1].set_ylabel("adaptive deviation (log scale)")
    ax[1].legend(frameon=False, loc="upper left")
    nb_on, nb_cl = int((y_on < x).sum()), int((y_cl < x).sum())
    ax[1].set_title(f"(B) Below fixed: online {nb_on}/{len(x)}, clamp {nb_cl}/{len(x)}")
    cs = ["highd", "ngsim", "waymo"]; xx = np.arange(3); w = 0.27
    m = lambda a: [np.mean([r["cal"][a][0] for r in rows if r["corpus"] == c]) for c in cs]
    ax[2].bar(xx - w, m("fixed"), w, color=GREY, edgecolor=GREY_E, label="fixed")
    ax[2].bar(xx, m("online"), w, color=GOLD, edgecolor=GOLD_E, hatch="//", label="online (unclamped)")
    ax[2].bar(xx + w, m("clamp"), w, color=BLUE, edgecolor=BLUE_E, label="online + clamp")
    ax[2].set_xticks(xx, ["HighD", "NGSIM", "Waymo"]); ax[2].set_yscale("log")
    ax[2].set_ylabel("mean rate deviation (log scale)"); ax[2].legend(frameon=False, fontsize=7)
    ax[2].set_title("(C) Mean rate deviation per corpus")
    fig.tight_layout(); fig.savefig(out, bbox_inches="tight"); plt.close(fig)
    return {"below_fixed_online": nb_on, "below_fixed_clamp": nb_cl, "segments": len(x)}


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    folder, weights, ref_path, trade_path, out_dir = sys.argv[1:6]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    t0 = time.time(); os.makedirs(out_dir, exist_ok=True)
    data = {c: fp.load_compact(c, folder, weights) for c in ("highd", "ngsim", "waymo")}
    jobs = [(c, i, d["R"][i * C["SEG"]:(i + 1) * C["SEG"]]) for c, d in data.items() for i in range(len(d["R"]) // C["SEG"])]
    print(f"{len(jobs)} segments; taus {TAUS}", flush=True)
    with Pool(workers) as pool:
        rows = []
        for k, r in enumerate(pool.imap(job, jobs, chunksize=4)):
            rows.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
    ref = json.load(open(ref_path)); trade = json.load(open(trade_path))
    bad, worst = check(rows, ref["segments"], trade)
    if bad:
        print(f"SELF-CHECK FAILED: {len(bad)} values beyond {FLOAT_TOL:g} (largest {worst:.3g}); first: {bad[:5]}")
        raise SystemExit(1)
    print(f"SELF-CHECK PASSED: tau sweep, clamp at tau=0.10 and trade-off sweep reproduced "
          f"(largest float difference {worst:.2g}, tolerance {FLOAT_TOL:g})")
    res = table(rows)
    figinfo = fig3(ref["segments"], os.path.join(out_dir, "Paper4_RealData_Results_BW_with_clamp.png"))
    manifest = {"taus": TAUS, "config": C, "pipeline_sha256": sha256(fp.__file__),
                "script_sha256": sha256(os.path.abspath(__file__)), "weights_sha256": sha256(weights),
                "reference_sha256": sha256(ref_path), "tradeoff_sha256": sha256(trade_path),
                "inputs": {os.path.basename(p): sha256(p) for d in data.values() for p in d["files"]},
                "self_check": {"passed": True, "max_float_diff": worst, "float_tol": FLOAT_TOL},
                "fig3": figinfo, "python": platform.python_version(), "numpy": np.__version__,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "runtime_s": round(time.time() - t0)}
    json.dump({"manifest": manifest, "results": res, "segments": rows},
              open(os.path.join(out_dir, "step03_results.json"), "w"))
    L = ["# Step 3 (R2-m3): Table 2 with the clamp added (m = 0.02, N_s = 2500, gamma = 0.05), all 547 segments", "",
         "Rate deviation (mean over segments); realized intervention rate in brackets.", "",
         "| tau | " + " | ".join(LABEL[a] for a in ARMS) + " |", "|---|" + "---|" * len(ARMS)]
    for tt in TAUS:
        e = res["tau"][str(tt)]
        L.append(f"| {tt} | " + " | ".join(f"{e[a]['rate_dev']:.4f} ({e[a]['realized_rate']:.3f})" for a in ARMS) + " |")
    L += ["", "Per corpus at tau = 0.10:", "", "| corpus | segments | " + " | ".join(LABEL[a] for a in ARMS) + " |",
          "|---|---|" + "---|" * len(ARMS)]
    for c, e in res["corpus_tau0.10"].items():
        L.append(f"| {c} | {e['segments']} | " + " | ".join(f"{e[a]['rate_dev']:.4f} ({e[a]['realized_rate']:.3f})" for a in ARMS) + " |")
    L += ["", f"Fig. 3 panel B: online below fixed on {figinfo['below_fixed_online']}/{figinfo['segments']} segments, "
          f"clamp below fixed on {figinfo['below_fixed_clamp']}/{figinfo['segments']}."]
    open(os.path.join(out_dir, "step03_summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"done in {time.time() - t0:.0f}s -> {out_dir}")
