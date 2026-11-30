#!/usr/bin/env python3
"""
RESS revision, Step 13 supplementary braking stress test (R3-10; design rev 4, section "Supplementary braking
stress test"). Separate from the frozen main harness; imports its functions unchanged.

B1 Braking characterisation (no hazard, Town04): the ego cruises at v in {2, 5, 10, 13.89} m/s (PI cruise,
   3 s), then brake = 1.0 is held until standstill. Measured deceleration is reported per 1 m/s speed bin
   (speed differences over 0.1 s). 3 repetitions per speed.
B2 Low-speed AEB stress matrix (Town04, lead braking event points): a lead in the ego lane at a constant
   2.0 m/s (scripted, physics-driven as in the main harness), initial bumper gap 15 m; ego initial speed
   {5, 10} m/s; braking capability {1.0, 0.5} (brake command when the supervisor fires); actuation delay
   {0, 0.2 s} (decision applied 0 or 4 ticks later). Arms fixed, online, clamp, aeb. Seeds 0-19 per cell.
   NO standstill hold (A3.2 is switched off here on purpose: this test studies the stop-release-creep
   mechanism). Supervisors use the B0 and slow-window samples of the main lead-braking calibration
   (<main>_calib.json, full score). Episode 20 s; dual collision detection as in the main harness.
   Outcomes: collision, impact speed, time and TTC at first brake, minimum gap, maximum deceleration
   (0.25 s window, ego > 1 m/s, before contact), number of brake-release cycles after the first stop.

USAGE (CARLA server running):
  python carla_v2_brake_test.py b1 --scan event_scan_Town04.json --out brake_B1
  python carla_v2_scenarios.py ... must have produced full_lead_A_calib.json first, then
  python carla_v2_brake_test.py b2 --scan event_scan_Town04.json --calib full_lead_A_calib.json --out brake_B2
"""
import argparse, csv, json, math, sys, time
from collections import deque
import numpy as np
import carla
import carla_v2_scenarios as H
from carla_fca_recalibration import make_supervisor, setup_world, vlen

C = H.CFG
DT = C["DT"]


def settle(world, ego, v, haz=None, v_h=0.0):
    world.tick()
    f = ego.get_transform().get_forward_vector()
    ego.set_target_velocity(carla.Vector3D(v * f.x, v * f.y, 0.0))
    if haz is not None:
        hf = haz.get_transform().get_forward_vector()
        haz.set_target_velocity(carla.Vector3D(v_h * hf.x, v_h * hf.y, 0.0))
    world.tick()


