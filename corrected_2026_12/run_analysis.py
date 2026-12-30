#!/usr/bin/env python3
"""Run the whole naturalistic analysis on the corrected per-step streams.

    python run_analysis.py STREAMS OUT_DIR [--workers N] [--only NAME[,NAME...]]

STREAMS is the folder written by extraction/build_streams.py (compact/, compact_causal/, recordings.npz).
Each output has the same name as the file in results/, so OUT_DIR can be compared with
    python compare_results.py results OUT_DIR
Every script prints to OUT_DIR/logs/<name>.log. The run stops at the first script that fails.
"""
import argparse, os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "analysis")
p = argparse.ArgumentParser(); p.add_argument("streams"); p.add_argument("out"); p.add_argument("--workers", default="4"); p.add_argument("--only", default="")
a = p.parse_args(); S, O = os.path.abspath(a.streams), os.path.abspath(a.out)
T = os.path.join(O, "tables"); LOG = os.path.join(O, "logs")
for d in (O, T, LOG): os.makedirs(d, exist_ok=True)
C, L, W = os.path.join(S, "compact_causal"), os.path.join(S, "compact"), os.path.join(A, "carla_weights.json")
o = lambda f: os.path.join(O, f); F, N, S1 = o("final.json"), os.path.join(T, "numbers.json"), o("s01.json")
w = ["--workers", a.workers]
full = lambda script, out: [script, C, W, L, F, o(out)] + w          # causal scores, weights, offline labels, main results, output
RUNS = [
    ("final", ["final_pipeline.py", C, W, F, "--labels", L] + w),
    ("tables", ["make_tables.py", F, T]),
    ("baselines", ["baselines.py", S, O]),
    ("panel", ["surrogate_panel.py", S, O]),
    ("frontier_points", ["frontier_points.py", S, O]),
    ("supplementary", ["supplementary_checks.py", C, W, F, o("supplementary.json")]),
    ("tradeoff", ["tradeoff_sweep.py", C, W, o("tradeoff.json")] + w),
    ("s01", full("step01_gamma_sweep.py", "s01.json")),
    ("s02", full("step02_hold_hysteresis.py", "s02.json")),
    ("s02b", full("step02b_rate_coupled.py", "s02b.json")),
    ("s03", ["step03_clamp_rate_table.py", C, W, F, o("tradeoff.json"), T] + w),
    ("s04", ["step04_frontier_tables.py", F, N, S1, T]),
    ("s05", ["step05_free_flow_subset.py", N, S1, T]),
    ("s06", ["step06_clip_check.py", C, W, F, T] + w),
    ("s08", full("step08_asymmetry.py", "s08.json")),
    ("s16", full("step16_cusum_diagnosis.py", "s16.json")),
    ("s16b", full("step16b_cusum_k025.py", "s16b.json")),
    ("s17", full("step17_chattering.py", "s17.json")),
    ("s19", full("step19_recovery.py", "s19.json")),
    ("s21", ["step21_paired_ci.py", S1, o("s21.json")]),
    ("s22", ["step22_quantile_ties.py", C, o("s22.json")]),
    ("streaming", ["verify_streaming.py", C, W, o("streaming_check.json")]),
]
only = set(filter(None, a.only.split(",")))
if only - {n for n, _ in RUNS}: sys.exit("unknown name; choose from " + ", ".join(n for n, _ in RUNS))
for name, cmd in RUNS:
    if only and name not in only: continue
    t = time.time()
    with open(os.path.join(LOG, name + ".log"), "w") as f:
        r = subprocess.run([sys.executable, os.path.join(A, cmd[0])] + cmd[1:], stdout=f, stderr=subprocess.STDOUT, cwd=O)
    print(f"{name:16s} {'ok' if not r.returncode else 'FAILED'} {time.time() - t:6.0f} s", flush=True)
    if r.returncode: sys.exit("see " + os.path.join(LOG, name + ".log"))
print("DONE")
