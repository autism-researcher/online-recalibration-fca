# Addendum A5 (26 Nov 2026): cut-in pilot 2 findings and approved fixes

Pilot (cut-in, seed 0, A4 calibration; config sha256 4e44a1be...):
- B0 = 0.0441 from 1,200 normal-driving samples (range 0.040-0.047): steady CARLA cruising gives an almost
  constant risk, so the 90th percentile is meaningless.
- Start-up speed wobble (+-0.5 m/s, accel +-3 m/s^2) continued past the 1 s settling; risk reached 0.10-0.15
  and the fixed arm braked. Because the risk score contains the ego's own acceleration and jerk, braking at
  ~7 m/s^2 raised the risk to 0.10-0.23 (> B0), so the arm braked to a standstill (self-reinforcing braking).
  Fixed and clamp did not reach the conflict (pre-event intervention 50% and 40%).
- AEB avoided the cut-in (about 1.3 m behind) but, with no car-following behaviour, the cruise control kept
  aiming at 13.89 m/s behind the 8.33 m/s car; AEB then followed at 0.1-1 m for 10 s and touched it
  (geometric contact only). This is not part of the cut-in test.
- V7: deviation 0.41 m in all arms including fixed (no lane change), i.e. during start-up.
Approved fixes:
A5.1 Supervisors become active after 2.0 s of the 4 s warm-up (was 1.0 s); V7 excludes the settling period.
A5.2 Calibration drives use normal speed variation: cruise target 13.89 m/s plus two sinusoids, amplitude
     0.7 m/s each, periods 6 s and 11 s, random phases from the calibration seed (range about +-10%,
     acceleration up to about 1.1 m/s^2). Validity check: in the pilot the fixed boundary should intervene on
     roughly 10% of normal pre-event steps (tau = 0.10). This checks calibration, not collision outcomes.
A5.3 Conflict-window end (as in Euro NCAP AEB tests): after onset, the conflict is resolved once closing speed
     <= 0, or the hazard is out of the ego's path, or the ego has stopped, has held for 1.0 s. The ego's cruise
     target then becomes the hazard's speed (vehicles) or 13.89 m/s (pedestrian has left the path). Contacts
     after resolution are logged as post_resolution_contact and are not conflict collisions.
     COLLISION_DETECTION_DISAGREEMENT episodes are counted as collisions until investigated.
