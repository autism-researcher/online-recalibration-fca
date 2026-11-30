# CARLA conflict harness v2: design and pre-registered settings (R3-5, R3-10) -- revision 3
26 Nov 2026. Revised after the author's review (rev 2: braking profile, cut-in definition, replicate design,
separate braking stress test; rev 3: collision detection, no teleporting hazards). For approval BEFORE any code is run.
Original harness (carla_conflict_scenarios.py, sha 5b1d1044...) is kept unchanged; v2 is a new file.

## Problems found in Step 7 that v2 must fix
P1 Hazards are parked during the 4 s warm-up; the lead crawls ~2 m/s until t = 8 s.
P2 Lead braking: 27/30 online collisions at t = 0.2-0.75 s, before the lead brakes.
P3 Cut-in: with no same-direction left lane, the car spawns in the ego lane (15/30 seeds).
P4 Crossing: the ego passes the standing pedestrian ~7 s before the crossing starts.
P5 Collision counts vary between runs (non-determinism), not reported.
P6 No reference arm without supervision.
P7 Hazard motion depends on CARLA's own physics and brake mapping, so it differs between seeds and runs.

## General principles
G1 Hazards follow a SCRIPTED motion but stay PHYSICS-DRIVEN (no teleporting). Every tick the harness sets the
   hazard's target velocity (vehicles: set_target_velocity, plus target angular velocity for the cut-in heading;
   pedestrian: WalkerControl) from the closed-form profile, so CARLA integrates the motion continuously and
   contact is resolved by the physics engine. The hazard's ACTUAL position, speed and deceleration are measured
   every tick and compared with the script (check V7). Rejected alternative: disabling physics and setting the
   transform every tick, because at 13.89 m/s the hazard would jump 0.69 m per tick and contacts could be missed.
G1b Collision detection uses TWO independent methods:
   (a) the ego's CARLA collision sensor (contacts with the hazard only);
   (b) an independent geometric check every tick: oriented bounding boxes of ego and hazard (separating-axis
       test), evaluated on 10 sub-steps between consecutive ticks with both poses linearly interpolated, so the
       swept path of both actors is covered.
   Per episode: first-contact time from each method, contact geometry (which faces, overlap depth), relative
   speed and each actor's speed at contact.
   Classification: collision if (a) or (b) detects contact. If the two disagree (one detects, the other not, or
   first-contact times differ by more than 2 ticks), the episode is flagged COLLISION_DETECTION_DISAGREEMENT,
   reported in a separate count, and investigated from the tick log before any result is used; it is never
   silently counted as no collision.
G2 The ego (the system under test) stays physics-driven. Its speed and deceleration are MEASURED from its
   position and velocity every tick; the brake command alone is never used as evidence of deceleration.
