#!/usr/bin/env python3
"""RESS revision, Step 13b (v2, adds --mode crossing): event-first road scan for the CARLA v2 harness (map queries only, no driving).

Step 13a showed that predefined spawn points give too few distinct locations (Town03: 0; Town04: 8 spawn
points on only two road sections). Here the EVENT location is chosen first, from lane waypoints of the
map (every 10 m), and the ego start is placed 167 m upstream on the same lane (4 s warm-up + 8 s at
13.89 m/s). CARLA can spawn a vehicle at any waypoint, so spawn points are not needed.

Event point e = ego position at event onset. Criteria (relative route distance r = s - e):
  common  : straight, junction-free window r in [-50, +95] m (no junction, heading change <= 10 deg,
            lane width 3.0-4.0 m); a drivable upstream route of 167 m (r = -167) exists.
  cut-in  : additionally a same-direction adjacent lane (one side) for r in [-110, +95] m.
Routes: 2 m steps; at a branch the successor/predecessor with the smallest heading change (deterministic).

Distinct locations: qualifying event points are grouped into road sections (points within 60 m of each
other, any lane, are one section). Seed k: NumPy default_rng(k) permutation of qualifying points, first point
whose section has not been used yet; once all sections are used, sections may repeat (reported).

Mode crossing (urban pedestrian scenario): window r in [-50, +40] m (the crossing line is about 24 m
ahead of the event point); the ego lane must be the rightmost driving lane, with a sidewalk among the next
two lanes to its right (the pedestrian starts from the sidewalk side); no adjacent-lane requirement.

Usage (CARLA server running):
  python step13b_event_scan.py --town Town04 --out event_scan_Town04.json
  python step13b_event_scan.py --town Town03 --mode crossing --out event_scan_crossing_Town03.json
"""
import argparse, json, math, sys
import numpy as np
try:
    import carla
except Exception as e:
    sys.exit("CARLA not importable: %s" % e)

UP = 167.0
WIN = (-50.0, 95.0)
ADJ = (-110.0, 95.0)
FAIL = {}
WMAP = None
RIGHT_TYPES = {}
SECTION_M = 60.0
MODE = "vehicle"


def yaw_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def adj_side(wp):
    for side in ("left", "right"):
        try:
            a = wp.get_left_lane() if side == "left" else wp.get_right_lane()
        except Exception:
            a = None
        if a is not None and a.lane_type == carla.LaneType.Driving and a.lane_id * wp.lane_id > 0:
            return side
    return None


def walk(wp, length, forward):
    """Points (r, wp) along the lane, r >= 0 forward or r <= 0 backward."""
    pts = [(0.0, wp)]; r = 0.0
    while r < length:
        nxt = wp.next(2.0) if forward else wp.previous(2.0)
        if not nxt:
            break
        wp = min(nxt, key=lambda w: yaw_diff(w.transform.rotation.yaw, pts[-1][1].transform.rotation.yaw))
        r += 2.0
        pts.append((r if forward else -r, wp))
    return pts


def _fail(k):
    FAIL[k] = FAIL.get(k, 0) + 1
    return None


def sidewalk_right(wp):
    """Rightmost driving lane with a sidewalk close to its right edge. Probes points 0.5-5.0 m beyond the lane's
    right edge (0.5 m steps) with get_waypoint(..., project_to_road=False, lane_type=Sidewalk), which does not
    depend on get_right_lane() crossing shoulder lanes. Returns the distance (m) from the ego-lane centre to
    the first probe that lies on a sidewalk, else None."""
    r = wp.get_right_lane()
    if r is not None and r.lane_type == carla.LaneType.Driving and r.lane_id * wp.lane_id > 0:
        return None
    tf = wp.transform; rv = tf.get_right_vector(); c = tf.location
    for k in range(1, 11):
        d = wp.lane_width / 2.0 + 0.5 * k
        p = carla.Location(c.x + d * rv.x, c.y + d * rv.y, c.z)
        sw = WMAP.get_waypoint(p, project_to_road=False, lane_type=carla.LaneType.Sidewalk)
        if sw is not None:
            return round(d, 2)
    return None


