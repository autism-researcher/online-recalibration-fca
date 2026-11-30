#!/usr/bin/env python3
"""RESS revision, Step 4 (Reviewer 2, Major comment 8): present the clamp as one
point on a trade-off frontier.

No new simulation. Reads only
  * final_causal.json  (submitted per-segment results, final_pipeline.py v1.3.0)
  * step01_results.json (Step 1 step-size sweep, self-checked against the
    submitted run)
and produces
  1. Table 6 completed: step-missed and false-alarm rate on the four external
     surrogate measures for fixed boundary, unclamped online, clamp AND the
     fixed-TTC AEB rule;
  2. Table 8 completed: episodes missed, released and full coverage for fixed
     boundary, unclamped online, rate-matched online (tau = 0.14), clamp AND
     fixed-TTC AEB;
  3. the realized intervention rate of every arm, for the "within 40% of the
     target rate" statement (lines 639-640 of the submitted manuscript);
  4. Fig. 4 redrawn: rate deviation vs mean segment-wise maximum
     under-protection for every compared method (fixed, periodic batch,
     change-point batch, DtACI, SAOCP-style, decaying-step ACI x2, U_t alone,
     unclamped online across the Step 1 step sizes, clamp across margins),
     one panel per reference (trailing = primary, centered = retrospective).

Pooling conventions are those of make_tables.py: calibration metrics are means
over segments; episode and step counts are pooled sums.

Self-check (the script stops on failure): the recomputed pooled values for the
arms already in the submitted Tables 6 and 8 equal numbers.json within 1e-12,
and the Step 1 gamma = 0.05 points equal the submitted online values.

Usage:
  python step04_frontier_tables.py FINAL_CAUSAL_JSON NUMBERS_JSON STEP01_RESULTS_JSON OUT_DIR
"""
import json, sys, os, hashlib, platform, time
import numpy as np

SSMS = ["TTC<1.5s", "TTC<1.0s", "DRAC>3.4", "DRAC>7.5"]
TOL = 1e-12
LABEL = {"fixed": "fixed boundary", "batch": "periodic batch", "cp_batch": "change-point batch",
         "online": "online (unclamped)", "online_match": "online, rate-matched (tau=0.14)",
         "clamp": "online + clamp (proposed)", "aeb": "fixed-TTC AEB", "clamp_inclusive": "clamp, inclusive window",
         "dtaci": "DtACI", "saocp": "SAOCP-style", "decay_0.05": "decaying-step ACI, eta0=0.05",
         "decay_0.5": "decaying-step ACI, eta0=0.5", "U_alone": "U_t alone"}


def pooled_ssm(rows, name, arm):
    x = [r["ssm"][name][arm] for r in rows]; t = lambda k: sum(v[k] for v in x)
    steps = sum(r["ssm"][name]["steps"] for r in rows)
    fa = [sum(v["false_alarm"][j] for v in x) for j in range(2)]
    return {"step_missed": t("step_missed") / steps, "false_alarm": fa[0] / fa[1],
            "ep_missed": t("missed") / t("n"), "released": t("released") / t("multi"), "full": t("full") / t("n"),
            "counts": {"steps": steps, "episodes": t("n"), "multi": t("multi"), "missed": t("missed"),
                       "released": t("released"), "full": t("full")}}


def check(rows, N, s1):
    bad, worst = [], 0.0
    def cmp(tag, u, v):
        nonlocal worst
        d = abs(u - v); worst = max(worst, d)
        if d > TOL: bad.append(f"{tag}: {u} vs {v}")
    for name in SSMS:
        for arm in ("fixed", "online", "clamp", "online_match", "aeb"):
            p = pooled_ssm(rows, name, arm); n = N["ssm.pooled"][name][arm]
            cmp(f"{name} {arm} step_missed", p["step_missed"], n["step_missed"][0])
            cmp(f"{name} {arm} false_alarm", p["false_alarm"], n["false_alarm"])
            cmp(f"{name} {arm} ep_missed", p["ep_missed"], n["ep_missed"][0])
            cmp(f"{name} {arm} released", p["released"], n["released"][0])
            cmp(f"{name} {arm} full", p["full"], n["ep_full"][0])
    for key, nk in (("cal", "cal.pooled"), ("cal_trail", "cal_trail.pooled")):
        for arm in N[nk]:
            for j in range(3):
                cmp(f"{nk} {arm}[{j}]", float(np.mean([r[key][arm][j] for r in rows])), N[nk][arm][j])
    g = s1["0.05"]["online"]
    for k, key, j in (("rate_dev", "cal", 0), ("meanmax_up_trailing", "cal_trail", 1), ("meanmax_up_centered", "cal", 1)):
        cmp(f"Step 1 gamma=0.05 {k}", g[k], round(float(np.mean([r[key]["online"][j] for r in rows])), 4 if k == "rate_dev" else 3))
    return bad, worst


