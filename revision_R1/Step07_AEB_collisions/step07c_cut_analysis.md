# Step 7b: all-arms per-tick trace (120 episodes)

## Q1 Collisions by arm and phase

| arm | episodes | collisions | warm-up | lead driving | lead braking | ego speed at contact (median, range) m/s | lead speed at contact (median) m/s |
|---|---|---|---|---|---|---|---|
| fixed | 30 | 0 | 0 | 0 | 0 | - | - |
| online | 30 | 16 | 0 | 15 | 1 | 9.62 (9.23-10.91) | 1.05 |
| clamp | 30 | 0 | 0 | 0 | 0 | - | - |
| aeb | 30 | 0 | 0 | 0 | 0 | - | - |

## Q2 Lead (hazard) speed by phase, all arms and seeds (m/s)

| phase | median | 90th percentile | max |
|---|---|---|---|
| warm-up | 0.00 | 0.18 | 2.45 |
| lead driving | 2.63 | 3.37 | 10.81 |
| lead braking | 3.37 | 3.86 | 10.84 |

## Q3 Full brake commands: what reaches the vehicle and the resulting deceleration

Ticks with commanded brake = 1.0 and ego speed > 0.5 m/s, before any collision.

| arm | bumper gap | ticks | applied brake (min / median) | hand brake on | longitudinal acceleration median (m/s^2) | 10th-90th percentile |
|---|---|---|---|---|---|---|
| fixed | < 0.5 m | 0 | - | - | - | - |
| fixed | >= 2 m | 191 | 1.00 / 1.00 | 0 | 0.00 | -10.62 to 0.06 |
| online | < 0.5 m | 552 | 0.00 / 1.00 | 0 | -1.41 | -6.56 to 0.24 |
| online | >= 2 m | 462 | 0.00 / 1.00 | 0 | 1.90 | -0.42 to 3.28 |
| clamp | < 0.5 m | 4 | 1.00 / 1.00 | 0 | -13.29 | -24.49 to -12.54 |
| clamp | >= 2 m | 1754 | 0.00 / 1.00 | 0 | -4.42 | -23.67 to 2.11 |
| aeb | < 0.5 m | 1673 | 0.00 / 1.00 | 0 | -2.19 | -4.28 to 2.83 |
| aeb | >= 2 m | 1436 | 0.00 / 1.00 | 0 | -2.38 | -4.71 to 2.68 |

## Q4 Harness gap versus bounding-box bumper gap

harness gap minus bumper gap (ticks with harness gap > 0): median -0.25 m, range -10.14 to 3.21 m.

## Additional checks (cut-in)
* Hazard spawned in all 120 episodes.
* Online collision times (s): 0.20, 0.20, 0.25, 0.35, 0.35, 0.40, 0.40, 0.45, 0.45, 0.45, 0.45, 0.45, 0.50, 0.50, 0.50, 17.45.
  15 of 16 happen before the cut-in manoeuvre (scripted for t = 8.0-9.4 s); 1 after it.
* The trace logs only the longitudinal (along-heading) gap, not the lateral offset, so it cannot show
  whether the cut-in car was already in the ego's lane at those times (spawn fallback) or the ego drifted
  into the adjacent lane. It does show the ego hit it at 9.2-10.9 m/s while it moved at about 1 m/s.
