# Step 13 addendum A14: graded supervisory-to-brake interface in closed loop (R3-6)

## lead_brake_full (B0: binary 0.192936, graded 0.193043, graded + release limit 0.192882)

Seeds: all (50)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 0/50 | 50 | - | 1.88 | 0.000 | 0.000 | 0 | 0.00 | 20.5 |
| fixed | graded | 0/50 | 50 | - | 1.75 | 0.000 | 0.000 | 0 | 0.00 | 20.5 |
| fixed | graded + release limit | 0/50 | 50 | - | 1.72 | 0.000 | 0.000 | 0 | 0.00 | 20.5 |
| online | binary | 50/50 | 50 | 14.02 | 0.00 | 0.105 | 0.105 | 14 | 0.00 | 6.8 |
| online | graded | 50/50 | 50 | 13.97 | 0.00 | 0.004 | 0.000 | 0 | 0.00 | 6.7 |
| online | graded + release limit | 50/50 | 50 | 7.83 | 0.00 | 0.008 | 0.000 | 0 | 0.00 | 7.2 |
| clamp | binary | 0/50 | 50 | - | 3.48 | 0.225 | 0.225 | 10 | 0.19 | 20.5 |
| clamp | graded | 0/50 | 50 | - | 1.82 | 0.004 | 0.000 | 0 | 0.00 | 20.5 |
| clamp | graded + release limit | 0/50 | 50 | - | 1.74 | 0.008 | 0.000 | 0 | 0.00 | 20.2 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 0 vs 0, p = 1; online graded + release limit vs binary: 0 vs 0, p = 1; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 50, p = 1.78e-15; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 50, p = 1.78e-15; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

## lead_brake_exo (B0: binary 0.178148, graded 0.178155, graded + release limit 0.178051)

Seeds: all (50)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 0/50 | 50 | - | 1.92 | 0.000 | 0.000 | 0 | 0.00 | 20.5 |
| fixed | graded | 0/50 | 50 | - | 1.89 | 0.000 | 0.000 | 0 | 0.00 | 20.5 |
| fixed | graded + release limit | 0/50 | 50 | - | 1.80 | 0.000 | 0.000 | 0 | 0.00 | 20.5 |
| online | binary | 50/50 | 50 | 13.95 | 0.00 | 0.100 | 0.100 | 20 | 0.00 | 3.8 |
| online | graded | 50/50 | 50 | 13.91 | 0.00 | 0.004 | 0.000 | 0 | 0.00 | 1.2 |
| online | graded + release limit | 50/50 | 50 | 13.95 | 0.00 | 0.007 | 0.000 | 0 | 0.00 | 3.0 |
| clamp | binary | 0/50 | 50 | - | 2.00 | 0.100 | 0.100 | 20 | 0.00 | 20.5 |
| clamp | graded | 0/50 | 50 | - | 1.68 | 0.004 | 0.000 | 0 | 0.00 | 20.5 |
| clamp | graded + release limit | 0/50 | 50 | - | 1.71 | 0.007 | 0.000 | 0 | 0.00 | 20.5 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 0 vs 0, p = 1; online graded + release limit vs binary: 0 vs 0, p = 1; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 50, p = 1.78e-15; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 50, p = 1.78e-15; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

## cut_in_full (B0: binary 0.060772, graded 0.060900, graded + release limit 0.060860)

Seeds: all (50)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 0/50 | 36 | - | 0.64 | 0.014 | 0.014 | 1 | 0.00 | 20.5 |
| fixed | graded | 0/50 | 38 | - | 0.64 | 0.014 | 0.014 | 1 | 0.00 | 20.5 |
| fixed | graded + release limit | 0/50 | 37 | - | 0.64 | 0.014 | 0.014 | 1 | 0.00 | 20.5 |
| online | binary | 50/50 | 50 | 12.53 | 0.00 | 0.119 | 0.119 | 16 | 0.00 | 7.6 |
| online | graded | 50/50 | 50 | 12.62 | 0.00 | 0.019 | 0.026 | 3 | 0.00 | 7.6 |
| online | graded + release limit | 0/50 | 50 | - | 0.63 | 0.026 | 0.019 | 2 | 0.00 | 7.6 |
| clamp | binary | 0/50 | 0 | - | - | 0.436 | 0.436 | 77 | 0.90 | 0.0 |
| clamp | graded | 0/50 | 38 | - | 0.64 | 0.019 | 0.019 | 2 | 0.00 | 20.5 |
| clamp | graded + release limit | 0/50 | 38 | - | 0.64 | 0.027 | 0.028 | 4 | 0.00 | 20.1 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 0 vs 0, p = 1; online graded + release limit vs binary: 0 vs 50, p = 1.78e-15; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 50, p = 1.78e-15; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 0, p = 1; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