def frontier(rows, s1, out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "legend.fontsize": 7, "savefig.dpi": 300})
    GOLD_E, BLUE, BLUE_E, GREY_E = "#B8860B", "#9DC3E6", "#2E75B6", "#7F7F7F"
    pts = {"fixed": ("s", "#D9D9D9", GREY_E), "batch": ("s", "white", GREY_E), "cp_batch": ("D", "white", GREY_E),
           "dtaci": ("^", "#F4B183", "#C55A11"), "saocp": ("v", "#F4B183", "#C55A11"),
           "decay_0.05": ("P", "#A9D18E", "#548235"), "decay_0.5": ("X", "#A9D18E", "#548235"),
           "U_alone": ("*", "#C9A0DC", "#7030A0")}
    gam = sorted(s1, key=float); margins = ["clamp_m0.0", "clamp_m0.01", "clamp_m0.02", "clamp_m0.04"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    out_pts = {}
    for ax, key, s1k, title in ((axes[0], "cal_trail", "meanmax_up_trailing", "(A) Trailing reference (causal, primary)"),
                                (axes[1], "cal", "meanmax_up_centered", "(B) Centered reference (retrospective)")):
        m = lambda a, j: float(np.mean([r[key][a][j] for r in rows]))
        for a, (mk, fc, ec) in pts.items():
            x, y = m(a, 0), m(a, 1); out_pts.setdefault(key, {})[a] = [x, y]
            ax.scatter(x, y, marker=mk, s=70, color=fc, edgecolor=ec, lw=1.2, zorder=3, label=LABEL[a])
        gx = [s1[g]["online"]["rate_dev"] for g in gam]; gy = [s1[g]["online"][s1k] for g in gam]
        ax.plot(gx, gy, "-o", color=GOLD_E, mfc="#FFE08A", mec=GOLD_E, ms=6, lw=1.4, zorder=2,
                label=r"online (unclamped), $\gamma$ = 0.002 ... 0.20")
        for g, x, y in zip(gam, gx, gy):
            if g in ("0.002", "0.05", "0.2"):
                ax.annotate(rf"$\gamma$={float(g):g}", (x, y), xytext=(5, 4), textcoords="offset points", color=GOLD_E, fontsize=7)
        cx = [m(c, 0) for c in margins]; cy = [m(c, 1) for c in margins]
        ax.plot(cx, cy, "-o", color=BLUE_E, mfc=BLUE, mec=BLUE_E, ms=7, lw=2, zorder=4,
                label=r"online + clamp (proposed), $\gamma$ = 0.05, $m$ = 0 ... 0.04")
        for c, x, y in zip(margins, cx, cy):
            if c in ("clamp_m0.0", "clamp_m0.04"):
                ax.annotate(f"m={float(c.split('m')[-1]):g}", (x, y), xytext=(5, -10), textcoords="offset points", color=BLUE_E, fontsize=7)
        out_pts[key]["online_gamma"] = dict(zip(gam, zip(gx, gy))); out_pts[key]["clamp_margins"] = dict(zip(margins, zip(cx, cy)))
        ax.set_xscale("log"); ax.set_title(title); ax.grid(color="0.92", which="both")
        ax.set_xlabel(r"rate deviation from target $\tau$ (log scale; lower = tighter)")
    axes[0].set_ylabel("mean segment-wise maximum\nunder-protection (lower = better)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout(); fig.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out_pts


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    ref_path, num_path, s1_path, out_dir = sys.argv[1:5]
    os.makedirs(out_dir, exist_ok=True)
    D = json.load(open(ref_path)); rows = D["segments"]; N = json.load(open(num_path))
    S1 = json.load(open(s1_path))
    if not S1["manifest"]["self_check"]["passed"]: raise SystemExit("Step 1 results did not pass their self-check")
    s1 = S1["results"]
    bad, worst = check(rows, N, s1)
    if bad:
        print(f"SELF-CHECK FAILED ({len(bad)}):"); [print("  " + b) for b in bad[:20]]; raise SystemExit(1)
    print(f"SELF-CHECK PASSED: Tables 6/8 arms, calibration means and Step 1 gamma=0.05 match the submitted "
          f"numbers (largest difference {worst:.2g}, tolerance {TOL:g})")
    t6 = {n: {a: pooled_ssm(rows, n, a) for a in ("fixed", "online", "online_match", "clamp", "aeb")} for n in SSMS}
    rate = {a: float(np.mean([r["rate"][a] for r in rows])) for a in rows[0]["rate"]}
    pts = frontier(rows, s1, os.path.join(out_dir, "Paper4_SafetyRate_Frontier_all_baselines.png"))
    res = {"table6_8": t6, "realized_rate": rate, "frontier_points": pts}
    manifest = {"reference_sha256": sha256(ref_path), "numbers_sha256": sha256(num_path), "step01_sha256": sha256(s1_path),
                "script_sha256": sha256(os.path.abspath(__file__)), "self_check": {"passed": True, "max_diff": worst, "tol": TOL},
                "python": platform.python_version(), "numpy": np.__version__, "created": time.strftime("%Y-%m-%d %H:%M:%S")}
    json.dump({"manifest": manifest, "results": res}, open(os.path.join(out_dir, "step04_results.json"), "w"), indent=1)
    A = ("fixed", "online", "online_match", "clamp", "aeb")
    L = ["# Step 4 (R2-M8): completed Tables 6 and 8, realized rates, and the full trade-off frontier", "",
         "## Table 6 completed: share of danger steps not intervened (step missed); false-alarm rate in brackets", "",
         "| measure | danger steps | " + " | ".join(LABEL[a] for a in A) + " |", "|---|---|" + "---|" * len(A)]
    for n in SSMS:
        L.append(f"| {n} | {t6[n]['clamp']['counts']['steps']:,} | " + " | ".join(
            f"{t6[n][a]['step_missed']:.3f} ({t6[n][a]['false_alarm']:.3f})" for a in A) + " |")
    L += ["", "## Table 8 completed: episodes missed / released (of multi-step episodes) / fully covered", "",
          "| measure | episodes | multi-step | " + " | ".join(LABEL[a] for a in A) + " |", "|---|---|---|" + "---|" * len(A)]
    for n in SSMS:
        c = t6[n]["clamp"]["counts"]
        L.append(f"| {n} | {c['episodes']:,} | {c['multi']:,} | " + " | ".join(
            f"{t6[n][a]['ep_missed']:.3f} / {t6[n][a]['released']:.3f} / {t6[n][a]['full']:.3f}" for a in A) + " |")
    L += ["", "## Realized intervention rate (after warm-up, mean over segments); target 0.10", "",
          "| arm | realized rate | relative to target |", "|---|---|---|"]
    for a, v in sorted(rate.items(), key=lambda kv: kv[1]):
        L.append(f"| {LABEL.get(a, a)} | {v:.3f} | {100 * (v / 0.10 - 1):+.0f}% |")
    L += ["", "## Fig. 4 points: (rate deviation, mean-max under-protection)", ""]
    for key in ("cal_trail", "cal"):
        L += [f"{'Trailing (primary)' if key == 'cal_trail' else 'Centered (retrospective)'} reference:", ""]
        for a, v in pts[key].items():
            if isinstance(v, dict):
                for g, (x, y) in v.items(): L.append(f"- {a} {g}: ({x:.4f}, {y:.3f})")
            else: L.append(f"- {LABEL[a]}: ({v[0]:.4f}, {v[1]:.3f})")
        L.append("")
    open(os.path.join(out_dir, "step04_summary.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