G3 Distances are bounding-box based. "Longitudinal gap" = (rear face of the hazard's bounding box) minus
   (front face of the ego's bounding box), projected on the ego's forward axis; positive when the hazard is
   ahead. "Lateral offset" = distance of a box centre from the ego-lane centre line, perpendicular to the lane.
G4 Seeds. Seed k fixes (i) the spawn point (fixed shuffled order with NumPy default_rng(k), first point with
   >= 150 m of drivable lane ahead and no junction; for the cut-in also a same-direction adjacent lane) and
   (ii) small pre-stated jitters drawn from the same generator: initial gap +-2.0 m (uniform), hazard speed
   +-1.0 km/h (uniform). Seeds 0-49 are the 50 independent trials. No world-coordinate fallback.

## Scenarios (ego target 13.89 m/s = 50 km/h; ego starts already at that speed)
S1 Lead braking
   - Lead in the ego lane, same speed as the ego (13.89 m/s + jitter), initial gap 25 m + jitter.
   - Event onset t_e = 8.0 s after warm-up. From t_e the lead follows the profile
     v_L(t) = max(0, v_L0 - a_L (t - t_e)), a_L = 6.0 m/s^2 (emergency braking; stops in about 2.3 s).
   - a_L is fixed before the pilot. It may be changed ONCE on pilot seeds if check V5 fails, then frozen.
S2 Cut-in
   - Initial lane: adjacent same-direction lane. Target lane: the ego lane.
   - Hazard speed 11.11 m/s (40 km/h) + jitter; starts 15 m + jitter ahead (longitudinal gap, G3).
   - Trigger: longitudinal gap <= 10.0 m with the hazard ahead.
   - Lateral trajectory: lateral offset moves from the adjacent-lane centre to the ego-lane centre along a
     minimum-jerk (quintic) profile y(s) = y0 + (y1 - y0)(10 s^3 - 15 s^4 + 6 s^5), s = (t - t_trig)/T_lc,
     T_lc = 2.0 s; longitudinal speed unchanged; heading follows the path tangent.
   - Completion: the hazard's bounding box is fully inside the ego lane (|lateral offset| + half box width
     <= half lane width). Lateral displacement = lane width from the map (logged).
S3 Pedestrian crossing
   - Pedestrian stands 1.0 m outside the ego lane edge, at a point 120 m ahead of the ego's start.
   - Trigger: ego time to arrive at the crossing line (longitudinal gap / ego speed) <= 3.0 s.
   - Walks across perpendicular to the lane at 1.6 m/s (constant), scripted (G1).

## Arms and settings
none (no supervisor, reference), fixed, online, clamp, AEB (brake when TTC < 2 s).
tau = 0.10, gamma = 0.05, m = 0.02, N_s = 2500 (unchanged). B0 and slow-window pre-fill from one
hazard-free drive at steady cruise (same procedure as the submitted harness). Supervisor brake command 1.0
(unchanged). Town03; DT = 0.05 s; synchronous mode; warm-up 4 s + 20 s.

## Replicates (exact meaning)
R1 Primary analysis: seeds 0-49, one run each = 50 independent trials per scenario and arm.
R2 Determinism check: the SAME seeds and configuration are run a second time. These are NOT extra trials;
   they only measure CARLA run-to-run variability (per-episode agreement of collision outcome, and maximum
   difference in minimum TTC). With scripted hazards, any difference comes from the ego's physics.

## Logged every tick
time; ego speed and measured deceleration; brake and throttle command; fire decision; risk; boundaries
(B_t, U_t, B_eff); hazard position, speed and deceleration (scripted); longitudinal gap; lateral offsets; TTC.
Per episode: event onset time; distance and TTC at event onset; brake onset time (first fire after onset);
TTC at brake onset; maximum ego deceleration; collision time, ego and hazard speed at contact (impact speed).

## Pre-stated validity checks (before any arm comparison)
V1 Vehicle hazards at >= 10 m/s throughout the warm-up.
V2 Cut-in starts in the adjacent lane in every seed and reaches completion.
V3 Pedestrian trigger fires at 3.0 s +- one tick; the ego has not passed it before.
V4 No contact before the event in any arm.
V5 The no-supervisor arm collides in a clear majority (>= 80%) of seeds in each scenario.
V6 Collision-detection agreement: in the pilot, every no-supervisor contact is found by BOTH methods with
   first-contact times within 2 ticks; in the full run, the number of COLLISION_DETECTION_DISAGREEMENT
   episodes is reported (target 0; any case is investigated and explained).
V7 Script adherence: before any contact, the hazard's measured position stays within 0.10 m and its measured
   speed within 0.2 m/s of the script in every episode; violations are flagged and reported.

## Outcomes
Primary: collision per episode; rate per arm with exact (Clopper-Pearson) 95% CI; paired comparison of arms
on the same seeds (exact McNemar test).
Secondary: impact speed, minimum TTC, maximum DRAC, brake onset time and TTC at brake onset, maximum ego
deceleration, intervention rate before the event (nuisance burden).

## Supplementary braking stress test (R3-10), separate experiment
B1 Braking characterisation (no hazard): ego at constant speed v in {2, 5, 10, 13.89} m/s, then brake
   command 1.0 held; measured deceleration vs speed. Tests the vehicle model at low speed directly
   (Step 7 found ~0.36 m/s^2 at 1-3.5 m/s versus ~8.9 m/s^2 at normal speed).
B2 Low-speed AEB stress matrix (lead scripted as in G1):
   - Ego initial speed {5, 10} m/s; lead constant speed 2.0 m/s in the ego lane; initial gap 15 m.
   - Braking capability {nominal: brake 1.0; reduced: brake 0.5}.
   - Actuation delay {0, 0.2 s} (supervisor decision applied 0 or 4 ticks later; logged).
   - Arms: fixed, online, clamp, AEB. Seeds 0-19 per cell.
   - Outcomes: collision (dual detection as G1b), impact speed, TTC and time at brake onset, maximum measured
     deceleration.

## Procedure
1 Pilot: 3 seeds per scenario (and 1 per stress-test cell) with full logs; I check V1-V7 and report.
2 Freeze all settings in a JSON; record its SHA-256 before the full run.
3 Full run on your PC with rendering off: main 3 x 50 x 5 x 2 = 1,500 episodes; stress test
  B1 (4 runs) + B2 (2 x 2 x 2 x 4 arms x 20 seeds = 640 episodes). Overnight runs.
4 Analysis script run by both of us; results must match.
