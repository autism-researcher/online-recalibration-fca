# Step 13 (CARLA harness v2): summary of the results (26 Nov 2026)
These results replace those of the first CARLA harness (`carla/`). Sources in this folder: carla_v2_design_rev4.md and addenda
A1-A11, step13_freeze_record.md, step13_results.md/.json, step13_crossing_investigation.md, step13_cross_all50.json,
brake_B1_summary.json, brake_B2_summary.csv. Table 12 of the paper gives the main counts; the paper calls the exogenous score
the reduced score.

## Design (frozen before the full run)
- Scenarios: lead braking and cut-in (Town04), pedestrian crossing (Town01); event-first placement;
  scripted but physics-driven hazards; supervisors unchanged (tau 0.10, gamma 0.05, m 0.02, N_s 2500).
- Arms: none, fixed boundary, online ACI, clamp, fixed-TTC AEB (TTC < 2 s).
- Collisions: CARLA sensor + geometric box-overlap test; any disagreement counted as a collision.
- 50 seeds per scenario; full risk score replicate A (primary) and B (determinism); exogenous score
  (acceleration/jerk/steering terms removed) as a pre-specified sensitivity. 2,250 episodes, rendering off.
- Statistics: Clopper-Pearson 95% CIs; paired exact McNemar.

## Main results (collisions / seeds; "reached" = conflict onset reached)
| Scenario, score | none | fixed | online | clamp | AEB | clamp vs online |
|---|---|---|---|---|---|---|
| Lead braking, full | 50/50 | 0 | 50/50 | 0 (reached 50) | 5/50 | p = 1.8e-15 |
| Lead braking, exogenous | 50/50 | 0 | 50/50 | 0 (reached 50) | 5/50 | p = 1.8e-15 |
| Cut-in, full | 50/50 | 0 (reached 36) | 50/50 | 0 (reached 0) | 0 | not informative |
| Cut-in, exogenous | 50/50 | 0 | 50/50 | 0 (reached 50) | 0 | p = 1.8e-15 |
| Crossing, full, 39 valid | 39/39 | 0 (reached 12) | 10/39 | 0 (reached 0) | 0 | not informative |
| Crossing, exogenous, 39 valid | 39/39 | 0 (reached 26) | 33/39 | 0 (reached 39) | 0 | p = 2.3e-10 |
| Crossing, exogenous, all 50 | 40/50 | 1 | 34/50 | 1 (reached 40) | 1 | p = 2.3e-10; worst case p = 0.0013 |

Replicate agreement (A vs B, per episode): lead 248/250, cut-in 250/250, crossing 234/250 (online varies).

## What the results show
1. Mechanism: the online boundary rises above the risk during the conflict and releases; it collides
   in almost every conflict. The clamp keeps the boundary capped at U_t + m: with the
   exogenous score it had 0 collisions in all 139 valid conflicts and reached every one.
2. The runs test short transient hazards (seconds), not multi-hour drift.
3. Limitation: with the full score the clamp locks up before the event in cut-in and
   crossing (reached 0/50 and 0/39). Its own braking raises the risk input (acceleration/jerk terms), the cap
   keeps the boundary below it, and the vehicle stops and cycles at standstill. Pre-event intervention 0.38-0.40 against tau = 0.10
   (loss of availability). The fixed boundary shows a milder form (cut-in reached 36/50, crossing 12/39).
   Design rule: the closed-loop risk input must exclude signals driven by the supervisor's own action.
4. AEB: 5/50 low-speed impacts in lead braking at 1.9-5.9 m/s (median 3.55 m/s); TTC < 2 s is too late for
   hard lead braking. The CARLA sensor missed these; the geometric check found them.
5. Crossing exclusions: 11/50 seeds mechanically invalid (spawn failed 7, 40; ego stuck 4, 20, 47;
   pedestrian blocked 15, 32, 34, 45, 46; pedestrian delayed 24). Rule stated after the run, using only the
   no-supervisor arm's mechanics; all-50 results also reported. Seed 24 is unavoidable for every arm
   (a_req ~8.5 m/s^2, TTC ~0.8 s).

## Supplementary tests
- B1 braking characterisation: ~0.3 s build-up; 7.6 -> 5.6 m/s^2; final "snap" at ~26.5 m/s^2 (2.7 g,
  unphysical). CARLA flatters late braking, so AEB counts are optimistic.
- B2 low-speed stress test (no standstill hold, 20 seeds x 8 conditions, v0 5/10 m/s, brake 1.0/0.5,
  delay 0/0.2 s): online 160/160 collisions; clamp 10/160 and fixed 10/160 (only with brake 0.5, plus one
  0.5 m/s contact for the clamp at 5 m/s); AEB 123/160 (20/20 whenever delayed or halved; 3/20 and 0/20
  otherwise). Without the hold, clamp/fixed brake-release repeatedly near standstill (up to 61/72 cycles),
  so the harness uses a standstill hold.
- Collision sensor: misses most contacts with rendering off (all walker strikes); dual detection required.
