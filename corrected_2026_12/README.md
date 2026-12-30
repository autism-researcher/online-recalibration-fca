# Corrected naturalistic analysis (version 1.5.0)

Code and derived results for the naturalistic tables and figures of the revised paper. They replace `results/final/`,
`scripts/final/` and the offline steps of `revision_R1/`. `../CHANGELOG.md` says what was wrong before. The CARLA study is in `../revision_R1/Step13_CARLA_v2/`.

```
DATA_RULES.md          rules of the corrected data
extraction/            raw datasets -> per-step streams
analysis/              per-step streams -> all tables
figures/               figure scripts and the figures of the paper
checks/                main rules written a second time; single-track test
results/               derived results (JSON per segment, per episode and pooled)
run_analysis.py        runs analysis/ in the right order
compare_results.py     compares two result folders number by number
```

## What is not here
The datasets and everything given per time step (scores, TTC, gaps, boundaries) are not redistributed, because of the dataset licences.
Results are given per segment, per episode or pooled. The base feature package of the companion work (`src/`: speed, acceleration, jerk,
steering variation and density features) is not part of this repository either and is available from the corresponding author on request. The
corrected rules themselves (track keys, sampling, leader, gap, closing speed, NGSIM lane centre, labels) are in `extraction/`.

## Steps
```bash
pip install -r ../requirements.txt
# 1. pack the raw data (no value is changed)
python extraction/pack_ngsim.py NGSIM_CSV packed
python extraction/pack_highd_waymo.py HIGHD_DATA_DIR WAYMO_DIR packed
# 2. features and streams (FCA_PACKED, FCA_WORK, FCA_FEATURES: see extraction/config.py)
python extraction/ngsim_lane_and_label.py
python extraction/extract_ngsim.py
python extraction/extract_highd_waymo.py highd new
python extraction/extract_highd_waymo.py waymo new
python extraction/build_streams.py
# 3. all tables, about 25 minutes on 4 cores
python run_analysis.py work/streams/main out
python compare_results.py results out
python analysis/final_pipeline.py work/streams/main/compact analysis/carla_weights.json out/final_offline.json --workers 4   # offline scores
# 4. main rules written a second time, single tracks
python checks/single_tracks_and_margins.py work/streams/main out/single_tracks_and_margins.json
# 5. figures
python figures/make_figures.py out/final.json fig
python figures/make_frontier_lockup.py out fig
python figures/make_method_flow.py fig/Paper4_Method_Flow.png
```
The extraction uses `fork` and needs Linux, macOS or WSL. Packing and analysis also run on Windows.

Sensitivity variants (Table S8): run `extract_ngsim.py 1` and `2`; `extract_highd_waymo.py highd new 5000 1` and `2`, the same for `waymo`;
`extract_highd_waymo.py waymo new 5000 42 cone_gap 0`, `cone_filt 0` and `path 3`; then `build_streams.py variants` and
`python analysis/baselines.py work/streams/NAME out/NAME`. NGSIM filter sweep (Table S7): `ngsim_cutoff_sweep.py raw`, `1`, `2`, `4`, then `analysis/cutoff_table.py work`.

## Where the numbers of the paper come from
| Paper | File in `results/` | Script |
|---|---|---|
| Table 4 (rate deviation), Fig. 3 | `tables/step03_results.json`, `final.json` | `step03_clamp_rate_table.py` |
| Table 5, Fig. 4 | `final.json`, `base.json`, `frontier_points.json`, `s01.json` | `final_pipeline.py`, `baselines.py`, `frontier_points.py` |
| Table 6 (step size) | `s01.json`, `s19.json` | `step01_gamma_sweep.py`, `step19_recovery.py` |
| Table 7 (other update rules) | `final.json`, `s16.json`, `s16b.json`, `base.json` | `final_pipeline.py`, `step16*.py`, `baselines.py` |
| Tables 8-11 (safety, surrogate measures, episodes, subsets) | `tables/numbers.json`, `panel.json`, `base.json`, `episodes_ttc15.csv` | `make_tables.py`, `surrogate_panel.py`, `baselines.py` |
| Table S5 (hold, hysteresis) | `s02.json`, `s02b.json` | `step02*.py` |
| Table S6 (margin and window trade-off) | `tradeoff.json` | `tradeoff_sweep.py` |
| Table S7 (NGSIM filter) | `cutoff_table.txt` | `extraction/ngsim_cutoff_sweep.py`, `cutoff_table.py` |
| Table S8 (data and label choices) | `sensitivity/*.json` | `baselines.py` |
| Table S9 (DRAC versions) | `drac_label_versions.json` | `baselines.py` for the version used; the other two are outputs of earlier runs |
| Table S10 (single tracks), margin sweep | `single_tracks_and_margins.json` | `checks/single_tracks_and_margins.py` |
| Fig. S1 | `final.json` | `figures/make_figures.py` |
| Offline scores | `final_offline.json` | `final_pipeline.py` |
| Paired intervals, quantile ties, switching, asymmetry, weight sum | `s21.json`, `s22.json`, `s17.json`, `s08.json`, `tables/step06_results.json` | `step*.py` |
| Streaming implementation | `streaming_check.json` | `clamp_streaming.py`, `verify_streaming.py` |

In `base.json` and `sensitivity/*.json` a danger measure holds [episodes, missed, multi-step episodes, released]. "Released" counts episodes of at
least two steps in which the intervention stopped before the danger ended. DRAC is left out of `sensitivity/`, because those runs still used the limited gap.

## Checksums
The results files record the SHA-256 of the scripts and inputs of the run of 29 December 2026. The script checksums differ from the files here,
because comments, docstrings and printed headings were edited after that run. `reference_sha256` belongs to `final.json` with the
time series of Fig. 2, which is left out here. `final.json` lists the checksums of the label files only; `s01.json` lists those of the score files too.

## How it was tested
- The code of this folder was run from the packed NGSIM files, and from highD and Waymo features extracted before with the same rules. Every number in
  `results/` agrees with the frozen results of the paper (`compare_results.py`: 0 differences), and Figs. 1 to 4 and S1 are equal pixel by pixel.
- On 30 December 2026, after the last edits to comments and headings, the analysis was run again on stored streams. These do not hold the
  NGSIM gap of the DRAC label, so the DRAC results of NGSIM were not repeated. All other values agree with `results/`.
- `extract_highd_waymo.py` was compared on two highD recordings and one Waymo file with the script that made the paper's data: equal values.
- `checks/single_tracks_and_margins.py` shares no code with `analysis/` and gives the same counts of missed and released episodes.
- `sensitivity/` holds the outputs of the original runs; those runs were not repeated with this folder.
- The NGSIM features were made with Python 3.11 and the versions in `requirements.txt` (NumPy 1.26.4, AVX-512 code of NumPy switched off with
  `NPY_DISABLE_CPU_FEATURES`). With newer versions the steering feature differs at 340 of 3,717,204 steps in 16 tracks, by rounding.
