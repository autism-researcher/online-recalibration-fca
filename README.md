# A Safety Clamp for Adaptive Forward-Collision Avoidance in Intelligent Vehicles

Code, derived results and figures for the paper *A Safety Clamp for Adaptive
Forward-Collision Avoidance in Intelligent Vehicles* by M. B. Hossain, M. A. S. Kamal and
K. Yamada (under revision at *Reliability Engineering & System Safety*, JRESS-D-26-07685).
Versions 1.0.0 to 1.2.0 and version 1.4.0 of this archive had other titles.

**Version 1.5.0 corrects the naturalistic results.** The highD, NGSIM and Waymo results of versions 1.4.1 and earlier
contain data errors and must not be used. In NGSIM, tracks of different vehicles were joined, the gap was measured
front to front, and the closing speed was smoothed across a change of leader. The highD and Waymo samples came from
only part of the recordings. `CHANGELOG.md` lists the errors and compares old and new main results. The corrected code
and results are in `corrected_2026_12/`. The CARLA results are not affected.

A forward-collision-avoidance (FCA) supervisor intervenes when a bounded risk score
exceeds a boundary calibrated to a target intervention rate. An online (adaptive
conformal) update keeps the long-run rate on target under distribution shift but can
raise the boundary above the current risk quantile for extended periods. The safety
clamp caps the enforced boundary at a slow, strictly past quantile of the recent
scores plus a margin, B_eff = min(B_t, U_t + m). This repository contains the
implementation, the naturalistic-data analysis (highD, NGSIM, Waymo) and the
closed-loop CARLA conflict harness.

## Data availability

The experiments use three naturalistic driving corpora obtained from their providers
under their terms of use:

- **highD**: Institute for Automotive Engineering (ika), RWTH Aachen University, via levelXdata
- **NGSIM**: U.S. Federal Highway Administration
- **Waymo Open Motion Dataset**: Waymo LLC. This work was made using the Waymo Open Dataset, provided by Waymo LLC under
  the Waymo Dataset License Agreement for Non-Commercial Use, available at https://waymo.com/open/terms.

The datasets and the per-step streams derived from them are not redistributed here
(see `data/README.md`). The repository contains the code, the derived result files,
the figures and the frozen risk-score weights (`carla_weights.json`).

## Repository layout

```
corrected_2026_12/        corrected naturalistic analysis: extraction, analysis, checks, figures, results
revision_R1/Step13_CARLA_v2/   CARLA conflict harness v2 and its results per seed
revision_R1/Step17, Step18     CARLA switching and lock-up analysis from the logged runs
CHANGELOG.md              what was wrong in versions 1.4.1 and earlier

Superseded (not used in the paper):
scripts/final/, results/final/          naturalistic analysis of versions 1.3.0 to 1.4.1
revision_R1/ (other steps)              its additional offline analyses
carla/, cs_{lead,cut,cross}_b.csv       CARLA harness v1 (withdrawn)
code/, figures/, Results_1/, scripts/ (other files), results/ (other files), ssm_*.csv, pilot*.csv   earlier versions of the study
```

## Reproducing the results

```bash
pip install -r requirements.txt
```

`corrected_2026_12/README.md` gives the commands, the inputs and outputs, and the file behind each table and figure. The main results
files record the configuration, the bootstrap seed, the software versions and SHA-256 checksums of the inputs. The per-step streams and one
feature package are not in this repository, so the naturalistic analysis cannot be rerun from this repository alone.

## Main results (396 segments: 119 highD, 247 NGSIM, 30 Waymo)

- Mid-conflict release in multi-step TTC < 1.5 s episodes falls from 52.9% (online ACI, step 0.05) to 9.6% (clamp, N_s = 2500,
  m = 0.02), and missed episodes fall from 33.3% to 4.1%. The realized intervention rate is 10.0% for online ACI and 13.5% for the clamp (target 10%).
- The mean segment-wise maximum under-protection against the trailing reference falls from 0.327 to 0.146.
- The clamp does not release the fewest episodes. The slow quantile alone (7.5%), a constant threshold learned on other recordings (5.7%) and the fixed
  boundary (5.3%) release fewer. Nearly all danger episodes come from NGSIM.
- For DRAC > 7.5 m/s2 the clamp does not release fewer episodes than online ACI (28.1% against 26.1%), but it misses fewer (18.0% against 63.2%).
- In scripted CARLA conflicts with the v2 harness (lead braking, cut-in, pedestrian crossing; 139 valid conflicts) and a risk score
  without the terms that the vehicle's own braking raises, the clamp had no collision and online ACI had 133; a fixed boundary and a small step had none. With
  the full score the clamp stopped the vehicle before every cut-in and crossing conflict. This is a loss of availability and does not show
  that a collision was avoided. The results hold for the tested scenarios only.

## Intellectual property

Aspects of the online-recalibration and safety-clamp method are the subject of a pending
U.S. provisional patent application (No. 64/090,434).

## Citation

If you use this code, please cite the paper above (see `CITATION.cff`).
