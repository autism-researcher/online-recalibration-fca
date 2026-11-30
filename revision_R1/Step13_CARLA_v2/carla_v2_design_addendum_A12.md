# Addendum A12 (26 Nov 2026): small step size in closed loop, for R2-M7 and R2-M8

## Reviewer questions addressed
- R2-M7: with gamma = 0.05 and tau = 0.10 each intervention raises the boundary by 0.045, large against a
  boundary scale of 0.2-0.4; a smaller fixed gamma might close the gap without a clamp.
- R2-M8: present the clamp as one point on a trade-off frontier, not as dominant.
Offline answer (Step 1, Step 4): unclamped gamma = 0.002 has the lowest mean-max under-protection on the
trailing reference (0.098 vs clamp 0.143), on-target rate (0.100) and a release rate like the clamp's
(1.4% vs 1.5%), but about 6x higher composite missed danger (0.038 vs 0.006). The open question is
closed-loop: does a small gamma alone stop the boundary from releasing during a conflict?

## What is run
- Frozen harness carla_v2_scenarios.py (sha256 e0b89cd2...a458a), unchanged, through the wrapper
  carla_v2_gamma_arm.py, which checks that sha and overrides one setting: CFG["GAMMA"] = 0.002.
- Arms: online and clamp only (none, fixed and AEB do not use gamma; their frozen results are reused).
- Scenarios, seeds 0-49, event points, calibration drives, margin m = 0.02, N_s = 2500, tau = 0.10,
  detectors, validity checks: identical to the frozen full run. Replicate A only; full and exogenous score.
- 3 scenarios x 2 scores x 2 arms x 50 seeds = 600 episodes (run_gamma_step13.bat).

## Pre-specified analysis (stated before the run)
1. Consistency: B0 in each g0002_*_calib.json must equal the frozen run's B0 for the same scenario and
   score (calibration does not use gamma). Any difference is reported and the run is investigated.
2. Primary comparison (R2-M7): collisions and "reached conflict" for online gamma = 0.002 against
   (a) online gamma = 0.05 and (b) clamp gamma = 0.05, on the same seeds, exact McNemar, per scenario and score.
3. Clamp gamma = 0.002 against clamp gamma = 0.05 (R2-M8: is the clamp's closed-loop behaviour insensitive to gamma).
4. Secondary: pre-event intervention rate (workload against tau = 0.10), impact speed, minimum TTC, boundary
   rise during the conflict (B at conflict end minus B at onset, from the tick logs).
5. Crossing: the same validity rule as the frozen run (39 valid seeds, no-supervisor arm mechanics) and all
   50 seeds; the frozen no-supervisor arm defines validity.
6. Whatever the outcome, it is reported. If small gamma alone avoids release, the paper states that a small
   fixed step is a valid alternative in these scenarios and positions the clamp by its gamma-insensitivity
   and lower composite missed danger; if it does not, the paper states that offline under-protection alone
   does not predict closed-loop release.

## Not run (stated)
Decaying-step ACI and the slow quantile U_t alone (both named in R2-M8) are not in the closed-loop harness;
they are compared offline only (Step 4).
