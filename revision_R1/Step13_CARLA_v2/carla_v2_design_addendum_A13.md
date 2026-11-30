# Addendum A13 (26 Nov 2026): actuation filters against chattering, for R3-6

## Reviewer question
R3-6: how does I_t = 1 map to actuator commands, and how is chattering avoided?
Step 17 showed that the binary signal of the online and clamp arms chatters (offline 86-107 switches per
minute, mostly single-tick pulses; CARLA 11-77 brake applications per 22 s episode for the clamp), but not
during danger episodes. The IV 2027 supervisory law uses a 0.55 s moving-average filter. Open question: does
an anti-chattering filter change the closed-loop outcome, in particular through delay at conflict onset?

## What is run
- Frozen harness carla_v2_scenarios.py (sha256 e0b89cd2...a458a), unchanged, through the wrapper
  carla_v2_filter_arm.py, which checks the sha and inserts a filter between the supervisor's decision and
  the brake for the online and clamp arms. The supervisors themselves are unchanged and still learn from their
  own unfiltered decision.
- Filters (fixed before running):
  - minimum on-time: after any I_t = 1, full brake for at least 0.5 s (10 ticks); no onset delay;
  - moving average (the IV 2027 filter element): brake level = mean of I_t over the last 0.55 s (11 ticks),
    graded 0..1; a sustained intervention reaches full brake after 0.55 s.
- Standstill: at speed < 0.1 m/s any brake command is full brake (as in the frozen harness), so the graded
  moving-average level never weakens the standstill hold. The hold logic itself is unchanged; it sees the
  filtered command as the supervisor's command.
- gamma = 0.05, m = 0.02, tau = 0.10; replicate A; full and exogenous score; 3 scenarios; seeds 0-49.
  2 filters x 2 scores x 3 scenarios x 2 arms x 50 seeds = 1,200 episodes (run_filter_step13.bat).
- Unfiltered reference: the frozen full run (full_*_A and full_*_A_exo).

## Pre-specified analysis (stated before the run)
1. Consistency: B0 per scenario and score is reported beside the frozen B0 (CARLA run-to-run variation of the
   same size as replicate A vs B is expected; see A12).
2. Primary: clamp collisions with each filter vs unfiltered, same seeds, exact McNemar, per scenario and score
   (crossing: 39 valid seeds and all 50).
3. Online with each filter vs unfiltered; clamp vs online under the same filter.
4. Secondary: reached conflict, impact speed, TTC at the first non-zero brake command after onset (for the
   moving average this can be a light brake level), pre-event rate (note: in
   this run it counts the FILTERED command, so it is not comparable to tau), brake applications per episode
   (chattering), from supervisor start.
5. Whatever the outcome, it is reported. If a filter causes collisions, the paper states that the actuation
   interface must be validated together with the boundary; if not, the paper states that the tested filters
   remove chattering without changing the outcome in these scenarios.

## Code review before the run (26 Nov 2026)
- FilteredSup exposes the inner supervisor's fast boundary as B, so the B_fast log column is not NaN.
- Every episode starts with the frozen brake level (HARD_BRAKE = 1.0).
- Unit checks (mock supervisor): minimum on-time gives exactly 10 ticks of full brake after a single pulse; the
  moving average gives 11 ticks at 1/11 after a single pulse and reaches 1.0 after 11 sustained ticks; the
  standstill rule applies full brake at speed < 0.1 m/s and restores the filtered level afterwards.
- The analysis script was dry-run on existing tick and summary files to check parsing.
