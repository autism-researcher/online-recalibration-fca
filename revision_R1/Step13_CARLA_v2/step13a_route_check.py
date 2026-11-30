#!/usr/bin/env python3
"""RESS revision, Step 13a: road-geometry check for the CARLA v2 harness (map queries only, no driving).

For every spawn point of the map, builds the ego route along its lane (1 m waypoint steps; at a branch the
successor with the smallest heading change is taken, deterministically) and checks whether the event region
is suitable. All three v2 events happen about 12 s after the start (4 s warm-up + t_e = 8 s) at 13.89 m/s,
i.e. near route distance s = 167-215 m, so the checked event window is s in [120, 260] m.

Criteria (design rev 4 + addendum A1):
  common : route continues to >= 300 m; no junction for s in [120, 260]; heading change over the window <= 10 deg;
           lane width in the window between 3.0 and 4.0 m.
  cut-in : additionally a same-direction adjacent driving lane (left or right) for s in [60, 260].
  crossing: common criteria; the pedestrian side is checked in the pilot (walker spawn).

Prints, per scenario, how many spawn points qualify and which seeds 0-49 would map to which spawn point
(seed k: NumPy default_rng(k) permutation of spawn indices, first qualifying index).

Usage (CARLA server running):
  python step13a_route_check.py --town Town03 --out route_check_Town03.json
"""
import argparse, json, math, sys
import numpy as np
try:
    import carla
except Exception as e:
    sys.exit("CARLA not importable: %s" % e)

STEP = 1.0
ROUTE_LEN = 300.0
WIN = (120.0, 260.0)
ADJ_WIN = (60.0, 260.0)


def yaw_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def same_dir_adjacent(wp):
    for side in ("left", "right"):
        try:
            a = wp.get_left_lane() if side == "left" else wp.get_right_lane()
        except Exception:
            a = None
        if a is not None and a.lane_type == carla.LaneType.Driving and a.lane_id * wp.lane_id > 0:
            return side
    return None


def build_route(wmap, sp):
    wp = wmap.get_waypoint(sp.location, project_to_road=True, lane_type=carla.LaneType.Driving)
    if wp is None:
        return []
    pts = []; s = 0.0
    while s <= ROUTE_LEN:
        pts.append(dict(s=s, x=wp.transform.location.x, y=wp.transform.location.y,
                        yaw=wp.transform.rotation.yaw, junction=bool(wp.is_junction),
                        width=float(wp.lane_width), adj=same_dir_adjacent(wp)))
        nxt = wp.next(STEP)
        if not nxt:
            break
        wp = min(nxt, key=lambda w: yaw_diff(w.transform.rotation.yaw, pts[-1]["yaw"]))
        s += STEP
    return pts


def check(pts):
    if not pts or pts[-1]["s"] < ROUTE_LEN:
        return dict(ok_common=False, ok_cut=False, reason="route ends at %.0f m" % (pts[-1]["s"] if pts else 0))
    w = [p for p in pts if WIN[0] <= p["s"] <= WIN[1]]
    jun = any(p["junction"] for p in w)
    yaws = [p["yaw"] for p in w]
    turn = max(yaw_diff(a, yaws[0]) for a in yaws)
    widths = [p["width"] for p in w]
    ok_common = (not jun) and turn <= 10.0 and min(widths) >= 3.0 and max(widths) <= 4.0
    aw = [p for p in pts if ADJ_WIN[0] <= p["s"] <= ADJ_WIN[1]]
    sides = set(p["adj"] for p in aw)
    adj_side = next(iter(sides)) if len(sides) == 1 and None not in sides else None
    return dict(ok_common=ok_common, ok_cut=ok_common and adj_side is not None, adj_side=adj_side,
                junction_in_window=jun, turn_deg=round(turn, 1),
                width_min=round(min(widths), 2), width_max=round(max(widths), 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--town", default="Town03")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    client = carla.Client("localhost", 2000); client.set_timeout(60.0)
    world = client.get_world()
    if a.town not in world.get_map().name:
        print("loading", a.town); world = client.load_world(a.town)
    wmap = world.get_map(); sps = wmap.get_spawn_points()
    res = []
    for i, sp in enumerate(sps):
        r = check(build_route(wmap, sp)); r["index"] = i; res.append(r)
    ok_c = [r["index"] for r in res if r["ok_common"]]; ok_k = [r["index"] for r in res if r["ok_cut"]]
    print("%s: %d spawn points; common criteria met by %d; cut-in criteria met by %d"
          % (wmap.name, len(sps), len(ok_c), len(ok_k)))
    seedmap = {}
    for name, ok in (("lead_brake/crossing", set(ok_c)), ("cut_in", set(ok_k))):
        m = {}
        for k in range(50):
            order = np.random.default_rng(k).permutation(len(sps))
            m[k] = next((int(j) for j in order if int(j) in ok), None)
        seedmap[name] = m
        used = [v for v in m.values() if v is not None]
        print("  %-20s seeds with a valid spawn: %d/50; distinct spawn points used: %d"
              % (name, len(used), len(set(used))))
    if a.out:
        json.dump(dict(map=wmap.name, n_spawn=len(sps), window=WIN, adj_window=ADJ_WIN,
                       results=res, seed_to_spawn=seedmap), open(a.out, "w"), indent=1)
        print("wrote", a.out)


if __name__ == "__main__":
    main()
