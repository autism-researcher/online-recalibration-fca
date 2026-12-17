#!/usr/bin/env python3
"""Count how many steps hit the 2-60 m headway clip in the DRAC labels.

Mirrors final_pipeline.load_compact() and the segment/warm-up rule
(15,000-step segments, trailing partial dropped, first 1,500 steps of each
segment excluded). Uses the OFFLINE label export (data/compact), which is
what defines the TTC/DRAC danger labels.

The headway feature hw is stored already mapped and clipped to [0, 1]:
d = 60 - 58*hw, so hw <= 0 means d >= 60 m (clipped at 60) and hw >= 1 means
d <= 2 m (clipped at 2). The raw gap outside the range is not stored.

Usage (from the repository root, with the per-step streams in data/compact):
    python revision_R1/Step26_drac_clip/count_drac_clip.py data/compact revision_R1/Step01_gamma_sweep/carla_weights.json
Writes drac_clip_counts.json next to this script and prints a table.
"""
import glob, json, os, sys
import numpy as np

SEG, WARM, EPS = 15000, 1500, 1e-9
SSMS = [("TTC<1.5s", "ttc", 1.5), ("TTC<1.0s", "ttc", 1.0),
        ("DRAC>3.4", "drac", 3.4), ("DRAC>7.5", "drac", 7.5)]


def load(corpus, folder, hmin, hmax):
    paths = sorted(glob.glob(os.path.join(folder, f"{corpus}_part*.npz")))
    if not paths:
        raise SystemExit(f"no {corpus}_part*.npz in {folder}")
    P = [np.load(p) for p in paths]
    ttc = np.concatenate([p["ttc"] for p in P]).astype(float)
    hw = np.concatenate([p["hw"] for p in P]).astype(float)
    dhw = np.clip(hmax - (hmax - hmin) * hw, hmin, hmax)
    with np.errstate(divide="ignore", invalid="ignore"):
        vc = np.where(np.isfinite(ttc) & (ttc > 0.05), dhw / ttc, 0.0)
        vc = np.where(np.isfinite(ttc) & (ttc <= 0.05), 1e3, vc)
    drac = np.zeros_like(vc)
    m = (vc > 0) & np.isfinite(dhw) & (dhw > 0.1)
    drac[m] = vc[m] ** 2 / (2.0 * dhw[m])
    keep = np.zeros(len(ttc), bool)
    for i in range(len(ttc) // SEG):
        keep[i * SEG + WARM:(i + 1) * SEG] = True
    return dict(ttc=ttc, hw=hw, drac=drac, keep=keep)


def main():
    folder, weights = sys.argv[1:3]
    cfg = json.load(open(weights, encoding="utf-8-sig"))
    hb = cfg["bounds"]["headway"]; hmin, hmax = float(hb["min"]), float(hb["max"])
    out = {"hmin": hmin, "hmax": hmax, "corpora": {}}
    tot = {}
    for c in ("highd", "ngsim", "waymo"):
        d = load(c, folder, hmin, hmax)
        k = d["keep"]
        lo = (d["hw"] >= 1 - EPS) & k          # gap clipped up to 2 m
        hi = (d["hw"] <= EPS) & k              # gap clipped down to 60 m
        tiny = np.isfinite(d["ttc"]) & (d["ttc"] <= 0.05) & k
        ent = {"evaluated_steps": int(k.sum()), "clip_at_2m": int(lo.sum()),
               "clip_at_60m": int(hi.sum()), "ttc_le_0.05s": int(tiny.sum()), "labels": {}}
        for name, var, th in SSMS:
            dg = ((np.isfinite(d["ttc"]) & (d["ttc"] < th)) if var == "ttc" else (d["drac"] > th)) & k
            ent["labels"][name] = {"danger_steps": int(dg.sum()), "of_which_clip_2m": int((dg & lo).sum()),
                                   "of_which_clip_60m": int((dg & hi).sum()),
                                   "of_which_ttc_le_0.05s": int((dg & tiny).sum())}
        out["corpora"][c] = ent
        for key in ("evaluated_steps", "clip_at_2m", "clip_at_60m", "ttc_le_0.05s"):
            tot[key] = tot.get(key, 0) + ent[key]
        for name in ent["labels"]:
            t = tot.setdefault(name, {})
            for kk, vv in ent["labels"][name].items():
                t[kk] = t.get(kk, 0) + vv
    out["pooled"] = tot
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "drac_clip_counts.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"headway bounds {hmin}-{hmax} m")
    for c, e in list(out["corpora"].items()) + [("POOLED", tot)]:
        print(f"\n{c}: evaluated {e['evaluated_steps']:,}  clip@2m {e['clip_at_2m']:,}  "
              f"clip@60m {e['clip_at_60m']:,}  TTC<=0.05s {e['ttc_le_0.05s']:,}")
        labels = e["labels"] if "labels" in e else {n: tot[n] for n, *_ in SSMS}
        for n, v in labels.items():
            print(f"  {n:9s} danger {v['danger_steps']:>8,}  clip@2m {v['of_which_clip_2m']:>7,}  "
                  f"clip@60m {v['of_which_clip_60m']:>7,}  TTC<=0.05s {v['of_which_ttc_le_0.05s']:>6,}")
    print("\nCheck: pooled danger_steps should equal Table 9 (TTC<1.5 s 24,803; DRAC>3.4 24,745; DRAC>7.5 12,935).")


if __name__ == "__main__":
    main()
