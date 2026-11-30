# Step 13 CARLA v2: FREEZE RECORD (26 Nov 2026, before the full run)

Design: carla_v2_design_rev4.md + addenda A1-A10 (all in Step13_CARLA_v2). No setting may change after this
record; any change requires a new freeze record and a re-run of everything.

Frozen inputs (SHA-256):
e0b89cd2acdb382c74742bc566f280ff01a16df26a4cb077853b666fd79a458a  carla_v2_scenarios.py
08c48f27f0936a28e4dc9689a6feb26ad6e890c396e3a8193174059d0bef2557  carla_fca_recalibration.py
a968d724a9cceb3edee1ad9dd130743aff610cd088c251afff29605b3ab37cbc  event_scan_Town04.json
7839aea3f3c6b7a4bcaba08ac38a84fbcf318af80f063edca2c7a996f8dc0d4a  event_scan_crossing_Town01.json

Pilot outcome (seeds 0-2, all mechanical checks passed): no-supervisor a_req at onset 3.2-4.4 m/s^2;
script adherence <= 0.094 m; detectors agree for vehicles; CARLA's sensor misses pedestrian strikes that the
geometric check finds (flagged and counted as collisions by the pre-registered rule); calibration check with
the exogenous score: pre-event intervention 9-11% for fixed, online and clamp (tau = 0.10).

Full run (run_full_step13.bat), rendering off:
  Primary analysis : full risk score, replicate A, seeds 0-49, arms none/fixed/online/clamp/aeb,
                     lead_brake and cut_in (Town04), crossing (Town01).
  Determinism check: full risk score, replicate B (identical settings and seeds).
  Sensitivity (A6) : exogenous risk score, replicate A.
  3 scenarios x 50 seeds x 5 arms x 3 runs = 2,250 episodes.
Analysis (pre-specified): per scenario and arm, collision rate with Clopper-Pearson 95% CI; paired exact
McNemar tests of clamp vs online, clamp vs fixed, clamp vs AEB on the same seeds; secondary outcomes (impact
speed, minimum TTC, maximum DRAC, brake onset and TTC at brake onset, pre-event intervention rate, a_req and gap
at onset per arm); results by road section; replicate A vs B agreement per episode; every
COLLISION_DETECTION_DISAGREEMENT listed with depth, face and speeds; validity checks V1-V8 reported for every
episode. The supplementary braking stress test (R3-10, B1/B2) is a separate script and run.
