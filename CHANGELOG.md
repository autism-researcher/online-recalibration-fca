# What changed in version 1.5.0

The data preparation of versions 1.4.1 and earlier contains errors, which we found while revising the paper.
**The naturalistic (highD, NGSIM, Waymo) results of those versions are wrong and must not be used.** The CARLA runs do not use
these datasets and are not affected.

## Errors in versions 1.4.1 and earlier

| # | Error | Correction |
|---|---|---|
| 1 | NGSIM: the closing speed behind the TTC was smoothed across a change of leading vehicle. | The supervisor uses the difference of the two recorded speeds at the same frame. The danger label uses each vehicle's own positions. |
| 2 | NGSIM: vehicle numbers are used again in other recordings, and the key did not contain the recording. 2,816 of the 5,000 tracks joined different vehicles. | Key = (location, recording, vehicle). Exact duplicate rows are removed. |
| 3 | NGSIM: the gap was measured from front to front. | Bumper-to-bumper gap (minus the length of the leader). |
| 4 | Waymo: the gap was the distance between vehicle centres. | Bumper-to-bumper gap from the recorded boxes. |
| 5 | NGSIM and highD: the lane offset used a wrong lateral position. | Offset from the measured lane centre (NGSIM); box centre instead of box corner (highD). |
| 6 | Sampling: highD tracks came from 4 of the 60 recordings, Waymo scenarios from 17 of the 45 files, with 317 repeats of ego driving already in the sample. | One pool of all recordings and files, one shuffle; repeated ego driving removed. |
| 7 | Waymo: the leader was the nearest vehicle within 5 degrees, which could be an oncoming vehicle. | The leader must drive in the same direction and be in the path of the ego vehicle. |
| 8 | DRAC used a gap limited to 2-60 m, which overstates DRAC at short gaps. | DRAC uses the gap that belongs to the TTC label. This was corrected after the results had been seen; see `corrected_2026_12/results/drac_label_versions.json` for all three versions. |

The parameters of the methods are unchanged. The data rules were written before the final run, except the DRAC correction (no. 8); see
`corrected_2026_12/DATA_RULES.md`.

## Effect on the main results (TTC < 1.5 s episodes)

| | version 1.4.1 (wrong) | version 1.5.0 |
|---|---|---|
| segments (highD / NGSIM / Waymo) | 547 (117 / 400 / 30) | 396 (119 / 247 / 30) |
| released during the episode, online ACI (step 0.05) | 42.1% | 52.9% |
| released during the episode, clamp | 1.5% | 9.6% |

At the same step size the clamp still releases far fewer episodes than online ACI. The slow quantile alone, a constant threshold
from other recordings and the fixed boundary release fewer than the clamp (7.5%, 5.7% and 5.3%).

## Files

- New: `corrected_2026_12/` (extraction, analysis, checks, figures, results).
- Updated: `README.md`, `CITATION.cff`, `.gitattributes`, `data/README.md`, `requirements.txt`, notes in `results/final/` and `revision_R1/`.
- Notes in `carla/README.md`, `scripts/carla_experiment/README.md` and `revision_R1/Step13_CARLA_v2/step13_SUMMARY.md`: the first CARLA
  harness is not used in the paper.
- `revision_R1/Step18_lockup/lockup_diag.py` writes its table to the current folder.
- Other code and results of earlier versions are unchanged.
