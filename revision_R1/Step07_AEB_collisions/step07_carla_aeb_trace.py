#!/usr/bin/env python3
"""RESS revision, Step 7 (Reviewer 3, comment 10): per-tick trace of the
fixed-TTC AEB arm in the scripted lead-braking conflict, to establish why it
collided in 2 of 30 seeds in the submitted run.

Runs the submitted harness carla_conflict_scenarios.py (imported, NOT modified)
for the "aeb" arm only. The episode loop below is a line-for-line copy of
run_episode() in that file with ONLY these additions, marked "# TRACE":
per-tick recording of time, ego speed, gap, closing speed, TTC, the AEB
decision, the applied brake and throttle, and the tick at which the collision
sensor fires. Control, timing (DT = 0.05 s), scenario, warm-up, trigger and
episode length are unchanged.

CARLA 0.9.13 is not bit-deterministic, so a re-run reproduces the setup, not
the exact per-seed outcomes; the mechanism is judged on all collisions and
near-contacts in the re-run.

Usage (CARLA server running, Python 3.7 venv with carla 0.9.13):
  python step07_carla_aeb_trace.py --seeds 0-29 --out aeb_lead_trace
writes aeb_lead_trace_summary.csv (same columns as cs_lead_b.csv) and
aeb_lead_trace_ticks.csv (one row per tick per seed).
"""
import argparse, csv, sys
import numpy as np
import carla_conflict_scenarios as H          # the submitted harness, unchanged
from carla_conflict_scenarios import carla, TTC_MAX, HW_MAX


def run_episode_traced(world, bp, spawn, scenario, arm, seed, B0, calib_R, episode_s, trigger_s, trace):
    ego, sp = H.spawn_ego(world, bp, spawn, seed)
    world_map = world.get_map()
    hazard, drive, is_walker = H.build_hazard(world, bp, sp, scenario, trigger_s, world_map)
    if hazard is None:
        try: ego.destroy()
        except Exception: pass
        return {"scenario": scenario, "arm": arm, "seed": seed, "collision": "", "min_ttc": "", "max_drac": "", "pet": ""}
    blib = world.get_blueprint_library()
    col = {"n": 0, "tick": None}                                            # TRACE: tick of first hazard collision
    col_sensor = world.spawn_actor(blib.find("sensor.other.collision"), carla.Transform(), attach_to=ego)
    cur = {"k": -1}                                                         # TRACE
    def _on_collision(e):
        oa = getattr(e, "other_actor", None)
        tid = oa.type_id if oa is not None else ""
        if tid.startswith("vehicle.") or tid.startswith("walker."):
            col["n"] += 1
            if col["tick"] is None: col["tick"] = cur["k"]                  # TRACE
    col_sensor.listen(_on_collision)
    sup = H.make_supervisor(arm, H.TAU, B0, H.GAMMA, H.MARGIN, H.SLOW, calib_R)
    fs = H.FeatureState()
    target = H.TARGET_KMH / 3.6
    min_ttc, max_drac = TTC_MAX, 0.0
    n_steps = int((H.WARMUP_S + episode_s) / H.DT)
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
            fire, _ = sup.step(R, ttc)
            if fire:
                brake, thr = H.HARD_BRAKE, 0.0
                ego.apply_control(carla.VehicleControl(throttle=0.0, brake=H.HARD_BRAKE, steer=est))
            else:
                thr = float(max(0.0, min(0.7, 0.3 + 0.1 * (target - speed)))); brake = 0.0
                ego.apply_control(carla.VehicleControl(throttle=thr, brake=0.0, steer=est))
            world.tick()
            trace.append({"seed": seed, "k": k, "t": round(t, 3), "speed": round(speed, 4), "gap": round(gap, 4),  # TRACE
                          "closing": round(closing, 4), "ttc": round(ttc, 4), "fire": int(bool(fire)),
                          "brake": brake, "throttle": round(thr, 4), "collided_so_far": int(col["n"] > 0)})
            if t >= 0:
                min_ttc = min(min_ttc, ttc)
                max_drac = max(max_drac, H.drac_of(gap, closing))
    finally:
        try: col_sensor.stop()
        except Exception: pass
        for a in (col_sensor, hazard, ego):
            try:
                if a is not None: a.destroy()
            except Exception: pass
    return {"scenario": scenario, "arm": arm, "seed": seed, "collision": int(col["n"] > 0),
            "min_ttc": round(min_ttc, 3), "max_drac": round(max_drac, 3), "pet": "",
            "collision_tick": "" if col["tick"] is None else col["tick"]}


def main():
    if carla is None:
        sys.exit("CARLA not importable. Run in the CARLA 0.9.13 Python environment.")
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="0-29")
    ap.add_argument("--episode", type=float, default=20.0)
    ap.add_argument("--trigger", type=float, default=8.0)
    ap.add_argument("--town", default="Town03")
    ap.add_argument("--out", default="aeb_lead_trace")
    args = ap.parse_args()
    client = carla.Client("localhost", 2000); client.set_timeout(60.0)
    world = H.setup_world(client, args.town, H.DT)
    bp = world.get_blueprint_library(); spawn = world.get_map().get_spawn_points()
    # Same order as the submitted harness: one hazard-free calibration drive first.
    # (The AEB arm ignores B0; the drive is kept so the world state matches the original run.)
    print("calibration drive (as in the submitted harness)...")
    H.run_episode(world, bp, spawn, "lead_brake", "none", 0, None, None, args.episode, args.trigger, calibrate=True)
    rows, trace = [], []
    for seed in H.parse_seeds(args.seeds):
        m = run_episode_traced(world, bp, spawn, "lead_brake", "aeb", seed, 0.5, None, args.episode, args.trigger, trace)
        rows.append(m)
        print("seed %2d aeb coll=%s minTTC=%s maxDRAC=%s" % (seed, m["collision"], m["min_ttc"], m["max_drac"]))
    with open(args.out + "_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["scenario", "arm", "seed", "collision", "min_ttc", "max_drac", "pet", "collision_tick"])
        w.writeheader(); [w.writerow(r) for r in rows]
    with open(args.out + "_ticks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(trace[0].keys())); w.writeheader(); [w.writerow(r) for r in trace]
    print("wrote %s_summary.csv and %s_ticks.csv" % (args.out, args.out))


if __name__ == "__main__":
    main()
