# Addendum A7 (26 Nov 2026): crossing pilot 1 findings and fixes (mechanical)

Pilot (crossing, Town01, seed 0; config sha256 ec312d29...):
- Calibration: B0 = 0.0588 (1,200 samples). Calibration seed 1002, point 166: pedestrian spawn failed; the next
  point of the fixed order (56) was used and the failure logged (harness change: failed calibration drives
  are logged and skipped instead of crashing).
- BUG: none, online and AEB were classified post_resolution_contact. Onset of the crossing is the
  pedestrian's trigger, when it is still outside the ego's path, so the rule "hazard out of path" resolved
  the conflict at once. Fix A7.1: "out of path" ends the conflict only after the hazard has been in the
  ego's path since onset; "closing <= 0" counts only while the hazard is in path; ego stopped unchanged.
- V7 was not computed for the pedestrian (dev = 0.000). Fix A7.2: the pedestrian's measured position is
  compared every tick (after settling, before contact) with its scripted straight walk at 1.6 m/s from its
  start point.
- Fixed and clamp did not reach the event (pre-event intervention 48.5% and 37.5%); same self-reinforcing
  braking as in Town04 with the full score (A6); reported, not tuned.
