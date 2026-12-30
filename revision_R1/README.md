# revision_R1: computations for the RESS revision (v1.4.0, v1.4.1)

**Superseded by version 1.5.0.** The naturalistic (highD, NGSIM, Waymo) results in the step folders contain the data errors listed in `../CHANGELOG.md` and must not be used. The corrected results are in `../corrected_2026_12/`. The CARLA folders (Step13, Step18 and the CARLA part of Step17) are not affected and are used in the paper. Table and figure numbers below are those of an earlier draft.

Code and results added for the first revision of *A Safety Clamp for Adaptive Forward-Collision
Avoidance in Intelligent Vehicles* (Reliability Engineering & System Safety,
JRESS-D-26-07685). Every offline step reuses `scripts/final/final_pipeline.py` of v1.3.0 unchanged
(a byte-identical copy and `carla_weights.json` sit in each step folder; see `SHA256SUMS.txt`) and
self-checks against the submitted run before writing its results.

Not included: the naturalistic datasets and the per-step streams derived from them (licence terms;
see the top-level README), and the per-tick CARLA logs (`*_ticks.csv`, about 0.4 GB; available from
the corresponding author on request).

| Folder | What it computes | Used in the paper |
|---|---|---|
| Step01_gamma_sweep | step-size sweep, online ACI and clamp | Sec 6.2, Table 6 |
| Step02_hold_hysteresis | hold and hysteresis on online ACI (uncoupled) | Sec 6.3, Table S5 |
| Step02b_rate_coupled_hold | hold and hysteresis, rate-coupled | Sec 6.3, Table S5 |
| Step03_clamp_in_Table2_Fig3 | clamp in the rate-deviation table and figure | Table 4, Fig. 3 |
| Step04_frontier_tables | surrogate and episode tables, realized rates, frontier points | Tables 7, 9, 10; Fig. 4 |
| Step05_HighD_Waymo_subset | HighD+Waymo subset and per-corpus results | Sec 6.3, Table 11 |
| Step06_weightsum_clip | weight sum 0.94 vs clip to [0,1] | Sec 5.2 |
| Step07_AEB_collisions | AEB traces with the earlier (v1) harness; superseded by Step13, kept for the record | - |
| Step08_asymmetry_tau005 | update asymmetry at tau = 0.05 | Sec 3.2, Appendix E |
| Step13_CARLA_v2 | CARLA conflict harness v2 (`carla_v2_scenarios.py`), design and addenda A1-A14, per-episode summaries, brake tests B1/B2, gamma = 0.002 (A12), filters (A13), graded interface (A14) | Sec 6.5, 6.6; Table 12; Tables S3, S4; Appendix C |
| Step16_cusum_diagnosis | CUSUM diagnosis (k = 0.5) and two-sided version (k = 0.25) | Sec 3.3, Table 7 |
| Step17_chattering | switching rate of the decision signal (offline and CARLA) | Sec 6.5 |
| Step18_lockup | lock-up mechanism from the logged runs | Sec 6.6, Fig. 6 |
| Step19_recovery | boundary rise and recovery around danger episodes | Sec 6.2, Table 6 |
| Step20_independent_check | re-implementation that does not import the pipeline or harness | verification |
| Step21_paired_ci | paired bootstrap of the clamp-vs-online reduction in mean-max under-protection | Sec 5.4, Sec 6.2 |
| Step22_quantile_ties | quantile convention and ties at the (1 - tau) quantile (reads the per-step streams) | Sec 5.4 |
| Step23_figure_labels | final drawing of Figs. 2, 3 and S1 (method names as in the text, highD label) and of Fig. 1 (`make_method_flow_v2.py`); input `results/final/causal/final_causal.json` | Figs. 1-3, S1 |
| Step26_drac_clip | steps whose gap hits the 2-60 m headway clip in the DRAC labels (reads the per-step streams); output `drac_clip_counts.json` | Sec 5.4 |

## Running an offline step
From inside the step folder, with Python 3 and numpy, and the per-step streams (not distributed)
placed in `data\compact_causal` and `data\compact` at the repository root:

    python step01_gamma_sweep.py ..\..\data\compact_causal carla_weights.json ..\..\data\compact ..\..\results\final\causal\final_causal.json step01_results_mine.json --workers 2

It must print `SELF-CHECK PASSED`. Each folder's `run*.log` records the original run.

## Running the CARLA harness
CARLA 0.9.13 and Python 3.7. The `run_*.bat` files in `Step13_CARLA_v2` give the exact commands
(arms, replicate, score variant, `--no-render`). The analysis scripts (`step13_*_analyze.py`)
recompute the tables from the `*_summary.csv` files.
