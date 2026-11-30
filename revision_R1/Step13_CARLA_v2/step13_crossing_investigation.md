# Step 13: investigation of the crossing seeds that failed the validity checks (26 Nov 2026)
Done after the full run, from full_cross_A_ticks.csv (no-supervisor arm); the same locations fail in every
arm and run (identical seeds and positions).

Failure types (11 of 50 seeds):
1. Pedestrian could not be placed (status hazard_spawn_failed): seeds 7, 40.
2. Ego did not start: seeds 4, 20, 47 (sections 2 and 4, points 23 and 37). The ego stayed at s = 6 m with
   speed < 0.2 m/s until ~10 s, then drove off; it was ~190 m short of the crossing when the pedestrian
   would have been triggered, so no trigger occurred (V3, V5, V8 fail).
3. Pedestrian blocked at the kerb: seeds 15, 32, 34, 45, 46 (points 92, 48, 56, 94). The pedestrian started
   walking at the trigger, moved ~0.4 m (lateral offset 3.0 -> 2.6 m, i.e. 0.6 m outside the lane) and
   stopped; it never entered the road (V3, V7 fail: 17.8-18.4 m behind its script).
4. Pedestrian delayed at the kerb: seed 24 (point 176). It crept at 0.1-0.9 m/s for ~1.5 s before walking,
   entered the path late, and the no-supervisor ego met it with a_req 8.5 m/s^2 (V5, V7 fail).

Rule (stated here, after the run, based only on the no-supervisor arm's mechanics and never on supervisor
outcomes): a seed is excluded from the primary crossing analysis if its no-supervisor episode fails V3, V5,
V7 or V8, or the pedestrian could not be placed. All 50 seeds are also reported.

Results on the 39 valid seeds (collisions / 39, Clopper-Pearson 95% CI; reached = conflict onset reached):
| Run | none | fixed | online | clamp | AEB | clamp vs online (exact McNemar) |
|---|---|---|---|---|---|---|
| full score, A | 39 [0.91,1.00] | 0 (reached 12) | 10 [0.13,0.42] | 0 (reached 0) | 0 | 0 vs 10, p = 0.002 |
| full score, B | 39 | 0 (reached 13) | 14 [0.21,0.53] | 0 (reached 0) | 0 | 0 vs 14, p = 0.0001 |
| exogenous, A | 39 | 0 (reached 26) | 33 [0.69,0.94] | 0 [0,0.09] (reached 39) | 0 | 0 vs 33, p = 2e-10 |
