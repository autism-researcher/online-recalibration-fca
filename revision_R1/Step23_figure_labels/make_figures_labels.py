#!/usr/bin/env python3
"""RESS revision, Step 23 (final, v1.4.1): Figures 2, 3 and S1 with one name per method and the highD label.

    python make_figures_labels.py FINAL_CAUSAL_JSON OUT_DIR

Same data, curves, colours and scales as the figures in v2.9:
  Fig. 2  (Paper4_TimeSeries.png)            from make_figures.fig_timeseries (pipeline v1.3.0)
  Fig. 3  (Paper4_RealData_Results_BW.png)   from step03_clamp_rate_table.fig3 (Step 3)
  Fig. S1 (Paper4_Ablations.png)             from make_figures.fig_ablation (pipeline v1.3.0)
Changes only:
  - method names as in the text (Section 5.3): "fixed boundary", "periodic batch",
    "online ACI" (unclamped update), "clamp (proposed)";
  - Fig. 2: one shared key above both panels (was a key inside each panel, crossed by data).
No quantity is computed here except averages over segments, as in the originals.
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

GOLD, GOLD_E = "#FFE08A", "#B8860B"
BLUE, BLUE_E = "#9DC3E6", "#2E75B6"
GREY, GREY_E = "#D9D9D9", "#7F7F7F"
GREEN, GREEN_E = "#A9D18E", "#548235"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
                     "legend.fontsize": 8, "savefig.dpi": 300})
N_FIX, N_BATCH, N_ON, N_CL = "fixed boundary", "periodic batch", "online ACI", "clamp (proposed)"


def seg_mean(rows, key, arm, idx=None):
    v = [r[key][arm] if idx is None else r[key][arm][idx] for r in rows]
    return float(np.mean(v))


def fig_timeseries(ts, cfg, out):
    t = np.array(ts["t"]); f = lambda k: np.array([np.nan if v is None else v for v in ts[k]], float)
    fig, ax = plt.subplots(2, 1, figsize=(5.6, 5.4), sharex=True)
    ax[0].axvspan(0, cfg["WARM"], color="0.93")
    ax[0].plot(t, f("B_online"), color=GOLD_E, lw=0.8)
    ax[0].plot(t, f("B_clamp"), color=BLUE_E, lw=0.8)
    ax[0].plot(t, f("B_B_trail"), color="black", lw=1.4)
    ax[0].plot(t, f("B_B_star"), color="black", lw=0.9, ls=":")
    ax[0].plot(t, f("B_fixed"), "--", color="grey", lw=1.2)
    top = np.nanmax([np.nanmax(f(k)) for k in ("B_online", "B_clamp", "B_B_star", "B_B_trail", "B_fixed")])
    ax[0].set_ylim(None, top + 0.03)
    ax[0].set_ylabel("boundary")
    ax[0].set_title(f"(A) Boundaries on highD segment {ts['segment']}")
    ax[1].axvspan(0, cfg["WARM"], color="0.93")
    ax[1].plot(t, f("rate_fixed"), "--", color="grey", lw=1.2)
    ax[1].plot(t, f("rate_clamp"), color=BLUE_E, lw=0.9)
    ax[1].plot(t, f("rate_online"), color=GOLD_E, lw=0.9)
    ax[1].axhline(cfg["TAU"], ls=":", color="black", lw=1)
    rtop = np.nanmax([np.nanmax(f(k)) for k in ("rate_fixed", "rate_clamp", "rate_online")])
    ax[1].set_ylim(0, rtop * 1.12); ax[1].set_ylabel("realized rate"); ax[1].set_xlabel("time step")
    ax[1].set_title("(B) Realized intervention rate")
    fig.tight_layout(rect=(0, 0, 1, 0.885))
    H = [Line2D([], [], color="grey", ls="--", lw=1.2), Line2D([], [], color=GOLD_E, lw=1.2),
         Line2D([], [], color=BLUE_E, lw=1.2), Line2D([], [], color="black", lw=1.4),
         Line2D([], [], color="black", lw=0.9, ls=":"), Line2D([], [], color="black", lw=1.0, ls=":"),
         Line2D([], [], color="0.90", lw=7)]
    L = [N_FIX, N_ON, N_CL, r"matching $B_t^\star$, trailing (A)", r"matching $B_t^\star$, centered (A)",
         r"target $\tau=0.10$ (B)", "warm-up, not evaluated"]
    fig.legend(H, L, ncol=3, loc="lower left", bbox_to_anchor=(ax[0].get_position().x0, 0.895),
               frameon=False, fontsize=7.5, columnspacing=1.2, handlelength=2.2, borderaxespad=0)
    fig.savefig(out, bbox_inches="tight"); plt.close(fig)


def fig3(rows, out):
    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.4))
    data = [[r["cal"][a][0] for r in rows] for a in ("fixed", "batch", "online", "clamp")]
    bp = ax[0].boxplot(data, whis=(5, 95), showfliers=False, patch_artist=True, widths=0.55)
    for p, (fc, ec, h) in zip(bp["boxes"], [(GREY, GREY_E, ""), ("white", GREY_E, ".."), (GOLD, GOLD_E, "//"), (BLUE, BLUE_E, "")]):
        p.set(facecolor=fc, edgecolor=ec, hatch=h)
    for med in bp["medians"]: med.set(color="black", lw=1.5)
    ax[0].set_xticks([1, 2, 3, 4], ["fixed\nboundary", "periodic\nbatch", "online\nACI", "clamp\n(proposed)"])
    ax[0].set_yscale("log"); ax[0].set_ylabel("per-segment rate deviation (log scale)")
    ax[0].set_title("(A) Rate deviation per segment")
    x = np.array([r["cal"]["fixed"][0] for r in rows])
    y_on = np.array([r["cal"]["online"][0] for r in rows]); y_cl = np.array([r["cal"]["clamp"][0] for r in rows])
    ax[1].scatter(x, y_cl, s=10, color=BLUE, edgecolor=BLUE_E, lw=0.5, label=N_CL)
    ax[1].scatter(x, y_on, s=10, color=GOLD, edgecolor=GOLD_E, lw=0.5, label=N_ON)
    lo = min(x.min(), y_on.min(), y_cl.min()) * 0.5; hi = max(x.max(), y_on.max(), y_cl.max()) * 1.5
    ax[1].plot([lo, hi], [lo, hi], "--", color="grey"); ax[1].set_xlim(lo, hi); ax[1].set_ylim(lo, hi)
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].set_xlabel("fixed-boundary deviation (log scale)"); ax[1].set_ylabel("adaptive deviation (log scale)")
    ax[1].legend(frameon=False, loc="upper left")
    nb_on, nb_cl = int((y_on < x).sum()), int((y_cl < x).sum())
    ax[1].set_title(f"(B) Below fixed: online ACI {nb_on}/{len(x)}, clamp {nb_cl}/{len(x)}")
    cs = ["highd", "ngsim", "waymo"]; xx = np.arange(3); w = 0.27
    m = lambda a: [np.mean([r["cal"][a][0] for r in rows if r["corpus"] == c]) for c in cs]
    ax[2].bar(xx - w, m("fixed"), w, color=GREY, edgecolor=GREY_E, label=N_FIX)
    ax[2].bar(xx, m("online"), w, color=GOLD, edgecolor=GOLD_E, hatch="//", label=N_ON)
    ax[2].bar(xx + w, m("clamp"), w, color=BLUE, edgecolor=BLUE_E, label=N_CL)
    ax[2].set_xticks(xx, ["highD", "NGSIM", "Waymo"]); ax[2].set_yscale("log")
    ax[2].set_ylim(top=0.8)
    ax[2].set_ylabel("mean rate deviation (log scale)"); ax[2].legend(frameon=False, fontsize=7, loc="upper right")
    ax[2].set_title("(C) Mean rate deviation per corpus")
    fig.tight_layout(); fig.savefig(out, bbox_inches="tight"); plt.close(fig)
    return {"below_fixed_online": nb_on, "below_fixed_clamp": nb_cl, "segments": len(x)}


def fig_ablation(rows, cfg, out):
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
    g = cfg["GAMMAS"]; yg = [np.mean([r["abl_gamma"][str(v)] for r in rows]) for v in g]
    ax[0].plot(g, yg, "-o", color=BLUE_E, mfc=BLUE); ax[0].set_yscale("log")
    bt = seg_mean(rows, "cal", "batch", 0)
    ax[0].axhline(bt, ls=":", color="grey"); ax[0].text(g[-1], bt * 0.8, f"periodic batch ({bt:.3f})",
                                                         ha="right", va="top", color="grey", fontsize=8)
    ax[0].set_xlabel(r"step size $\gamma$"); ax[0].set_ylabel("rate deviation (log scale)")
    ax[0].set_title(r"(A) Step size: online ACI")
    w = cfg["WINS"]; yw = [np.mean([r["abl_win"][str(v)] for r in rows]) for v in w]
    ax[1].plot(w, yw, "-s", color=GREEN_E, mfc=GREEN); ax[1].set_yscale("log")
    ax[1].set_xlabel("rate window $W$ (steps)"); ax[1].set_ylabel("rate deviation (log scale)")
    ax[1].set_title("(B) Rate window: online ACI")
    ns = cfg["NSS"]; yn = [np.mean([r["abl_ns_trail"][str(v)][1] for r in rows]) for v in ns]
    yc = [np.mean([r["abl_ns"][str(v)][1] for r in rows]) for v in ns]
    ax[2].plot(ns, yn, "-^", color=BLUE_E, mfc=BLUE, label="trailing reference")
    ax[2].plot(ns, yc, "--^", color=BLUE, mfc="white", alpha=0.6, label="centered reference")
    ax[2].legend(frameon=False, fontsize=7, loc="lower right")
    ax[2].set_ylim(0, max(0.2, max(yn + yc) * 1.3))
    ax[2].set_xlabel(r"slow window $N_{\mathrm{s}}$ (steps)")
    ax[2].set_ylabel("mean segment-wise maximum\nunder-protection (clamp, $m=0.02$)")
    ax[2].set_title("(C) Slow window: clamp (linear scale)")
    fig.tight_layout(); fig.savefig(out, bbox_inches="tight"); plt.close(fig)
    return {"gamma": dict(zip(map(str, g), yg)), "W": dict(zip(map(str, w), yw)),
            "Ns_trailing": dict(zip(map(str, ns), yn)), "Ns_centered": dict(zip(map(str, ns), yc)), "batch": bt}


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    D = json.load(open(src)); rows = D["segments"]; cfg = D["manifest"]["config"]
    os.makedirs(out, exist_ok=True)
    fig_timeseries(D["timeseries"], cfg, os.path.join(out, "Paper4_TimeSeries.png"))
    i3 = fig3(rows, os.path.join(out, "Paper4_RealData_Results_BW.png"))
    iS = fig_ablation(rows, cfg, os.path.join(out, "Paper4_Ablations.png"))
    print("Fig. 3:", i3); print("Fig. S1:", json.dumps(iS))
