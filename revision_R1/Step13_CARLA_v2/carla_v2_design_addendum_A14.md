# Addendum A14 (27 Nov 2026): a graded supervisory-to-brake interface, for R3-6

Status: EXPLORATORY. Written before the run. Not pooled with the primary Step 13 outcomes.

## Reviewer question and why this test
R3-6 asks how I_t = 1 is turned into actuator commands. Step 17 showed that the binary signal chatters; A13
showed that time filters on the binary signal (0.5 s minimum on-time, 0.55 s moving average) turn the 10%
decision rate into braking on 65-100% of pre-event ticks. Step 18 showed that with the full score the clamp
locks up: the 10% budget forces braking in calm driving, full braking raises the score, and the cap stops the
boundary from escaping. Open question: does a graded command, scaled by how far the score exceeds the
boundary, keep the protection while removing calm-driving lock-up and chattering?

## Interface (fixed before running)
- Supervisors unchanged; they still learn from their own decision I_t = 1[R_t > B_t] (B_t = boundary used
  for the decision; for the clamp, B_eff). gamma = 0.05, m = 0.02, tau = 0.10.
- Exceedance level s_t = clip((R_t - B_t)/delta, 0, 1), delta = clip(IQR/2, 0.06, 0.18) of the 1,200 calibration
  scores (the IV 2027 scale rule). The calibration IQR is about 0.003-0.009 (cut-in: 0.0091 full, 0.0032 exogenous), so delta = 0.06 in every run.
- Blend (IV 2027 form): throttle = (1 - c_t) u_cruise, brake = c_t.
  - "grad": c_t = s_t.
  - "gradrl": c_t = max(s_t, c_{t-1} - 0.40 dt): onset immediate, release limited to 40%/s (the IV 2027 rate limit).
- Standstill: a non-zero command at speed < 0.1 m/s gives full brake, and the harness's standstill hold still
  gives full brake, both as in the frozen harness.
- Deviations from the IV 2027 law, decided before the run:
  1. Linear clip instead of the logistic s = 1/(1 + exp(-(R - B)/delta)). With delta = 0.06 the logistic gives
     s = 0.5 at R = B and about 0.42 at the calm score (R - B about -0.02), i.e. a 42% brake blend in calm
     cruising. The linear clip is zero below the boundary and saturates 0.06 above it; conflict scores
     (0.44-0.63) saturate at full brake.
  2. No 0.55 s filter (A13 already tested it on the binary signal) and no target-speed or headway modulation
     (the harness has no headway controller; the scenarios test emergency braking).
- Wrapper carla_v2_graded_arm.py runs the frozen harness carla_v2_scenarios.py (sha256 e0b89cd2...a458a)
  unchanged and checks the sha.

## Runs
2 interfaces x 2 scores (full, exogenous) x 3 scenarios x 3 arms (fixed, online, clamp) x seeds 0-49, replicate A
= 1,800 episodes (run_graded_step13.bat). Binary reference: the frozen full run (full_*_A, full_*_A_exo).

## Pre-specified analysis (step13_graded_analyze.py)
1. Consistency: B0 per scenario and score beside the frozen B0.
2. Primary: collisions and conflicts reached, per arm, interface, scenario and score (crossing: 39 valid seeds
   and all 50). Unreached conflicts are reported as unavailable, never as protection.
3. Exact McNemar: each graded interface vs binary, per arm; clamp vs online and clamp vs fixed under the same
   interface.
4. Secondary (from supervisor start, before onset or over the whole episode if the conflict is not reached):
   mean brake command, share of ticks with brake > 0.1, brake applications (rising edges above 0.1), standstill
   share; after onset: minimum in-path TTC; impact speed; maximum deceleration.
5. Note: "fire" in the logs and the logged pre-event rate count any non-zero command; the secondary measures use
   the brake command itself.
6. Whatever the outcome, it is reported. If lock-up or collisions remain, the paper states that the interface
   must be designed and validated with the boundary and the score; if the graded interface keeps zero
   collisions with all conflicts reached and little calm braking, the paper reports it as one tested interface,
   not a production design.

## Code review before the run (27 Nov 2026)
- Unit checks with a mock CARLA module: delta = 0.06 for calibration scores with SD 0.003; the level uses the
  boundary before the online update (fixed, online) and the returned B_eff (clamp); the release limit lowers the
  command by 0.02 per tick; drive_ego gives (throttle (1-c)u, brake c) when moving, full brake at standstill,
  full brake for a fire with no graded command (standstill hold), and the frozen cruise control when not firing.
- The analysis script was dry-run on the frozen cut-in files renamed as graded outputs (parsing and tests).
- Known quirk carried from the frozen harness: the logged B_eff for the online arm is the boundary after that
  tick's update (the decision used the boundary before it). The graded level uses the boundary before.
