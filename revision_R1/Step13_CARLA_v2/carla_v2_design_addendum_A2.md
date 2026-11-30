# Addendum A2 to design rev 4 (26 Nov 2026): maps, event-first placement, in-path TTC
Approved by the author on 26 Nov 2026 (maps). Item A2.4 is new and needs approval.

A2.1 Road scans (map queries only; scripts step13a_route_check.py and step13b_event_scan.py, outputs in
     Step13_CARLA_v2):
     - Spawn-point based (step 13a): Town03 0 of 265 spawn points qualify; Town04 8 spawn points on two road
       sections. Rejected: too few distinct locations.
     - Event-first (step 13b): the event point is chosen from lane waypoints (every 10 m), the ego starts
       167 m upstream on the same lane (CARLA can spawn at any waypoint).
       Vehicle scenarios, window -50..+95 m, cut-in with an adjacent same-direction lane over -110..+95 m:
       Town04 218 points in 10 road sections (5 straight roads, both directions).
       Crossing, window -50..+40 m, outermost lane with a sidewalk within 5 m of its right edge:
       Town10HD 4 points / 2 sections; Town03 38 / 6; Town05 80 / 9; Town01 212 / 23.
A2.2 Maps (approved): lead braking and cut-in in Town04; pedestrian crossing in Town01. The submitted runs used
     Town03, which has no straight, junction-free stretch long enough for the v2 events.
A2.3 Seeds: seed k uses NumPy default_rng(k) to order the qualifying event points and takes the first point in
     a road section not used by a lower seed; once all sections are used, sections repeat. The section of
     every seed is logged, and results are also reported by section (clustering check).
A2.4 TTC and headway features in the harness use IN-PATH hazards only: a hazard counts when the lateral
     distance between the ego's and the hazard's centres (perpendicular to the route) is at most
     (ego half-width + hazard half-width + 0.5 m). The submitted harness used the longitudinal gap only and
     ignored lateral position, so a car in the adjacent lane or a pedestrian standing at the kerb produced a
     TTC as if it were in the ego's path. With A2.4 the cut-in car and the pedestrian enter the TTC feature
     when they move into the ego's path. All arms, including AEB, use the same TTC.
