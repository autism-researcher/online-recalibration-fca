# Step 7c: pedestrian-crossing trace (30 seeds x 4 arms; recorded with the first trace script, no lateral fields)

Collisions: fixed 0/30, online 0/30, clamp 0/30, AEB 0/30 (submitted run: 0 for all arms).
Pedestrian: standing (0 m/s) until t = 8 s, then walking at 1.6 m/s.

Ego reaching the pedestrian's longitudinal position (bounding-box bumper gap <= 0):
* online: 30/30 seeds, first at t = 0.20-1.40 s (median 0.60 s), at median 10.04 m/s, i.e. while the
  pedestrian is still standing, about 7 s before the crossing starts;
* fixed: 1/30 (t = 16.70 s, ego stopped); clamp: 1/30 (t = 16.10 s, ego stopped);
  AEB: 2/30 (t = 10.15 and 12.65 s, ego stopped).
Without lateral data this trace cannot show how far to the side the standing pedestrian was when the
online ego passed; a re-run with step07b_carla_trace_all_v2.py records that.