def evaluate(wp0):
    if MODE == "crossing":
        r = wp0.get_right_lane()
        t = str(r.lane_type) if r is not None else "None"
        RIGHT_TYPES[t] = RIGHT_TYPES.get(t, 0) + 1
        sw = sidewalk_right(wp0)
        if sw is None:
            return _fail("no sidewalk on the right / not rightmost lane")
    fwd = walk(wp0, WIN[1], True); back = walk(wp0, UP, False)
    if fwd[-1][0] < WIN[1] or back[-1][0] > -UP:
        return _fail("route too short (forward or 167 m upstream)")
    pts = sorted(back[1:] + fwd, key=lambda p: p[0])
    win = [w for r, w in pts if WIN[0] <= r <= WIN[1]]
    if any(w.is_junction for w in win):
        return _fail("junction in window")
    y0 = win[0].transform.rotation.yaw
    turn = max(yaw_diff(w.transform.rotation.yaw, y0) for w in win)
    widths = [w.lane_width for w in win]
    if turn > 10.0:
        return _fail("heading change > 10 deg")
    if min(widths) < 3.0 or max(widths) > 4.0:
        return _fail("lane width outside 3.0-4.0 m")
    sides = set(adj_side(w) for r, w in pts if ADJ[0] <= r <= ADJ[1])
    side = next(iter(sides)) if len(sides) == 1 and None not in sides else None
    if MODE == "crossing":
        side = "sidewalk_at_%.2f_m" % sidewalk_right(wp0)
    loc = wp0.transform.location; st = back[-1][1].transform
    return dict(x=round(loc.x, 2), y=round(loc.y, 2), yaw=round(wp0.transform.rotation.yaw, 1),
                road=wp0.road_id, lane=wp0.lane_id, turn_deg=round(turn, 1), adj_side=side,
                start=dict(x=round(st.location.x, 2), y=round(st.location.y, 2), z=round(st.location.z, 2),
                           yaw=round(st.rotation.yaw, 2)))


def sections(points):
    sec = []; ids = []
    for p in points:
        for k, (sx, sy) in enumerate(sec):
            if math.hypot(p["x"] - sx, p["y"] - sy) < SECTION_M:
                ids.append(k); break
        else:
            sec.append((p["x"], p["y"])); ids.append(len(sec) - 1)
    return ids, len(sec)


def seed_map(points, ids):
    m = {}
    for k in range(50):
        order = np.random.default_rng(k).permutation(len(points))
        used = {ids[m[j]] for j in m if m[j] is not None}
        pick = next((int(i) for i in order if ids[int(i)] not in used), None)
        if pick is None:
            pick = int(order[0]) if len(order) else None
        m[k] = pick
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--town", default="Town04")
    ap.add_argument("--out", default=None)
    ap.add_argument("--mode", default="vehicle", choices=["vehicle", "crossing"])
    a = ap.parse_args()
    global MODE, WIN
    MODE = a.mode
    if MODE == "crossing":
        WIN = (-50.0, 40.0)
    client = carla.Client("localhost", 2000); client.set_timeout(120.0)
    world = client.get_world()
    if a.town not in world.get_map().name:
        print("loading", a.town); world = client.load_world(a.town)
    wmap = world.get_map()
    global WMAP
    WMAP = wmap
    wps = [w for w in wmap.generate_waypoints(10.0) if w.lane_type == carla.LaneType.Driving]
    print("%s: %d lane waypoints to test" % (wmap.name, len(wps)))
    common, cut = [], []
    for i, w in enumerate(wps):
        r = evaluate(w)
        if r is not None:
            common.append(r)
            if r["adj_side"] is not None:
                cut.append(r)
        if (i + 1) % 1000 == 0:
            print("  %d/%d tested" % (i + 1, len(wps)), flush=True)
    print("  failure counts (first failing criterion):", FAIL)
    if RIGHT_TYPES:
        print("  lane type to the right of the tested lane:", RIGHT_TYPES)
    out = dict(map=wmap.name, mode=MODE, fail_counts=FAIL, right_lane_types=RIGHT_TYPES, window=WIN, adj_window=ADJ, upstream=UP, section_m=SECTION_M)
    groups = (("crossing", common),) if MODE == "crossing" else (("lead_brake", common), ("cut_in", cut))
    for name, pts in groups:
        ids, nsec = sections(pts)
        m = seed_map(pts, ids)
        used = [ids[v] for v in m.values() if v is not None]
        print("  %-20s qualifying event points: %d in %d distinct road sections; seeds 0-49 use %d sections"
              % (name, len(pts), nsec, len(set(used))))
        out[name] = dict(points=pts, section_ids=ids, n_sections=nsec, seed_to_point=m)
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1); print("wrote", a.out)


if __name__ == "__main__":
    main()