def b1(world, wmap, scan, out):
    rows = []; ev = H.pick_event(scan, "lead_brake", 0)[0]
    for v in (2.0, 5.0, 10.0, 13.89):
        for rep in range(3):
            route = H.Route(wmap, ev, C["UPSTREAM_M"])
            x, y, z, yaw = route.pose(0.0)
            ego = H.spawn_at(world, C["EGO_BP"], x, y, z, yaw)
            try:
                settle(world, ego, v); cruise = H.Cruise(); trace = []
                for k in range(int(12.0 / DT)):
                    t = k * DT; tf = ego.get_transform()
                    s_e, _ = route.project(tf.location.x, tf.location.y)
                    sp = vlen(ego.get_velocity())
                    H.drive_ego(ego, route, s_e, sp, t >= 3.0, v, cruise)
                    trace.append((t, sp)); world.tick()
                    if t > 3.0 and sp < 0.01:
                        break
                for i in range(2, len(trace)):
                    t, sp = trace[i]
                    if t >= 3.0:
                        dec = (trace[i - 2][1] - sp) / (2 * DT)
                        rows.append(dict(v0=v, rep=rep, t=round(t - 3.0, 3), speed=round(sp, 4), decel=round(dec, 3)))
            finally:
                ego.destroy()
        print("B1 v0 = %.2f done" % v, flush=True)
    with open(out + "_trace.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); [w.writerow(r) for r in rows]
    bins = {}
    for r in rows:
        if r["speed"] > 0.05:
            bins.setdefault(int(r["speed"]), []).append(r["decel"])
    summ = {"%d-%d m/s" % (b, b + 1): dict(n=len(v), median=float(np.median(v)), p10=float(np.percentile(v, 10)),
                                          p90=float(np.percentile(v, 90))) for b, v in sorted(bins.items())}
    json.dump(summ, open(out + "_summary.json", "w"), indent=1)
    for k, s in summ.items():
        print("  %-9s n=%4d  median %.2f m/s^2  (p10 %.2f, p90 %.2f)" % (k, s["n"], s["median"], s["p10"], s["p90"]))


def b2_episode(world, wmap, ev, arm, seed, v0, brake, delay_ticks, B0, calib_R, tw):
    route = H.Route(wmap, ev, C["UPSTREAM_M"])
    x, y, z, yaw = route.pose(0.0)
    ego = H.spawn_at(world, C["EGO_BP"], x, y, z, yaw)
    if ego is None:
        return dict(status="ego_spawn_failed")
    Le = ego.bounding_box.extent.x
    s0 = Le + 15.0 + Le
    lead = H.LeadScript(s0, 2.0, C["LEAD_A"], 1e9)
    hx, hy, hz, hyaw = route.pose(s0)
    haz = H.spawn_at(world, C["HAZ_BP"], hx, hy, hz, hyaw)
    actors = [ego] + ([haz] if haz else [])
    if haz is None:
        ego.destroy(); return dict(status="hazard_spawn_failed")
    col = dict(t=None); tick = dict(t=0.0)
    sensor = world.spawn_actor(world.get_blueprint_library().find("sensor.other.collision"), carla.Transform(), attach_to=ego)
    actors.append(sensor)
    sensor.listen(lambda e: col.update(t=tick["t"]) if (col["t"] is None and getattr(e, "other_actor", None) is not None
                                                          and e.other_actor.id == haz.id) else None)
    try:
        settle(world, ego, v0, haz, 2.0)
        sup = make_supervisor(arm, C["TAU"], B0, C["GAMMA"], C["MARGIN"], C["SLOW"], calib_R)
        fs = H.FeatureState(DT); cruise = H.Cruise(); queue = deque([False] * delay_ticks)
        geo_t = None; prev_hpos = None; vbuf = deque(maxlen=6)
        first_brake = None; ttc_first = None; min_gap = 1e9; max_dec = 0.0
        stopped = False; cycles = 0; last_fire = False
        for k in range(int(20.0 / DT)):
            t = k * DT; tick["t"] = t
            st = lead.state(t - C["WARMUP_S"])                      # LeadScript time base starts at -WARMUP
            sn = lead.state(t + DT - C["WARMUP_S"])
            px, py, _, _ = route.pose(st[0]); nx_, ny_, _, nyaw = route.pose(sn[0])
            hl = haz.get_transform().location
            haz.set_target_velocity(carla.Vector3D((nx_ - px) / DT + C["TRACK_K"] * (px - hl.x),
                                                   (ny_ - py) / DT + C["TRACK_K"] * (py - hl.y), 0.0))
            haz.apply_control(carla.VehicleControl(throttle=0.0, brake=0.0))
            ep = H.actor_pose2d(ego); hp = H.actor_pose2d(haz); evv = ego.get_velocity()
            hvel = (0.0, 0.0) if prev_hpos is None else ((hp[0] - prev_hpos[0]) / DT, (hp[1] - prev_hpos[1]) / DT)
            gap, closing, ttc, headway, inpath, lat = H.inpath_ttc(ep, hp, (evv.x, evv.y), hvel, C["INPATH_MARGIN"])
            R, speed, accel = fs.risk(ego, wmap, world.get_actors().filter("vehicle.*"), ttc, headway)
            fire_now, B_eff = sup.step(R, ttc)
            queue.append(fire_now); fire = queue.popleft()
            if fire and first_brake is None:
                first_brake, ttc_first = t, ttc
            if stopped and fire and not last_fire:
                cycles += 1
            if speed < 0.1 and first_brake is not None:
                stopped = True
            last_fire = fire
            s_e, _ = route.project(ep[0], ep[1])
            x_, y_, _, _ = route.pose(s_e + C["LOOKAHEAD_M"])
            yaw_e = math.radians(ego.get_transform().rotation.yaw)
            stc = max(-1.0, min(1.0, H.yaw_diff_rad(math.atan2(y_ - ep[1], x_ - ep[0]), yaw_e) / (math.pi / 4)))
            if fire:
                ego.apply_control(carla.VehicleControl(throttle=0.0, brake=brake, steer=stc)); th = 0.0; br = brake
            else:
                th = cruise.throttle(v0, speed, DT); br = 0.0
                ego.apply_control(carla.VehicleControl(throttle=th, brake=0.0, steer=stc))
            vbuf.append(speed)
            if geo_t is None and col["t"] is None:
                min_gap = min(min_gap, gap)
                if len(vbuf) == vbuf.maxlen and speed > 1.0:
                    max_dec = max(max_dec, (vbuf[0] - vbuf[-1]) / 0.25)
            world.tick()
            ep2 = H.actor_pose2d(ego); hp2 = H.actor_pose2d(haz)
            if geo_t is None:
                hit = H.swept_contact(ep, ep2, hp, hp2, C["SUBSTEPS"])
                if hit is not None:
                    geo_t = t + hit[0] * DT; v_imp = math.hypot(evv.x - hvel[0], evv.y - hvel[1])
            prev_hpos = hp
            tw.writerow(dict(arm=arm, seed=seed, v0=v0, brake=brake, delay=delay_ticks * DT, t=round(t, 3),
                             speed=round(speed, 4), gap=round(gap, 3), ttc=round(ttc, 3), risk=round(R, 4),
                             B_eff=round(B_eff, 4), fire=int(fire), throttle=round(th, 3), brake_cmd=br))
            if (geo_t is not None or col["t"] is not None) and t > (geo_t or col["t"]) + 1.0:
                break
        g, s_ = geo_t, col["t"]
        cls = ("no_collision" if g is None and s_ is None else
               "collision" if (g is not None and s_ is not None and abs(g - s_) <= 2 * DT + 1e-9)
               else "COLLISION_DETECTION_DISAGREEMENT")
        return dict(status="ok", cls=cls, collision=int(cls != "no_collision"), geo_t=g, sensor_t=s_,
                    impact_speed=(v_imp if g is not None else None), first_brake_t=first_brake,
                    ttc_first_brake=ttc_first, min_gap=min_gap, max_decel=max_dec, creep_cycles=cycles)
    finally:
        for a in actors[::-1]:
            try:
                if a.type_id.startswith("sensor"): a.stop()
                a.destroy()
            except Exception:
                pass


def b2(world, wmap, scan, calib, out, seeds):
    cal = json.load(open(calib)); B0, calib_R = cal["B0"], cal["calib_R"]
    print("B0 = %.4f (from %s)" % (B0, calib))
    tf = open(out + "_ticks.csv", "w", newline="")
    tw = csv.DictWriter(tf, fieldnames=["arm", "seed", "v0", "brake", "delay", "t", "speed", "gap", "ttc", "risk",
                                        "B_eff", "fire", "throttle", "brake_cmd"]); tw.writeheader()
    rows = []
    for v0 in (5.0, 10.0):
        for brake in (1.0, 0.5):
            for delay in (0, 4):
                for seed in seeds:
                    ev = H.pick_event(scan, "lead_brake", seed)[0]
                    for arm in ("fixed", "online", "clamp", "aeb"):
                        r = b2_episode(world, wmap, ev, arm, seed, v0, brake, delay, B0, calib_R, tw)
                        r.update(arm=arm, seed=seed, v0=v0, brake=brake, delay=delay * DT); rows.append(r); tf.flush()
                print("B2 v0=%.0f brake=%.1f delay=%.2f s done: %s" % (v0, brake, delay * DT, {
                    a: sum(r["collision"] for r in rows if r["arm"] == a and r["v0"] == v0 and r["brake"] == brake
                           and r["delay"] == delay * DT and r["status"] == "ok") for a in ("fixed", "online", "clamp", "aeb")}),
                      flush=True)
    tf.close()
    keys = sorted({k for r in rows for k in r})
    with open(out + "_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in rows]
    print("wrote %s_summary.csv and %s_ticks.csv" % (out, out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["b1", "b2"])
    ap.add_argument("--scan", required=True)
    ap.add_argument("--calib", default=None)
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    scan = json.load(open(a.scan))
    client = carla.Client("localhost", 2000); client.set_timeout(120.0)
    world = setup_world(client, "Town04", DT)
    if a.no_render:
        s = world.get_settings(); s.no_rendering_mode = True; world.apply_settings(s)
    wmap = world.get_map()
    if a.part == "b1":
        b1(world, wmap, scan, a.out)
    else:
        if not a.calib:
            sys.exit("--calib is required for b2")
        b2(world, wmap, scan, a.calib, a.out, H.parse_seeds(a.seeds))


if __name__ == "__main__":
    main()
