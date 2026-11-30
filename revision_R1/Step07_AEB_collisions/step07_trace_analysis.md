# Step 7: per-tick AEB trace, lead-braking scenario (re-run)

Seeds: 30; collisions: 5; TTC cap in the trace: 8 s.

Hypothesis: contact follows a brake release at near-standstill (closing <= 0.1 m/s, TTC at its cap) and renewed throttle.

Collisions consistent with the hypothesis: 0 of 5.

| seed | collision | brake releases after trigger | ego speed at contact / closest approach (m/s) | AEB on at that tick | last release: closing (m/s), TTC (s), gap (m), speed (m/s) | after release: max throttle, max speed (m/s), seconds to contact | fits |
|---|---|---|---|---|---|---|---|
| 0 | no | 0 | 0.00 | yes | - | - | no |
| 1 | no | 0 | 0.00 | yes | - | - | no |
| 2 | no | 0 | 0.00 | yes | - | - | no |
| 3 | yes | 0 | 0.07 | yes | - | - | no |
| 4 | no | 14 | 0.00 | yes | 0.00, 8.00, 0.01, 0.00 | 0.70, 0.22, 0.15 | yes |
| 5 | yes | 0 | 2.18 | yes | - | - | no |
| 6 | no | 0 | 0.00 | yes | - | - | no |
| 7 | no | 1 | 0.00 | yes | 0.08, 8.00, 0.09, 2.29 | 0.70, 2.29, 0.35 | yes |
| 8 | no | 0 | 0.01 | yes | - | - | no |
| 9 | no | 42 | 0.24 | yes | 0.00, 8.00, 0.40, 0.00 | 0.70, 0.24, 0.10 | yes |
| 10 | no | 0 | 0.00 | yes | - | - | no |
| 11 | no | 2 | 0.00 | yes | - | - | no |
| 12 | no | 0 | 0.01 | yes | - | - | no |
| 13 | no | 49 | 0.00 | yes | 0.00, 8.00, 0.00, 0.00 | 0.70, 0.25, 0.15 | yes |
| 14 | no | 40 | 0.10 | yes | 0.00, 8.00, 0.00, 0.00 | 0.70, 0.10, 0.05 | yes |
| 15 | yes | 0 | 2.03 | yes | - | - | no |
| 16 | no | 20 | 1.94 | yes | - | - | no |
| 17 | no | 0 | 0.00 | yes | - | - | no |
| 18 | no | 0 | 0.00 | yes | - | - | no |
| 19 | yes | 0 | 0.00 | yes | - | - | no |
| 20 | no | 0 | 0.00 | yes | - | - | no |
| 21 | no | 76 | 0.25 | yes | 0.00, 8.00, 0.14, 0.00 | 0.70, 0.25, 0.10 | yes |
| 22 | no | 62 | 0.00 | yes | 0.00, 8.00, 0.01, 0.00 | 0.70, 0.24, 0.15 | yes |
| 23 | no | 0 | 0.14 | yes | - | - | no |
| 24 | no | 0 | 0.01 | yes | - | - | no |
| 25 | no | 28 | 2.21 | yes | - | - | no |
| 26 | yes | 0 | 1.47 | yes | - | - | no |
| 27 | no | 21 | 0.00 | yes | -0.00, 8.00, 0.00, 0.00 | 0.70, 0.11, 0.15 | yes |
| 28 | no | 61 | 0.00 | no | 0.00, 8.00, 0.13, 0.00 | 0.70, 0.00, 0.00 | yes |
| 29 | no | 2 | 0.01 | yes | - | - | no |
