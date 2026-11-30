# Step 13 addendum A13: actuation filters in closed loop (R3-6)

## lead_brake_full (B0: unfiltered 0.192936, min-on 0.5 s 0.192926, moving avg 0.55 s 0.192879)

Seeds: all (50)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 50/50 | 50 | 14.02 | 6.46 | 0.100 | 19 |
| online | min-on 0.5 s | 0/50 | 50 | - | 8.00 | 0.653 | 26 |
| online | moving avg 0.55 s | 0/50 | 50 | - | 8.00 | 0.662 | 24 |
| clamp | unfiltered | 0/50 | 50 | - | 3.64 | 0.094 | 11 |
| clamp | min-on 0.5 s | 0/50 | 50 | - | 4.17 | 0.178 | 4 |
| clamp | moving avg 0.55 s | 0/50 | 50 | - | 4.01 | 0.200 | 4 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 50, p = 1.78e-15; online moving avg 0.55 s vs unfiltered: 0 vs 50, p = 1.78e-15; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

## lead_brake_exo (B0: unfiltered 0.178148, min-on 0.5 s 0.178144, moving avg 0.55 s 0.178146)

Seeds: all (50)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 50/50 | 50 | 13.95 | 8.00 | 0.100 | 29 |
| online | min-on 0.5 s | 0/50 | 50 | - | 8.00 | 0.838 | 8 |
| online | moving avg 0.55 s | 0/50 | 50 | - | 8.00 | 0.881 | 9 |
| clamp | unfiltered | 0/50 | 50 | - | 8.00 | 0.100 | 23 |
| clamp | min-on 0.5 s | 0/50 | 50 | - | 8.00 | 0.838 | 8 |
| clamp | moving avg 0.55 s | 0/50 | 50 | - | 8.00 | 0.881 | 9 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 50, p = 1.78e-15; online moving avg 0.55 s vs unfiltered: 0 vs 50, p = 1.78e-15; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

## cut_in_full (B0: unfiltered 0.060772, min-on 0.5 s 0.060806, moving avg 0.55 s 0.060940)

Seeds: all (50)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 50/50 | 50 | 12.53 | 0.66 | 0.110 | 18 |
| online | min-on 0.5 s | 0/50 | 0 | - | - | 0.672 | 27 |
| online | moving avg 0.55 s | 0/50 | 0 | - | - | 0.708 | 26 |
| clamp | unfiltered | 0/50 | 0 | - | - | 0.393 | 77 |
| clamp | min-on 0.5 s | 0/50 | 0 | - | - | 0.730 | 26 |
| clamp | moving avg 0.55 s | 0/50 | 0 | - | - | 0.745 | 24 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 50, p = 1.78e-15; online moving avg 0.55 s vs unfiltered: 0 vs 50, p = 1.78e-15; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

## cut_in_exo (B0: unfiltered 0.044838, min-on 0.5 s 0.044831, moving avg 0.55 s 0.044829)

Seeds: all (50)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 50/50 | 50 | 12.83 | 0.66 | 0.115 | 26 |
| online | min-on 0.5 s | 0/50 | 0 | - | - | 1.000 | 4 |
| online | moving avg 0.55 s | 0/50 | 0 | - | - | 1.000 | 2 |
| clamp | unfiltered | 0/50 | 50 | - | 0.66 | 0.115 | 24 |
| clamp | min-on 0.5 s | 0/50 | 0 | - | - | 1.000 | 4 |
| clamp | moving avg 0.55 s | 0/50 | 0 | - | - | 1.000 | 2 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 50, p = 1.78e-15; online moving avg 0.55 s vs unfiltered: 0 vs 50, p = 1.78e-15; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

## crossing_full (B0: unfiltered 0.059626, min-on 0.5 s 0.059630, moving avg 0.55 s 0.059833)

Seeds: all (50)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 11/50 | 40 | 14.03 | 1.72 | 0.098 | 25 |
| online | min-on 0.5 s | 0/50 | 0 | - | - | 0.670 | 26 |
| online | moving avg 0.55 s | 0/50 | 0 | - | - | 0.709 | 26 |
| clamp | unfiltered | 0/50 | 0 | - | - | 0.378 | 74 |
| clamp | min-on 0.5 s | 0/50 | 0 | - | - | 0.716 | 26 |
| clamp | moving avg 0.55 s | 0/50 | 0 | - | - | 0.741 | 24 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 11, p = 0.000977; online moving avg 0.55 s vs unfiltered: 0 vs 11, p = 0.000977; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

Seeds: valid (39)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 10/39 | 39 | 14.04 | 1.72 | 0.097 | 24 |
| online | min-on 0.5 s | 0/39 | 0 | - | - | 0.670 | 26 |
| online | moving avg 0.55 s | 0/39 | 0 | - | - | 0.705 | 26 |
| clamp | unfiltered | 0/39 | 0 | - | - | 0.378 | 74 |
| clamp | min-on 0.5 s | 0/39 | 0 | - | - | 0.720 | 26 |
| clamp | moving avg 0.55 s | 0/39 | 0 | - | - | 0.743 | 24 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 10, p = 0.00195; online moving avg 0.55 s vs unfiltered: 0 vs 10, p = 0.00195; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

## crossing_exo (B0: unfiltered 0.043309, min-on 0.5 s 0.043292, moving avg 0.55 s 0.043315)

Seeds: all (50)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 34/50 | 40 | 13.84 | 1.69 | 0.101 | 29 |
| online | min-on 0.5 s | 0/50 | 0 | - | - | 1.000 | 4 |
| online | moving avg 0.55 s | 0/50 | 0 | - | - | 1.000 | 2 |
| clamp | unfiltered | 1/50 | 40 | 8.32 | 1.70 | 0.101 | 24 |
| clamp | min-on 0.5 s | 0/50 | 1 | - | 2.25 | 1.000 | 4 |
| clamp | moving avg 0.55 s | 0/50 | 1 | - | 2.67 | 1.000 | 2 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 34, p = 1.16e-10; online moving avg 0.55 s vs unfiltered: 0 vs 34, p = 1.16e-10; clamp min-on 0.5 s vs unfiltered: 0 vs 1, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 1, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

Seeds: valid (39)

| Arm | Filter | Collisions | Reached | Impact speed (median) | TTC at first non-zero brake command after onset (median) | Pre-event rate (median) | Brake applications per episode (median) |
|---|---|---|---|---|---|---|---|
| online | unfiltered | 33/39 | 39 | 13.85 | 1.69 | 0.101 | 28 |
| online | min-on 0.5 s | 0/39 | 0 | - | - | 1.000 | 4 |
| online | moving avg 0.55 s | 0/39 | 0 | - | - | 1.000 | 2 |
| clamp | unfiltered | 0/39 | 39 | - | 1.70 | 0.101 | 23 |
| clamp | min-on 0.5 s | 0/39 | 1 | - | 2.25 | 1.000 | 4 |
| clamp | moving avg 0.55 s | 0/39 | 1 | - | 2.67 | 1.000 | 2 |

Exact McNemar (collisions, same seeds): online min-on 0.5 s vs unfiltered: 0 vs 33, p = 2.33e-10; online moving avg 0.55 s vs unfiltered: 0 vs 33, p = 2.33e-10; clamp min-on 0.5 s vs unfiltered: 0 vs 0, p = 1; clamp moving avg 0.55 s vs unfiltered: 0 vs 0, p = 1; clamp vs online, both min-on 0.5 s: 0 vs 0, p = 1; clamp vs online, both moving avg 0.55 s: 0 vs 0, p = 1

