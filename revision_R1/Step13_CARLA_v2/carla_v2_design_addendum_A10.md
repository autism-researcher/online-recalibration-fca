# Addendum A10 (26 Nov 2026): 3-seed pilots (Town04 and Town01) and two harness bugs

Pilots: pilot3_cross (full, exo), pilot3_lead (full, exo), pilot3_cut (full, exo), seeds 0-2.
Bug 1 (lead braking only): in calibration drives the hazard's previous position was never stored, so its
  measured velocity was zero and the lead was treated as stationary (TTC = gap / ego speed ~ 0.9 s). The
  calibration risk was therefore 0.41-0.45 (B0 = 0.437 full, 0.424 exo) instead of ~0.17 (the risk of the same
  car-following in the episodes). Cut-in and crossing calibrations are unaffected (hazard not in path).
  Fix: the hazard position is stored in calibration as in episodes.
Bug 2 (lead braking only): ego and lead start at the same speed, so at onset the closing speed is ~0 and the
  rule "closing <= 0" (A6.1) ended the conflict at once; the cruise target then switched to the lead's speed
  (e.g. seed 1: post_resolution_contact for every arm). Fix: "closing <= 0" ends the conflict only after the
  ego has closed on the hazard in path at more than 0.5 m/s. Cut-in (5.6 m/s closing at lane entry) and
  crossing (ego speed) are unaffected.
Consequence: pilot3_lead results (full and exo) are invalid and are re-run. pilot3_cut and pilot3_cross
  remain valid.
Valid pilot results (for the record; not used to change any setting):
  Crossing, exo: none 3/3, online 3/3 (13.9-14.2 m/s, all missed by the CARLA sensor, caught geometrically),
    clamp 0/3 (conflict reached), fixed 0/3, AEB 0/3. Full score: online 1/3; fixed 2/3 and clamp 3/3 seeds
    braked before the event and did not reach it.
  Cut-in, exo: none 3/3, online 3/3, clamp 0/3 (conflict reached), fixed 0/3, AEB 0/3. Full score: online
    3/3; clamp did not reach the event in 3/3 (pre-event intervention 38-39%).
  Mechanics: a_req 3.2-4.4 m/s^2 at onset for the no-supervisor arm; script adherence <= 0.094 m.