## cut_in_exo (B0: binary 0.044838, graded 0.044838, graded + release limit 0.044842)

Seeds: all (50)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 0/50 | 50 | - | 0.64 | 0.014 | 0.014 | 1 | 0.00 | 20.5 |
| fixed | graded | 0/50 | 50 | - | 0.63 | 0.014 | 0.014 | 1 | 0.00 | 20.5 |
| fixed | graded + release limit | 0/50 | 50 | - | 0.64 | 0.014 | 0.014 | 1 | 0.00 | 20.5 |
| online | binary | 50/50 | 50 | 12.83 | 0.00 | 0.114 | 0.114 | 22 | 0.00 | 7.4 |
| online | graded | 50/50 | 50 | 13.35 | 0.00 | 0.019 | 0.014 | 1 | 0.00 | 7.3 |
| online | graded + release limit | 0/50 | 50 | - | 0.63 | 0.025 | 0.014 | 1 | 0.00 | 7.4 |
| clamp | binary | 0/50 | 50 | - | 0.61 | 0.114 | 0.114 | 22 | 0.00 | 20.5 |
| clamp | graded | 0/50 | 50 | - | 0.61 | 0.019 | 0.014 | 1 | 0.00 | 20.5 |
| clamp | graded + release limit | 0/50 | 50 | - | 0.63 | 0.025 | 0.014 | 1 | 0.00 | 20.5 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 0 vs 0, p = 1; online graded + release limit vs binary: 0 vs 50, p = 1.78e-15; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 50, p = 1.78e-15; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 0, p = 1; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

## crossing_full (B0: binary 0.059626, graded 0.059687, graded + release limit 0.059706)

Seeds: all (50)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 1/50 | 13 | 7.28 | 1.56 | 0.499 | 0.499 | 72 | 0.87 | 8.7 |
| fixed | graded | 1/50 | 14 | 7.85 | 1.56 | 0.454 | 0.482 | 64 | 0.72 | 20.5 |
| fixed | graded + release limit | 1/50 | 15 | 7.28 | 1.56 | 0.811 | 0.848 | 6 | 0.84 | 14.4 |
| online | binary | 11/50 | 40 | 14.03 | 0.00 | 0.107 | 0.107 | 16 | 0.00 | 7.6 |
| online | graded | 16/50 | 40 | 13.99 | 0.00 | 0.008 | 0.009 | 2 | 0.00 | 7.5 |
| online | graded + release limit | 1/50 | 40 | 7.66 | 0.81 | 0.016 | 0.050 | 2 | 0.00 | 7.6 |
| clamp | binary | 0/50 | 0 | - | - | 0.425 | 0.425 | 74 | 0.88 | 0.0 |
| clamp | graded | 1/50 | 24 | 7.28 | 1.57 | 0.151 | 0.231 | 14 | 0.00 | 20.5 |
| clamp | graded + release limit | 1/50 | 19 | 7.23 | 1.56 | 0.516 | 0.517 | 7 | 0.71 | 20.0 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 10 vs 5, p = 0.302; online graded + release limit vs binary: 0 vs 10, p = 0.00195; clamp graded vs binary: 1 vs 0, p = 1; clamp graded + release limit vs binary: 1 vs 0, p = 1; clamp vs online, both graded: 0 vs 15, p = 6.1e-05; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 0, p = 1; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

Seeds: valid (39)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 0/39 | 12 | - | 1.56 | 0.493 | 0.493 | 80 | 0.87 | 19.9 |
| fixed | graded | 0/39 | 13 | - | 1.56 | 0.462 | 0.498 | 71 | 0.72 | 20.5 |
| fixed | graded + release limit | 0/39 | 14 | - | 1.56 | 0.805 | 0.845 | 7 | 0.83 | 20.5 |
| online | binary | 10/39 | 39 | 14.04 | 0.00 | 0.107 | 0.107 | 15 | 0.00 | 7.6 |
| online | graded | 15/39 | 39 | 14.00 | 0.00 | 0.008 | 0.009 | 2 | 0.00 | 7.5 |
| online | graded + release limit | 0/39 | 39 | - | 0.81 | 0.016 | 0.050 | 2 | 0.00 | 7.6 |
| clamp | binary | 0/39 | 0 | - | - | 0.425 | 0.425 | 74 | 0.88 | 0.0 |
| clamp | graded | 0/39 | 23 | - | 1.57 | 0.162 | 0.245 | 15 | 0.00 | 20.5 |
| clamp | graded + release limit | 0/39 | 18 | - | 1.57 | 0.684 | 0.716 | 7 | 0.70 | 20.5 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 10 vs 5, p = 0.302; online graded + release limit vs binary: 0 vs 10, p = 0.00195; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 15, p = 6.1e-05; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 0, p = 1; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

