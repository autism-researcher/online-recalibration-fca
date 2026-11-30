# Addendum A3 (26 Nov 2026): pilot 1 (lead braking, seed 0) mechanical findings and fix

Pilot 1 (pilot_lead_A_*, config sha256 b391d41a...):
- Script adherence (V7): hazard position within 0.022 m of the script in every arm. Pass.
- Collision-detection agreement (V6): no-supervisor arm geometric 11.55 s vs sensor 11.50 s (1 tick);
  online arm 13.40 s both. Pass.
- FAIL, ego speed: the ego's throttle law from the submitted harness, throttle = 0.3 + 0.1 (13.89 - v),
  settles at about 12.2 m/s, 1.7 m/s below target. The lead (scripted at 13.89 m/s) therefore pulled away:
  gap 12.2 m at the start, 30.1 m at event onset, so a_req fell to 1.73 m/s^2 instead of 4.0 (V5 fails).
Fix (mechanical, allowed by the procedure; no arm outcome used): ego PI cruise control
  throttle = clip(0.5 + 0.5 e + 0.2 integral(e dt), 0, 1), e = 13.89 - v, integrator frozen when saturated
  or while the supervisor brakes. New check V8: no-supervisor ego speed within 13.89 +- 0.3 m/s at onset.
Not a fix, recorded for the paper: the fixed boundary from the hazard-free calibration drive was B0 = 0.0403;
with a lead 12 m ahead the risk stays above it, so the fixed arm braked on 49% of pre-event steps (nuisance
burden), as in the submitted harness.

Pilot 2 (lead braking, seed 0, PI cruise; config sha256 19fcdcef...), approved changes 26 Nov 2026:
- V8 pass (ego 13.87 m/s at onset); V5 pass (no-supervisor a_req 4.09 m/s^2); V7 pass (0.022 m);
  V6 pass for none (9.70 s both) and online (10.645 vs 10.65 s).
- AEB arm flagged COLLISION_DETECTION_DISAGREEMENT, investigated from the tick log: AEB stopped 1.4 m behind
  the stopped lead; at standstill TTC returned to 8 s, AEB released, the cruise control applied throttle, and
  the ego crept forward in about 20 brake/release cycles over 7 s until it touched the lead (geometric overlap
  0.2 mm at 0.45 m/s; the collision sensor did not register it). Likely the mechanism of the submitted 2/30
  AEB contacts (R3-10).
- Change A3.2 (approved): standstill hold for every arm. When the ego is below 0.1 m/s within 1.0 s of a
  supervisor brake, with the hazard in path and closer than 10 m, the brake is held until the hazard leaves
  the path or is more than 10 m away. The creep without hold is studied separately in the R3-10 stress test.
- Change A3.3 (approved): maximum deceleration = largest drop in measured speed over a 0.25 s window,
  counted only while the ego is above 1 m/s and before contact (finite-difference spikes near standstill
  reached 27 m/s^2).
- Recorded: fixed and clamp braked during the warm-up while following 12 m behind and were 171 m and 116 m
  behind the lead at onset; the analysis reports each arm's gap and a_req at onset with its outcome.
