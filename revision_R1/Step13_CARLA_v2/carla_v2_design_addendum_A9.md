# Addendum A9 (26 Nov 2026): crossing pilot 3 (after A8)

Pilot (crossing, Town01, seed 0; full 18339520..., exo f5ecedeb...):
- No supervisor: collision at 10.75 s with a_req 4.10 m/s^2 at path entry; pedestrian adherence 0.031 m. Pass.
- AEB: braked at path entry (TTC 1.69 s) and stopped; no collision.
- Exogenous score: pre-event intervention fixed 9.4%, online 10.4%, clamp 10.3% (tau = 0.10).
  Online released mid-conflict (effective boundary rose from 0.37 to 0.48 while the risk stayed 0.35-0.44),
  re-accelerated to 14.1 m/s and struck the pedestrian at 13.8 m/s (geometric overlap 6.4 cm, left front);
  the CARLA collision sensor did NOT register it (COLLISION_DETECTION_DISAGREEMENT, investigated: genuine
  contact, counted as a collision). Clamp, fixed and AEB stopped without contact.
- Full score: fixed and clamp braked before the event (49.5%, 36%) and did not reach it (A6, reported).
- V7 showed 4-13 m in arms that stopped: after the conflict the pedestrian walked on and was blocked at the
  far kerb while the script continued. Fix A9.1: script adherence (V7) is checked only within the conflict
  window (before resolution and before contact), for vehicles and the pedestrian.
