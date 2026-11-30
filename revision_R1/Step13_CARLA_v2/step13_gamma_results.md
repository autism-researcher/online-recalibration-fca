# Step 13 addendum A12: gamma = 0.002 in closed loop (R2-M7, R2-M8)

## lead_brake_full (B0 frozen 0.192936, A12 0.193033, equal: False; gamma 0.002)

Seeds: all (50)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 50/50 | 50 | 0.100 | 14.02 | 0.340 |
| clamp g0.05 | 0/50 | 50 | 0.094 | - | 0.002 |
| online g0.002 | 0/50 | 50 | 0.263 | - | 0.065 |
| clamp g0.002 | 0/50 | 50 | 0.278 | - | 0.002 |
| none | 50/50 | 50 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 50, p = 1.78e-15; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

## lead_brake_exo (B0 frozen 0.178148, A12 0.178046, equal: False; gamma 0.002)

Seeds: all (50)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 50/50 | 50 | 0.100 | 13.95 | 0.305 |
| clamp g0.05 | 0/50 | 50 | 0.100 | - | 0.020 |
| online g0.002 | 0/50 | 50 | 0.094 | - | 0.051 |
| clamp g0.002 | 0/50 | 50 | 0.094 | - | 0.030 |
| none | 50/50 | 50 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 50, p = 1.78e-15; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

## cut_in_full (B0 frozen 0.060772, A12 0.060929, equal: False; gamma 0.002)

Seeds: all (50)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 50/50 | 50 | 0.110 | 12.53 | 0.350 |
| clamp g0.05 | 0/50 | 0 | 0.393 | - | - |
| online g0.002 | 0/50 | 0 | 0.230 | - | - |
| clamp g0.002 | 0/50 | 0 | 0.399 | - | - |
| none | 50/50 | 50 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 50, p = 1.78e-15; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

## cut_in_exo (B0 frozen 0.044838, A12 0.044832, equal: False; gamma 0.002)

Seeds: all (50)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 50/50 | 50 | 0.115 | 12.83 | 0.260 |
| clamp g0.05 | 0/50 | 50 | 0.115 | - | 0.024 |
| online g0.002 | 0/50 | 50 | 0.120 | - | 0.087 |
| clamp g0.002 | 0/50 | 50 | 0.120 | - | 0.041 |
| none | 50/50 | 50 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 50, p = 1.78e-15; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

## crossing_full (B0 frozen 0.059626, A12 0.059674, equal: False; gamma 0.002)

Seeds: all (50)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 11/50 | 40 | 0.098 | 14.03 | 0.453 |
| clamp g0.05 | 0/50 | 0 | 0.378 | - | - |
| online g0.002 | 0/50 | 30 | 0.201 | - | 0.069 |
| clamp g0.002 | 0/50 | 0 | 0.385 | - | - |
| none | 40/50 | 40 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 11, p = 0.000977; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

Seeds: valid (39)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 10/39 | 39 | 0.097 | 14.04 | 0.450 |
| clamp g0.05 | 0/39 | 0 | 0.378 | - | - |
| online g0.002 | 0/39 | 29 | 0.225 | - | 0.070 |
| clamp g0.002 | 0/39 | 0 | 0.385 | - | - |
| none | 39/39 | 39 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 10, p = 0.00195; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

## crossing_exo (B0 frozen 0.043309, A12 0.043312, equal: False; gamma 0.002)

Seeds: all (50)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 34/50 | 40 | 0.101 | 13.84 | 0.385 |
| clamp g0.05 | 1/50 | 40 | 0.101 | 8.32 | 0.008 |
| online g0.002 | 1/50 | 40 | 0.098 | 8.11 | 0.077 |
| clamp g0.002 | 1/50 | 40 | 0.101 | 8.79 | 0.022 |
| none | 40/50 | 40 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 33, p = 2.33e-10; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

Seeds: valid (39)

| Arm | Collisions | Reached | Pre-event rate (median) | Impact speed (median) | Boundary rise in conflict (median) |
|---|---|---|---|---|---|
| online g0.05 | 33/39 | 39 | 0.101 | 13.85 | 0.385 |
| clamp g0.05 | 0/39 | 39 | 0.101 | - | 0.005 |
| online g0.002 | 0/39 | 39 | 0.098 | - | 0.077 |
| clamp g0.002 | 0/39 | 39 | 0.099 | - | 0.022 |
| none | 39/39 | 39 | 0.000 | 13.89 | - |

Exact McNemar (collisions, same seeds): online g0.002 vs online g0.05: 0 vs 33, p = 2.33e-10; online g0.002 vs clamp g0.05: 0 vs 0, p = 1; clamp g0.002 vs clamp g0.05: 0 vs 0, p = 1; online g0.002 vs clamp g0.002: 0 vs 0, p = 1

