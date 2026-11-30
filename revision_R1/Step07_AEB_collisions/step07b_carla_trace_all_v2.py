#!/usr/bin/env python3
"""RESS revision, Step 7b: per-tick trace of ALL four arms (fixed, online, clamp,
fixed-TTC AEB) in a scripted CARLA conflict, to establish (a) when each arm's
collisions happen relative to the hazard's onset and (b) why full brake commands
produced very little deceleration in the Step 7 AEB trace.

Runs the submitted harness carla_conflict_scenarios.py (imported, NOT modified)
in exactly the submitted order: one hazard-free calibration drive (B0 and the
clamp's calibration buffer from it, as in main()), then for each seed the arms
fixed, online, clamp, aeb. The episode loop is a copy of run_episode() whose
control and timing are unchanged; lines marked "# TRACE" only record data:
  time, ego speed, harness gap / closing / TTC, risk R, supervisor boundary,
  decision, commanded brake/throttle, brake/throttle/hand-brake read back from
  CARLA after the tick, ego longitudinal acceleration, hazard speed, the
  bumper-to-bumper gap from the two bounding boxes, the hazard's lateral offset
  from the ego (right +), the ego's distance from its lane centre, and the
  collision flag. (Lateral fields added 26 Nov 2026 after the cut-in run; the
  lead-braking and cut-in traces were recorded without them.)

CARLA 0.9.13 is not bit-deterministic; per-seed outcomes may differ from the
submitted run.

Usage (CARLA server running, Python 3.7 venv with carla 0.9.13):
  python step07b_carla_trace_all.py --scenario lead_brake --seeds 0-29 --out all_lead_trace
writes all_lead_trace_summary.csv and all_lead_trace_ticks.csv
"""
import argparse, csv, math, sys
import numpy as np
import carla_conflict_scenarios as H          # the submitted harness, unchanged
from carla_conflict_scenarios import carla, TTC_MAX


def bumper_gap(ego, hz):
    """Longitudinal gap between ego front and hazard rear along the ego heading,
    using each actor's bounding-box half-length (TRACE only; not used for control)."""
    et = ego.get_transform(); fwd = et.get_forward_vector()
    el, hl = et.location, hz.get_transform().location
    d = (hl.x - el.x) * fwd.x + (hl.y - el.y) * fwd.y
    return d - ego.bounding_box.extent.x - hz.bounding_box.extent.x


def lateral_info(ego, hz, world_map):
    """TRACE only: hazard offset to the ego's right (+) / left (-) in metres, and the
    ego's distance from the centre of its nearest driving lane (not used for control)."""
    et = ego.get_transform(); r = et.get_right_vector(); el = et.location; hl = hz.get_transform().location
    lat = (hl.x - el.x) * r.x + (hl.y - el.y) * r.y
    wp = world_map.get_waypoint(el, project_to_road=True, lane_type=carla.LaneType.Driving)
    off = el.distance(wp.transform.location) if wp is not None else float("nan")
    return lat, off


