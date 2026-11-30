# Addendum A6 (26 Nov 2026): cut-in pilot 3 findings, approved changes, pre-registered sensitivity

Pilot (cut-in, seed 0, A5; config sha256 8223d871...):
- B0 = 0.0610 (1,200 samples with speed variation). V7 pass (<= 0.095 m). V6 pass for none and online.
- Fixed reached the conflict (a_req 3.66 m/s^2) and avoided it; pre-event intervention 1.2%.
- Online reached the conflict and collided (10.44 s).
- Clamp lock-up (a RESULT, not tuned away): the fast boundary fell 0.005 per tick while not intervening
  (0.061 -> 0.036 in 0.2 s), dropped below the cruising risk, and the clamp braked; braking raised the risk
  through the ego's own deceleration (0.12-0.23) while the cap held the effective boundary at U + m = 0.08;
  at standstill every attempt to move off (about 2 m/s^2) gave risk 0.09-0.13 > 0.08, so the clamp stayed
  stopped for the rest of the episode. In closed loop the cap can sit below the risk created by the
  supervisor's own action, so the function cannot release (loss of availability).
- AEB: post-conflict tailgating again; with speed oscillating around the hazard's, "closing <= 0 for 1 s"
  was never met.
Approved:
A6.1 Conflict-window end at the first moment after onset that closing speed <= 0, the hazard is out of path,
     or the ego has stopped (RESOLVE_S 1.0 -> 0.0 s), as in Euro NCAP AEB tests.
A6.2 No setting is changed to make the clamp drive; the clamp lock-up is reported as a result.
A6.3 Pre-registered sensitivity analysis (decided before any full run): every arm is also run with an
     exogenous risk score (option --risk exo) in which the terms driven by the supervisor's own braking
     (acceleration, jerk, steering variance) are set to zero; speed, lane offset, TTC, headway and density
     are kept; calibration uses the same score. Same seeds, arms and settings. It separates the clamp
     mechanism from a score that reacts to its own braking. Primary results remain those of the full score.
