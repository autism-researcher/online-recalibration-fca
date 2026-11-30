# Step 7 (R3-10): fixed-TTC AEB collisions in the lead-braking scenario

Source: per-seed summary logs (one row per seed; no per-tick trace).

## cs_lead_b.csv

| arm | seeds | collisions | max DRAC in collision seeds (m/s^2) | median max DRAC, no-collision seeds | seeds with min TTC = 0 |
|---|---|---|---|---|---|
| fixed | 30 | 0 | - | 0.00 | 1 |
| online | 30 | 27 | median 108.7, range 77.7-434.5 | 125.94 | 30 |
| clamp | 30 | 0 | - | 0.52 | 1 |
| aeb | 30 | 2 | seed 20: 1.02, seed 27: 0.97 | 0.90 | 27 |

## cs_cut_b.csv

| arm | seeds | collisions | max DRAC in collision seeds (m/s^2) | median max DRAC, no-collision seeds | seeds with min TTC = 0 |
|---|---|---|---|---|---|
| fixed | 30 | 0 | - | 0.00 | 2 |
| online | 30 | 15 | median 147.4, range 80.7-437.1 | 159.00 | 30 |
| clamp | 30 | 0 | - | 0.59 | 6 |
| aeb | 30 | 0 | - | 1.29 | 30 |

## cs_cross_b.csv

| arm | seeds | collisions | max DRAC in collision seeds (m/s^2) | median max DRAC, no-collision seeds | seeds with min TTC = 0 |
|---|---|---|---|---|---|
| fixed | 30 | 0 | - | 0.00 | 1 |
| online | 30 | 0 | - | 157.44 | 30 |
| clamp | 30 | 0 | - | 0.42 | 2 |
| aeb | 30 | 0 | - | 0.82 | 27 |