## crossing_exo (B0: binary 0.043309, graded 0.043296, graded + release limit 0.043354)

Seeds: all (50)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 1/50 | 27 | 7.25 | 1.56 | 0.047 | 0.047 | 1 | 0.00 | 20.5 |
| fixed | graded | 1/50 | 40 | 7.25 | 1.58 | 0.010 | 0.039 | 1 | 0.00 | 20.5 |
| fixed | graded + release limit | 1/50 | 40 | 7.28 | 1.58 | 0.012 | 0.045 | 1 | 0.00 | 20.5 |
| online | binary | 34/50 | 40 | 13.84 | 0.00 | 0.102 | 0.102 | 23 | 0.00 | 7.1 |
| online | graded | 39/50 | 40 | 13.82 | 0.00 | 0.006 | 0.005 | 1 | 0.00 | 6.6 |
| online | graded + release limit | 1/50 | 40 | 8.28 | 0.50 | 0.007 | 0.005 | 1 | 0.00 | 7.3 |
| clamp | binary | 1/50 | 40 | 8.32 | 1.57 | 0.105 | 0.105 | 22 | 0.00 | 19.3 |
| clamp | graded | 1/50 | 40 | 7.28 | 1.56 | 0.007 | 0.005 | 1 | 0.00 | 20.5 |
| clamp | graded + release limit | 1/50 | 40 | 7.28 | 1.58 | 0.007 | 0.015 | 1 | 0.00 | 20.5 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 5 vs 0, p = 0.0625; online graded + release limit vs binary: 0 vs 33, p = 2.33e-10; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 38, p = 7.28e-12; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 0, p = 1; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

Seeds: valid (39)

| Arm | Interface | Collisions | Reached | Impact speed (median) | Min in-path TTC after onset (median) | Pre-event mean brake command (median) | Pre-event share brake > 0.1 (median) | Pre-event brake applications (median) | Pre-event standstill share (median) | Max decel (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| fixed | binary | 0/39 | 26 | - | 1.57 | 0.049 | 0.049 | 1 | 0.00 | 20.5 |
| fixed | graded | 0/39 | 39 | - | 1.58 | 0.012 | 0.045 | 1 | 0.00 | 20.5 |
| fixed | graded + release limit | 0/39 | 39 | - | 1.58 | 0.015 | 0.059 | 1 | 0.00 | 20.5 |
| online | binary | 33/39 | 39 | 13.85 | 0.00 | 0.103 | 0.103 | 23 | 0.00 | 7.2 |
| online | graded | 38/39 | 39 | 13.83 | 0.00 | 0.007 | 0.005 | 1 | 0.00 | 6.6 |
| online | graded + release limit | 0/39 | 39 | - | 0.50 | 0.007 | 0.005 | 1 | 0.00 | 7.3 |
| clamp | binary | 0/39 | 39 | - | 1.57 | 0.105 | 0.105 | 22 | 0.00 | 19.4 |
| clamp | graded | 0/39 | 39 | - | 1.56 | 0.007 | 0.005 | 1 | 0.00 | 20.5 |
| clamp | graded + release limit | 0/39 | 39 | - | 1.58 | 0.007 | 0.012 | 1 | 0.00 | 20.5 |

Exact McNemar (collisions, same seeds): fixed graded vs binary: 0 vs 0, p = 1; fixed graded + release limit vs binary: 0 vs 0, p = 1; online graded vs binary: 5 vs 0, p = 0.0625; online graded + release limit vs binary: 0 vs 33, p = 2.33e-10; clamp graded vs binary: 0 vs 0, p = 1; clamp graded + release limit vs binary: 0 vs 0, p = 1; clamp vs online, both graded: 0 vs 38, p = 7.28e-12; clamp vs fixed, both graded: 0 vs 0, p = 1; clamp vs online, both graded + release limit: 0 vs 0, p = 1; clamp vs fixed, both graded + release limit: 0 vs 0, p = 1

