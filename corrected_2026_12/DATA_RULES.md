# Rules for the corrected data

These rules were written on 29 December 2026, before the final highD and Waymo extraction and before any result on the final
data. Interim NGSIM results had been seen by then, so the rules are not blind. Each rule follows from the definition of the data or from what
the manuscript already stated. We did not choose rules by their effect on the results. Of the two possible danger labels we took as primary
the one that was less favourable to the clamp in interim checks.

After the data were accepted, a rule could change only for a coding or data error. Changes are listed at the end.

## 1. Not changed
Weights and bounds of the eight features; step 0.05, target 0.10, N_s 2,500, margin 0.02, rate window 600, warm-up 1,500, segments of
15,000 steps, composite label = pooled 98th percentile, 5,000 tracks per corpus, seed 42. The CARLA runs are not affected.

## 2. Sampling
Pool = all tracks that meet the length rule, in sorted order; shuffled once with `numpy.random.default_rng(42)`; the first 5,000
that pass the acceleration rule are kept in shuffled order. Tracks are joined in that order and cut into segments; the rest is dropped.
- **highD**: all 60 recordings, key (recording, vehicle), at least 125 frames. A track is excluded if |a| > 10 m/s2 on more than 10% of its frames.
- **NGSIM**: key (location, recording, vehicle), recording = Global_Time - 100 x Frame_ID; exact duplicate rows removed; at least 50 frames; same acceleration rule.
- **Waymo**: all scenarios of 45 files (5 training, 40 validation); ego = the recording car; at least 50 valid steps; any |a| > 10 m/s2 excludes the scenario. If two scenarios hold the same ego driving (identical positions at 10 or more steps), only the first stays (2,105 removed, 12,100 left).

## 3. Features
**Gap: bumper to bumper.** A gap <= 0 is a tracking error: the step gets no TTC and the headway feature takes its closest value. No
leader: headway 60 m, no TTC. The closing speed must exceed 0.05 m/s.
- **highD**: gap = supplied dhw. Lane offset and density use the box centre. Closing speed and the 5-frame mask at a leader change as before.
- **NGSIM gap** = Space_Headway minus the length of the leader. Space_Headway = 0 with a leader means not recorded and is treated as no leader.
- **NGSIM closing speed of the supervisor** = difference of the supplied speeds of both vehicles at the same frame.
- **NGSIM lane offset** = distance from the measured lane centre: the median Local_X of all positions with the same site, lane, direction and 10 m stretch of road. The offset is 0 (not defined) for lanes 0 and >= 100, for movement across the road, and where a cell has fewer than 100 positions (Lankershim 10.3% and Peachtree 22.1% of the steps; 0% on the freeways).
- **Waymo leader** = the nearest vehicle ahead that drives in the same direction (cosine of the heading difference > 0.5) and whose centre is less than 1.85 m to the side of the ego path.
- **Waymo gap** = centre distance minus the half-extent of both boxes along the line between the centres.
- **Waymo closing speed** = decrease of the centre distance to the same leader (backward difference for the supervisor).
- **Waymo lane offset** = distance to the nearest lane-line point of the map, as before.

## 4. Danger label
**TTC < 1.5 s from an offline TTC that is separate from the TTC of the supervisor.**
- **NGSIM**: positions of both vehicles, zero-phase Butterworth filter (3rd order, 2 Hz), centred differences, gap from positions.
- **highD**: supplied positions and speeds. The provider supplies one processed speed, so label and supervisor TTC are nearly the same.
- **Waymo**: same gap; closing speed by centred differences.

DRAC = gap / (2 TTC^2) uses the same offline TTC and its own gap.

## 5. Sensitivity runs (all reported)
Supervisor TTC as label; NGSIM gap front to front; NGSIM closing speed from causally filtered positions; NGSIM freeway sites only; three other
Waymo leader or lane rules; seeds 1 and 2; score without the TTC term; steering feature 0 below 0.5 m/s.

## 6. Changes
- Before any highD or Waymo re-extraction: the Waymo leader rule was changed, because about 12-14% of the leader steps of the old rule were oncoming vehicles in the files checked.
- After the data were accepted and before any result on them: the steering sensitivity run was added.
- **After the results were seen**: the DRAC label was corrected (section 4). The code had used a gap limited to at least 2 m. TTC results are not affected.
- After the results were seen: the single-track test and the margin sweep of `checks/` were added. They are exploratory.