def run_episode_traced(world, bp, spawn, scenario, arm, seed, B0, calib_R, episode_s, trigger_s, trace):
    ego, sp = H.spawn_ego(world, bp, spawn, seed)
    world_map = world.get_map()
    hazard, drive, is_walker = H.build_hazard(world, bp, sp, scenario, trigger_s, world_map)
    if hazard is None:
        try: ego.destroy()
        except Exception: pass
        return {"scenario": scenario, "arm": arm, "seed": seed, "collision": "", "min_ttc": "", "max_drac": "",
                "pet": "", "collision_t": "", "collision_ego_speed": "", "collision_hazard_speed": ""}
    blib = world.get_blueprint_library()
    col = {"n": 0, "k": None}                                               # TRACE
    cur = {"k": -1}                                                         # TRACE
    col_sensor = world.spawn_actor(blib.find("sensor.other.collision"), carla.Transform(), attach_to=ego)
    def _on_collision(e):
        oa = getattr(e, "other_actor", None)
        tid = oa.type_id if oa is not None else ""
        if tid.startswith("vehicle.") or tid.startswith("walker."):
            col["n"] += 1
            if col["k"] is None: col["k"] = cur["k"]                        # TRACE
    col_sensor.listen(_on_collision)
    sup = H.make_supervisor(arm, H.TAU, B0, H.GAMMA, H.MARGIN, H.SLOW, calib_R)
    fs = H.FeatureState()
    target = H.TARGET_KMH / 3.6
    min_ttc, max_drac, pet = TTC_MAX, 0.0, None
    cross_in = cross_out = None
    n_steps = int((H.WARMUP_S + episode_s) / H.DT)
    first = {}                                                              # TRACE
    try:
        for k in range(n_steps):
            cur["k"] = k                                                    # TRACE
            t = k * H.DT - H.WARMUP_S
            if drive is not None and t >= 0:
                drive(t)
            H.follow_with_camera(world, ego)
            vehicles = world.get_actors().filter("vehicle.*")
            gap, closing, ttc = H.hazard_kinematics(ego, hazard)
            headway = max(0.0, gap)
            R, speed = fs.risk(ego, world_map, vehicles, ttc, headway)
            est = H.lane_steer(world_map, ego)
            fire, Bnow = sup.step(R, ttc)
            if fire:
                cb, ct = H.HARD_BRAKE, 0.0                                  # TRACE (values as applied below)
                ego.apply_control(carla.VehicleControl(throttle=0.0, brake=H.HARD_BRAKE, steer=est))
            else:
                ct = float(max(0.0, min(0.7, 0.3 + 0.1 * (target - speed)))); cb = 0.0
                ego.apply_control(carla.VehicleControl(throttle=ct, brake=0.0, steer=est))
            world.tick()
            ac = ego.get_control(); acc = ego.get_acceleration(); fwd = ego.get_transform().get_forward_vector()  # TRACE
            hv = hazard.get_velocity()                                                                            # TRACE
            lat, lane_off = lateral_info(ego, hazard, world_map)                                                 # TRACE
            trace.append({"arm": arm, "seed": seed, "k": k, "t": round(t, 3), "ego_speed": round(speed, 4),       # TRACE
                          "gap_harness": round(gap, 4), "bumper_gap": round(bumper_gap(ego, hazard), 4),
                          "closing": round(closing, 4), "ttc": round(ttc, 4), "R": round(float(R), 5),
                          "B": "" if Bnow is None else round(float(Bnow), 5), "fire": int(bool(fire)),
                          "cmd_brake": cb, "cmd_throttle": round(ct, 4),
                          "applied_brake": round(ac.brake, 4), "applied_throttle": round(ac.throttle, 4),
                          "hand_brake": int(ac.hand_brake),
                          "ego_acc_fwd": round(acc.x * fwd.x + acc.y * fwd.y + acc.z * fwd.z, 4),
                          "hazard_speed": round(math.sqrt(hv.x ** 2 + hv.y ** 2 + hv.z ** 2), 4),
                          "hazard_lateral": round(lat, 4), "ego_lane_offset": round(lane_off, 4),
                          "collided_so_far": int(col["n"] > 0)})
            if col["k"] is not None and "c" not in first:                   # TRACE: state at first contact
                first["c"] = (t, speed, trace[-1]["hazard_speed"])
            if t >= 0:
                min_ttc = min(min_ttc, ttc)
                max_drac = max(max_drac, H.drac_of(gap, closing))
                if is_walker:
                    wl = hazard.get_transform().location; el = ego.get_transform().location
                    in_zone = abs(wl.x - el.x) < 3.0
                    if in_zone and cross_in is None: cross_in = t
                    if cross_in is not None and not in_zone and cross_out is None: cross_out = t
        if cross_in is not None and cross_out is not None:
            pet = cross_out - cross_in
    finally:
        try: col_sensor.stop()
        except Exception: pass
        for a in (col_sensor, hazard, ego):
            try:
                if a is not None: a.destroy()
            except Exception: pass
    c = first.get("c")
    return {"scenario": scenario, "arm": arm, "seed": seed, "collision": int(col["n"] > 0),
            "min_ttc": round(min_ttc, 3), "max_drac": round(max_drac, 3), "pet": "" if pet is None else round(pet, 3),
            "collision_t": "" if c is None else round(c[0], 3), "collision_ego_speed": "" if c is None else round(c[1], 3),
            "collision_hazard_speed": "" if c is None else round(c[2], 3)}


def main():
    if carla is None:
        sys.exit("CARLA not importable. Run in the CARLA 0.9.13 Python environment.")
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="lead_brake", choices=["lead_brake", "cut_in", "crossing"])
    ap.add_argument("--seeds", default="0-29")
    ap.add_argument("--episode", type=float, default=20.0)
    ap.add_argument("--trigger", type=float, default=8.0)
    ap.add_argument("--town", default="Town03")
    ap.add_argument("--out", default="all_lead_trace")
    args = ap.parse_args()
    client = carla.Client("localhost", 2000); client.set_timeout(60.0)
    world = H.setup_world(client, args.town, H.DT)
    bp = world.get_blueprint_library(); spawn = world.get_map().get_spawn_points()
    print("calibrating B0 (free drive), as in the submitted harness...")
    calib_R = H.run_episode(world, bp, spawn, args.scenario, "none", 0, None, None, args.episode, args.trigger, calibrate=True)
    B0 = float(np.quantile(calib_R, 1.0 - H.TAU)) if calib_R else 0.5
    print("B0 = %.4f from %d samples" % (B0, len(calib_R)))
    rows, trace = [], []
    for seed in H.parse_seeds(args.seeds):
        for arm in H.ARMS:
            m = run_episode_traced(world, bp, spawn, args.scenario, arm, seed, B0, calib_R, args.episode, args.trigger, trace)
            rows.append(m)
            print("seed %2d %-7s coll=%s at t=%s minTTC=%s maxDRAC=%s" % (seed, arm, m["collision"], m["collision_t"], m["min_ttc"], m["max_drac"]))
    with open(args.out + "_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); [w.writerow(r) for r in rows]
    with open(args.out + "_ticks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(trace[0].keys())); w.writeheader(); [w.writerow(r) for r in trace]
    print("B0 = %.4f; wrote %s_summary.csv and %s_ticks.csv" % (B0, args.out, args.out))


if __name__ == "__main__":
    main()
