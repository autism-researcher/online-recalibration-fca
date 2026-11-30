# Addendum A4 (26 Nov 2026): cut-in pilot findings and approved fixes

Pilot (cut-in, seed 0; config sha256 bac70685...):
- V6 pass (no supervisor: geometric 9.38 s, sensor 9.45 s; online 11.56 vs 11.55 s).
- V5: no-supervisor a_req 4.11 m/s^2 (gap 3.27 m at lane entry).
- FAIL V7: during the lane change the hazard lagged the script laterally by up to 0.26 m (limit 0.10 m).
- FAIL start-up: the ego was given its cruise speed after the first tick, so its speed jumped 0.5 -> 13.5 m/s;
  the acceleration feature gave risk 0.24 and the fixed arm braked at t = -3.6 s and stopped.
- FAIL calibration: the hazard-free calibration drive is steady cruising, so its risk is almost constant
  (400 samples, 0.040-0.045) and B0 = 0.040. After stopping, every attempt to move raised the acceleration
  feature above B0 (risk 0.076), so the fixed arm stayed at 0-0.09 m/s for the whole episode. Fixed and clamp
  therefore never met the conflict (also in the lead-braking pilot: 113-171 m behind at onset). The submitted
  harness had the same calibration (paper: the fixed boundary was "braking almost always").
Approved fixes:
A4.1 Start-up: one tick after spawning, cruise speeds are set for ego and vehicle hazard, then one more tick
     before the first feature update; supervisors are inactive for the first 1.0 s of the 4 s warm-up.
A4.2 Calibration on normal driving in the same scene without the conflict: the lead never brakes, the cut-in
     car stays in its lane, the pedestrian stays at the kerb. Three drives (seeds 1000-1002; each uses the
     first event point of default_rng(seed).permutation), 400 samples each; B0 = 90th percentile of the 1,200
     pooled samples; the clamp's slow window is pre-filled with the same samples.
A4.3 Hazard tracking gains raised: position 2 -> 5 1/s, heading 4 -> 10 1/s. V7 re-checked in the next pilot.
