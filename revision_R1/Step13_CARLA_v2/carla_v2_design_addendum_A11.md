# Addendum A11 (26 Nov 2026): analysis script and braking stress test, written during the full run and
# before any full-run result was seen

step13_analyze.py (standard library only) implements the pre-specified analysis of the freeze record.
Tested on the pilot data. Clarifications fixed before seeing any full-run result:
- V1 uses each hazard's scripted cruise speed: lead >= 12.89 m/s, cut-in car >= 7.33 m/s (rev 4 wrote
  ">= 10 m/s", which dated from rev 3 when the cut-in car drove at 11.11 m/s).
- V2 reads the hazard's lateral offset just before the cut-in (longitudinal gap <= 12 m), not at the first
  tick, where the 75 m distance amplifies small heading differences.
- Minimum TTC and maximum DRAC are taken from the tick logs within the conflict window (from onset, hazard in
  path, before contact).
- Statistics: exact Clopper-Pearson CIs and exact McNemar tests, implemented without SciPy (checked against
  the submitted paper's intervals: 0/30 -> [0, 0.12], 27/30 -> [0.73, 0.98], 15/30 -> [0.31, 0.69]).

carla_v2_brake_test.py implements the supplementary stress test (design rev 4) without changing the frozen
harness (it imports its functions):
- B1: braking characterisation at 2, 5, 10, 13.89 m/s, 3 repetitions, deceleration per 1 m/s speed bin.
- B2: lead at a constant 2.0 m/s, initial gap 15 m; ego 5 or 10 m/s; brake 1.0 or 0.5; delay 0 or 0.2 s;
  arms fixed, online, clamp, AEB; seeds 0-19. Standstill hold OFF (studies the creep mechanism). Supervisors
  use the B0 and slow-window samples of the main lead-braking calibration (full score). Brake-release cycles
  after the first stop are counted.
