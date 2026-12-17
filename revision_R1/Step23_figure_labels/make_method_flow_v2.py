#!/usr/bin/env python3
"""Method-overview diagram (main text, Fig. 1), revision version (Step 23).

Box colours mark the origin of each part: generic (white), earlier work (blue),
standard ACI (yellow), proposed in this paper (green, NEW). Box 4 is wider than
in v2.9 so that its formula no longer touches the border.

    python make_method_flow.py OUT_PNG

Pure drawing code: no data are read. Notation follows the manuscript
(B_t, U_t, B^eff_t, N_s, tau, gamma, m).
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

GREEN_F, GREEN_E = "#E2EFDA", "#548235"
BLUE_F, BLUE_E = "#DAE3F3", "#2F5597"
GOLD_F, GOLD_E = "#FFF2CC", "#7F6000"
GREY_E = "#7F7F7F"
plt.rcParams.update({"font.size": 12, "mathtext.fontset": "dejavusans"})


STYLE = {"generic": ("white", GREY_E, 1.4, None), "earlier": (BLUE_F, BLUE_E, 2.4, "EARLIER WORK"),
         "aci": (GOLD_F, GOLD_E, 2.4, "ACI"), "new": (GREEN_F, GREEN_E, 3.0, "NEW")}


def box(ax, x, y, w, h, lines, kind="generic", bold_first=False):
    fc, ec, lw, tag = STYLE[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                                lw=lw, ec=ec, fc=fc, zorder=2))
    n = len(lines)
    for i, s in enumerate(lines):
        yy = y + h * (n - i) / (n + 1)
        ax.text(x + w / 2, yy, s, ha="center", va="center", zorder=3,
                fontsize=13.5 if (bold_first and i == 0) else 12,
                fontweight="bold" if (bold_first and i == 0) else "normal")
    if tag:
        ax.text(x + w - 0.3, y + h + 0.2, tag, ha="right", va="center", fontsize=10.5,
                fontweight="bold", color="white", zorder=4,
                bbox=dict(boxstyle="round,pad=0.25", fc=ec, ec=ec))


def num(ax, x, y, k, green=False):
    ax.add_patch(Circle((x, y), 1.55, fc=GREEN_E if green else "#3A3A3A", ec="none", zorder=5))
    ax.text(x, y, str(k), ha="center", va="center", color="white", fontsize=11.5,
            fontweight="bold", zorder=6)


def arrow(ax, p, q, color="black", ls="-", lw=1.8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=color,
                                 lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=1))


fig, ax = plt.subplots(figsize=(13.0, 6.1))
ax.set_xlim(0, 133.5); ax.set_ylim(0, 61); ax.axis("off")

# boxes: (x, y, w, h)
b1 = (1.5, 25, 19, 11.5); b2 = (24, 23, 22.5, 15.5); b6 = (49, 38, 33, 12.5)
b3 = (49, 7.5, 33, 13); b4 = (86, 21.5, 26, 14); b5 = (115.5, 21.5, 17, 14)
box(ax, *b1, ["Vehicle &", "environment", "measurements"])
box(ax, *b2, ["Risk score", r"$R(x)\in[0,1]$", "TTC, headway, and", "six more features"], kind="earlier")
box(ax, *b6, ["Fast online update", r"$B_{t+1}=\mathrm{clip}(B_t+\gamma\,e_t)$",
              "adaptive conformal step"], kind="aci", bold_first=True)
box(ax, *b3, ["Slow boundary estimate", r"$U_t$ = $(1-\tau)$-quantile of the",
              r"last $N_{\mathrm{s}}$ scores (strictly past)"], kind="new", bold_first=True)
box(ax, *b4, ["Safety clamp", r"$B^{\mathrm{eff}}_t=\min(B_t,\,U_t+m)$"], kind="new", bold_first=True)
box(ax, *b5, ["Supervisor:", r"$R>B^{\mathrm{eff}}_t$ ?"], bold_first=True)
num(ax, b1[0] + 0.6, b1[1] + b1[3], 1); num(ax, b2[0] + 0.6, b2[1] + b2[3], 2)
num(ax, b6[0] + 0.6, b6[1] + b6[3], 6); num(ax, b3[0] + 0.6, b3[1] + b3[3], 3, True)
num(ax, b4[0] + 0.6, b4[1] + b4[3], 4, True); num(ax, b5[0] + 0.6, b5[1] + b5[3], 5)

# data flow
arrow(ax, (b1[0] + b1[2], 30.5), (b2[0], 30.5))
arrow(ax, (b2[0] + b2[2], 34), (b6[0], 42))
arrow(ax, (b2[0] + b2[2], 27), (b3[0], 14), color=GREEN_E, lw=2.2)
arrow(ax, (b6[0] + b6[2], 42), (b4[0] + 1.5, b4[1] + b4[3]))
arrow(ax, (b3[0] + b3[2], 14), (b4[0] + 1.5, b4[1]), color=GREEN_E, lw=2.2)
arrow(ax, (b4[0] + b4[2], 28.5), (b5[0], 28.5), color=GREEN_E, lw=2.2)
# previous system path (dashed grey)
ax.plot([b6[0] + b6[2], b5[0] + 4], [46, b5[1] + b5[3]], ls="--", color="0.65", lw=1.5, zorder=0)
ax.text(103, 50.5, "without the clamp:\n$B_t$ thresholds directly", ha="center", va="center",
        fontsize=10.5, style="italic", color="0.55")
# risk value to supervisor
ax.plot([35, 35, 123.5], [b2[1], 3.2, 3.2], color="black", lw=1.8, zorder=1)
arrow(ax, (123.5, 3.2), (123.5, b5[1]))
ax.text(79, 1.2, "risk value compared to the effective boundary", ha="center", va="center", fontsize=12)
# feedback of the rate error
ax.plot([126, 126, 65.5], [b5[1] + b5[3], 57.5, 57.5], ls="--", color="0.35", lw=1.6, zorder=1)
arrow(ax, (65.5, 57.5), (65.5, b6[1] + b6[3]), color="0.35", ls="--", lw=1.6)
ax.text(96, 59.6, r"rate error $e_t=\mathbf{1}[R>B^{\mathrm{eff}}_t]-\tau$ feeds the next step",
        ha="center", va="center", fontsize=12, style="italic", color="0.3")
ax.text(64.0, 54.0, r"optional CUSUM gate on $e_t$ (batch refit)", ha="right", va="center",
        fontsize=10.5, style="italic", color="0.3")

# legend: one swatch per box style, two columns
def swatch(x, y, kind, text):
    fc, ec, lw, _ = STYLE[kind]
    ax.add_patch(FancyBboxPatch((x, y), 3.5, 2.2, boxstyle="round,pad=0,rounding_size=0.3", lw=lw, ec=ec, fc=fc))
    ax.text(x + 4.5, y + 1.1, text, va="center", fontsize=12)
swatch(1.5, -3.6, "generic", "generic")
swatch(1.5, -7.6, "earlier", "earlier work (Hossain, IV 2027)")
swatch(66, -3.6, "aci", "standard method, ACI (Gibbs & Cand\u00e8s, 2021)")
swatch(66, -7.6, "new", "proposed in this paper")
ax.set_ylim(-8.5, 61)

fig.savefig(sys.argv[1], dpi=300, bbox_inches="tight")
print("wrote", sys.argv[1])
