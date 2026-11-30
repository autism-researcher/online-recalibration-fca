# Independent verification of the result files (27 Nov 2026)

## 1. Input data
All 20 data files (compact and compact_causal, HighD / NGSIM / Waymo) match data/SHA256SUMS.txt and the input hashes
stored in the result manifests.

## 2. Naturalistic results (indep_check.py; does NOT import final_pipeline.py)
Re-implemented from the paper's text: B0, online ACI, clamp (slow quantile by an incremental sorted list with explicit
linear interpolation), trailing and centered references (every 10 steps), rate deviation, under-protection,
composite threshold (98th percentile), episodes, releases, step-missed, false alarms. Run on all 547 segments (84 s).
- Composite threshold 0.531335422275554: identical.
- fixed / online / clamp: realized rate, rate deviation, mean-max and mean under-protection (both references):
  identical to numbers.json (largest absolute difference 0).
- TTC<1.5 s and DRAC>3.4 episodes (n, missed, multi-step, released), step-missed, composite missed and false alarm:
  identical counts (e.g. online 5177 / 158 / 4405 / 1855; clamp 5177 / 20 / 4405 / 64).
- online gamma = 0.002: 0.100 / 0.0401 / 0.098 / 0.121, identical to Step 1.
- Rate deviation read as a window ending at t (instead of the pipeline's window starting at t): fixed 0.1396 vs
  0.1399; online and clamp unchanged at 4 decimals. The alignment does not matter.

## 3. CARLA results (carla_check.py; does NOT import the harness)
For the six primary runs (3 scenarios x full / exogenous score, replicate A):
- Per-episode collision (any geometric or sensor contact), onset time and pre-event rate recomputed from the tick
  logs equal the summary files, except 3 AEB episodes (full A, exo A, full B; lead braking) whose contacts came after
  the conflict had ended, at 0.0001 m/s; the pre-registered rule A5.3 excludes them. Now disclosed in Supp. C and Sec. 6.6.
- Supervisor replay from the definitions (fixed; online ACI; clamp with slow window pre-filled by the 1,200
  calibration scores and including the current score): of 346,713 supervised ticks, 23 decisions differ, all
  rounding ties (|R - B| < 1e-5; the log stores R to 5 decimals). Boundaries agree to 1e-5 otherwise.
- gamma = 0.002 (A12) and filter (A13) tables recounted from the summaries: collisions, reached and median pre-event
  rate identical to step13_gamma_results.md and step13_filter_results.md.
