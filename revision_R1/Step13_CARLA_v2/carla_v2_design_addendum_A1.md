# Addendum A1 to design rev 4 (26 Nov 2026): consistency corrections found while implementing
These do not change the approved intent; they fix places where rev 4 was internally inconsistent.
Approval needed before the pilot.

A1.1 Event location and road check. In all three scenarios the event happens at t_e = 8 s after the 4 s
     warm-up, i.e. about 12 s after the start, when the ego has travelled about 167 m at 13.89 m/s. Rev 4's
     "150 m without junction ahead of the spawn point" therefore did not cover the event. New rule: the ego
     route (1 m waypoint steps; at a branch the successor with the smallest heading change, deterministic)
     must continue for >= 300 m, and the event window s = 120-260 m must have no junction, heading change
     <= 10 deg and lane width 3.0-4.0 m. Cut-in: a same-direction adjacent lane (one side) over s = 60-260 m.
     The ego and the hazards follow this precomputed route (the ego's pure-pursuit steering targets the route,
     not the map's next waypoint), so ego and hazard never take different branches.
A1.2 Cut-in initial gap: rev 4 kept "15 m ahead" from rev 3. With the hazard at 30 km/h and the ego at
     50 km/h the gap would close in about 1-2 s, during the warm-up. The initial gap is now computed so that
     the lateral motion starts at t_e = 8 s (about 75 m ahead; exact value from the script and logged).
A1.3 Pedestrian position: rev 4's "120 m ahead" would trigger about 3 s after the warm-up. The pedestrian is
     now placed so that its trigger falls at t_e = 8 s for the unsupervised ego (about 191 m along the route).
A1.4 V5 (a_req 3.6-4.5 m/s^2) is checked on the no-supervisor arm; for the other arms the realised a_req is
     logged, since a supervisor may brake before the event.
A1.5 First step before any driving: step13a_route_check.py (map queries only) counts how many spawn points of
     Town03 meet A1.1 and which seeds map to which spawn point. If too few qualify, the town choice is put to
     the author before continuing (e.g. Town04, which has long multi-lane roads); nothing is changed silently.
