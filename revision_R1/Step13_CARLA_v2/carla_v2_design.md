# CARLA conflict harness v2: design and pre-registered settings (R3-5, R3-10)
Draft 26 Nov 2026, for the author's approval BEFORE any code is run. Nothing here is final until approved.
Original harness (carla_conflict_scenarios.py, sha 5b1d1044...) is kept unchanged; v2 is a new file.

## Problems found in Step 7 that v2 must fix
P1 Hazards are parked during the 4 s warm-up (driven only for t >= 0); the lead crawls ~2 m/s until t = 8 s.
P2 Lead braking: 27/30 online collisions at t = 0.2-0.75 s, before the lead brakes.
P3 Cut-in: when no same-direction left lane exists, the car spawns in the ego lane (15/30 seeds).
P4 Crossing: the ego passes the standing pedestrian at t ~ 0.6 s, ~7 s before the crossing starts.
P5 Collision counts vary between runs (non-determinism), not reported.
P6 No reference arm without supervision, so the danger of each scenario is not shown.

## Fixes
F1 Steady start. Ego and hazard spawn already moving (set_target_velocity once at spawn), both under the same
   speed-holding controller. Ego target 13.9 m/s (50 km/h, as before).
F2 Valid road, no silent fallback. For seed k, candidate spawn points are taken in a fixed shuffled order
   (NumPy default_rng(k)) until one has >= 150 m of drivable lane ahead with no junction; for the cut-in also a
   same-direction adjacent lane over that stretch. The chosen spawn index is logged. No world-coordinate fallback.
F3 Scenario definitions (all hazards active from the first tick):
   - Lead braking: lead in the ego lane, 25 m ahead (about 1.8 s time headway), same speed. At t = 8 s after
     warm-up it brakes fully to a stop.
   - Cut-in: car in the adjacent same-direction lane, 15 m ahead, at 11.1 m/s (40 km/h, slower than the ego).
     When its longitudinal gap to the ego falls to 10 m, it changes into the ego lane by pure-pursuit steering
     toward the ego-lane waypoint (about 1.5 s), then keeps 11.1 m/s in that lane.
   - Crossing: pedestrian stands at the road edge, 1.0 m outside the ego lane, at a point 120 m ahead. It starts
     walking across (1.6 m/s) when the ego's time to arrive at that point (distance / speed) falls to 3.0 s.
F4 Collisions: contact with the hazard (vehicle or walker) after the event starts. Time, ego speed and hazard
   speed of the first contact are logged. Any contact BEFORE the event is a validity failure (reported).
F5 Run-to-run variability: every scenario is run twice (replicates A and B, same seeds); both are reported.
F6 Arms: none (no supervisor, reference), fixed, online, clamp, AEB (TTC < 2 s). Supervisor settings unchanged:
   tau = 0.10, gamma = 0.05, m = 0.02, N_s = 2500; B0 and slow-window pre-fill from one hazard-free drive
   (same calibration procedure as the submitted harness, but at steady cruise).
F7 Seeds: 50 per scenario (0-49). Town03 as before. Episode: 4 s warm-up + 20 s.
F8 Per-tick log for every episode (time, speeds, gap, TTC, risk, boundary, fire, brake, lateral offsets),
   so every result can be audited afterwards.

## Pre-stated validity checks (computed before looking at arm comparisons)
V1 Vehicle hazards move at >= 10 m/s throughout the warm-up.
V2 Cut-in car starts in the adjacent lane in every valid seed; lane change completes.
V3 Pedestrian starts walking with the ego 3.0 s +- 0.2 s away; ego has not passed it before.
V4 No contact before the event in any arm.
V5 The no-supervisor arm collides in a clear majority of seeds in each scenario (the scenario is dangerous).
   If V5 fails for a scenario, its geometry (distances) is adjusted ONCE on pilot seeds only, documented, and
   frozen before the full run.

## Outcomes
Primary: collision (yes/no) per episode; collision rate per arm with exact 95% CI.
Secondary: minimum TTC, maximum DRAC, impact speed, intervention rate before the event (nuisance burden).

## Procedure
1 Pilot: 3 seeds per scenario with full per-tick logs; I check V1-V5 from the logs and report to you.
2 Freeze: all settings written to a JSON whose SHA-256 is recorded before the full run.
3 Full run on your PC: 3 scenarios x 50 seeds x 5 arms x 2 replicates = 1,500 episodes. Rendering off
  (no_rendering_mode) to speed it up; the camera is not needed. Estimated several hours; can run overnight.
4 Analysis script run by both of us; results must match.

## Low-speed braking anomaly (R3-10)
The per-tick log records brake command and measured deceleration, so the ~0.36 m/s^2 braking at 1-3.5 m/s can
be checked in the same run.
