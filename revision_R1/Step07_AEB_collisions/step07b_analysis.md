# Step 7b: all-arms per-tick trace (120 episodes)

## Q1 Collisions by arm and phase

| arm | episodes | collisions | warm-up | lead driving | lead braking | ego speed at contact (median, range) m/s | lead speed at contact (median) m/s |
|---|---|---|---|---|---|---|---|
| fixed | 30 | 0 | 0 | 0 | 0 | - | - |
| online | 30 | 27 | 0 | 27 | 0 | 9.68 (9.08-10.06) | 1.04 |
| clamp | 30 | 0 | 0 | 0 | 0 | - | - |
| aeb | 30 | 4 | 0 | 0 | 4 | 2.20 (1.21-2.40) | 0.19 |

## Q2 Lead (hazard) speed by phase, all arms and seeds (m/s)

| phase | median | 90th percentile | max |
|---|---|---|---|
| warm-up | 0.00 | 0.18 | 2.45 |
| lead driving | 2.13 | 5.70 | 8.12 |
| lead braking | 0.00 | 1.89 | 8.02 |

## Q3 Full brake commands: what reaches the vehicle and the resulting deceleration

Ticks with commanded brake = 1.0 and ego speed > 0.5 m/s, before any collision.

| arm | bumper gap | ticks | applied brake (min / median) | hand brake on | longitudinal acceleration median (m/s^2) | 10th-90th percentile |
|---|---|---|---|---|---|---|
| fixed | < 0.5 m | 0 | - | - | - | - |
| fixed | >= 2 m | 166 | 1.00 / 1.00 | 0 | 0.00 | -8.31 to 0.06 |
| online | < 0.5 m | 116 | 1.00 / 1.00 | 0 | -2.37 | -7.61 to -0.07 |
| online | >= 2 m | 447 | 0.00 / 1.00 | 0 | 1.93 | -0.08 to 3.21 |
| clamp | < 0.5 m | 1 | 1.00 / 1.00 | 0 | -10.49 | -10.49 to -10.49 |
| clamp | >= 2 m | 2177 | 0.00 / 1.00 | 0 | -3.84 | -15.86 to 2.51 |
| aeb | < 0.5 m | 461 | 0.00 / 1.00 | 0 | -2.34 | -10.99 to 2.56 |
| aeb | >= 2 m | 1406 | 0.00 / 1.00 | 0 | -2.37 | -4.69 to 2.59 |

## Q4 Harness gap versus bounding-box bumper gap

harness gap minus bumper gap (ticks with harness gap > 0): median -0.25 m, range -6.33 to 3.47 m.
