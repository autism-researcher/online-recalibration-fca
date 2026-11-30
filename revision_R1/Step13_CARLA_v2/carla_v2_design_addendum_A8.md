# Addendum A8 (26 Nov 2026): crossing pilot 2 findings and approved change

Pilot (crossing, Town01, seed 0; full score config ec312d29.../893ef12b..., exo 6167f50c...):
- With in-path detection (A2.4) the pedestrian becomes visible only within ~1.7 m of the ego's centre line:
  t = 9.2 s, ego 9.4 m away at 13.9 m/s, TTC 0.68 s. Full braking needs ~12 m, so every arm collided with
  the exogenous score (AEB braked at once and still hit at 8.3 m/s). The a_req of rev 4 (3.8 m/s^2) was
  computed at the walking trigger, when no arm can see the pedestrian; at detection it was ~10 m/s^2.
- CARLA's walker needs ~0.7 s to reach 1.6 m/s (measured ramp ~2.4 m/s^2): 0.5 m lag (V7 fail).
  Town01 lane width is 4.0 m.
- Exogenous score: fixed, online and clamp intervened on 10.8%, 10.5% and 10.3% of normal pre-event steps,
  matching tau = 0.10 (calibration validity check passes). Full score: fixed 49%, clamp 37%.
Approved change (crossing only):
A8.1 Criticality at detection: the trigger is set so that, when the pedestrian enters the ego's path
     (lateral distance <= ego half-width + pedestrian half-size + 0.5 m), an unsupervised ego at cruise speed
     is v/(2 a_req) = 1.74 s from the crossing line (24.1 m), i.e. a_req = 4.0 m/s^2 at path entry. The
     unsupervised ego then arrives while the pedestrian is about 1 m past the centre line and still in the
     path (it leaves 2.19 s after entering), so the conflict is real.
A8.2 The pedestrian script includes the measured start-up acceleration (2.4 m/s^2) for both the trigger time
     and the V7 adherence check.
A8.3 Onset of the crossing = the pedestrian's path entry (as the cut-in's lane entry); a_req is computed there
     from the measured longitudinal gap.
This replaces the rev 4 synchronisation rule (pedestrian centre on the ego's centre line at arrival).
