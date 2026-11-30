#!/usr/bin/env python3
"""
RESS revision, Step 13: CARLA conflict harness v2 (design rev 4 + addenda A1, A2).

Three scripted conflicts in which the supervisor is the only safety layer of the ego:
  lead_brake (Town04), cut_in (Town04), crossing (Town01).
Arms: none, fixed, online, clamp, aeb. Supervisor and risk code are imported unchanged from
carla_fca_recalibration.py (the submitted harness).

Key properties (see carla_v2_design_rev4.md, addenda A1, A2):
  * Event-first placement: the event point comes from the step-13b scan JSON; the ego starts 167 m
    upstream on the same lane and follows a precomputed route (pure pursuit on the route).
  * Ego and hazard start at cruise speed; hazards follow a closed-form script but stay physics-driven
    (target velocity set every tick, no teleporting); the measured hazard motion is logged.
  * Two collision detectors: the ego's collision sensor and an independent geometric check (oriented
    bounding boxes, separating-axis test on 10 sub-steps per tick). Disagreements are flagged.
  * In-path TTC and headway (A2.4).
  * Every tick is logged.

USAGE (CARLA server running; one scenario per call):
  python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-2 --out pilot_lead
  python carla_v2_scenarios.py --scenario cut_in     --scan event_scan_Town04.json --seeds 0-2 --out pilot_cut
  python carla_v2_scenarios.py --scenario crossing   --scan event_scan_crossing_Town01.json --seeds 0-2 --out pilot_cross
Options: --arms none,fixed,online,clamp,aeb  --replicate A|B  --no-render
"""
import argparse, csv, hashlib, json, math, os, sys, time
from collections import deque
import numpy as np

try:
    import carla
except Exception as e:                                       # pragma: no cover
    sys.exit("CARLA not importable: %s" % e)

from carla_fca_recalibration import (composite_risk, make_supervisor, setup_world,
                                     density_within, lane_offset, vlen, TTC_MAX, HW_MAX)

# ----------------------------------------------------------------------------------------------
# Pre-registered settings (design rev 4 + A1 + A2). Written to <out>_config.json with its SHA-256.
# ----------------------------------------------------------------------------------------------
CFG = dict(
    DT=0.05, WARMUP_S=4.0, EPISODE_S=20.0, T_E=8.0, POST_CONTACT_S=1.0,
    V_EGO=13.89, UPSTREAM_M=167.0,
    TAU=0.10, GAMMA=0.05, MARGIN=0.02, SLOW=2500, HARD_BRAKE=1.0, AEB_TTC=2.0,
    JERK_TAU=0.40, LOOKAHEAD_M=6.0,
    CRUISE_FF=0.5, CRUISE_KP=0.5, CRUISE_KI=0.2,     # ego PI cruise control (addendum A3)
    HOLD_V=0.1, HOLD_GAP=10.0, HOLD_RECENT_S=1.0,    # standstill hold (addendum A3)
    DECEL_WIN_S=0.25, DECEL_MIN_V=1.0,               # max-deceleration measure (addendum A3)
    LEAD_GAP0=12.0, LEAD_A=8.0,
    CUT_V=8.33, CUT_GAP_ENTRY=3.9, CUT_TLC=2.0,
    PED_V=1.6, PED_OUT=1.0, PED_A=2.4, PED_AREQ=4.0, PED_HALF_NOM=0.34,   # crossing (A8)
    JIT_GAP=1.0, JIT_V=0.5 / 3.6,
    TRACK_K=5.0, YAW_K=10.0,                         # raised after pilot (addendum A4)
    SETTLE_S=2.0, N_CALIB=3, CALIB_SEED0=1000,       # addendum A4 (settle 1.0 -> 2.0 s, A5)
    CALIB_AMP=(0.7, 0.7), CALIB_PER=(6.0, 11.0),     # calibration cruise-speed variation (A5)
    RESOLVE_S=0.0, CLOSE_MIN=0.5,                                   # conflict-window end (A5; 1.0 -> 0.0 s, A6)
    RISK_MODE="full",                                # "full" or "exo" sensitivity (A6)
    INPATH_MARGIN=0.5, SUBSTEPS=10, DETECT_TOL_TICKS=2,
    EGO_BP="vehicle.tesla.model3", HAZ_BP="vehicle.tesla.model3",
    TOWN={"lead_brake": "Town04", "cut_in": "Town04", "crossing": "Town01"},
)
ARMS_ALL = ["none", "fixed", "online", "clamp", "aeb"]


# ----------------------------------------------------------------------------------------------
# Route along the ego lane
# ----------------------------------------------------------------------------------------------
def yaw_diff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


class Route(object):
    """Lane-centre polyline from the ego start (s = 0) through the event point, 0.5 m steps."""
    def __init__(self, wmap, ev, upstream, ahead=200.0, step=0.5):
        wp = wmap.get_waypoint(carla.Location(ev["x"], ev["y"], 0.0), project_to_road=True,
                               lane_type=carla.LaneType.Driving)
        if wp is None or wp.road_id != ev["road"] or wp.lane_id != ev["lane"]:
            raise RuntimeError("event waypoint does not match the scan (road/lane)")
        self.event_wp = wp
        back = [wp]
        for _ in range(int(upstream / step)):
            p = back[-1].previous(step)
            if not p:
                raise RuntimeError("upstream route ends")
            back.append(min(p, key=lambda w: abs(yaw_diff(w.transform.rotation.yaw,
                                                           back[-1].transform.rotation.yaw))))
        fwd = [wp]
        for _ in range(int(ahead / step)):
            n = fwd[-1].next(step)
            if not n:
                break
            fwd.append(min(n, key=lambda w: abs(yaw_diff(w.transform.rotation.yaw,
                                                         fwd[-1].transform.rotation.yaw))))
        wps = back[::-1] + fwd[1:]
        self.wps = wps
        self.x = np.array([w.transform.location.x for w in wps])
        self.y = np.array([w.transform.location.y for w in wps])
        self.z = np.array([w.transform.location.z for w in wps])
        self.yaw = np.unwrap(np.radians([w.transform.rotation.yaw for w in wps]))
        seg = np.hypot(np.diff(self.x), np.diff(self.y))
        self.s = np.concatenate([[0.0], np.cumsum(seg)])
        self.s_event = self.s[len(back) - 1]
        self.width = float(wp.lane_width)
        self._hint = 0

    def pose(self, s, d=0.0):
        """World (x, y, z, yaw_rad) at route distance s and lateral offset d (positive = right)."""
        s = min(max(s, 0.0), self.s[-1])
        i = int(np.searchsorted(self.s, s) - 1); i = min(max(i, 0), len(self.s) - 2)
        f = (s - self.s[i]) / max(self.s[i + 1] - self.s[i], 1e-9)
        x = self.x[i] + f * (self.x[i + 1] - self.x[i]); y = self.y[i] + f * (self.y[i + 1] - self.y[i])
        z = self.z[i] + f * (self.z[i + 1] - self.z[i]); yaw = self.yaw[i] + f * (self.yaw[i + 1] - self.yaw[i])
        return x - d * math.sin(yaw), y + d * math.cos(yaw), z, yaw

    def project(self, x, y):
        """(s, d) of a world point; d positive = right of the route."""
        dx = self.x - x; dy = self.y - y
        j = int(np.argmin(dx * dx + dy * dy))
        yaw = self.yaw[j]; fx, fy = math.cos(yaw), math.sin(yaw)
        ex, ey = x - self.x[j], y - self.y[j]
        return self.s[j] + ex * fx + ey * fy, -ex * math.sin(yaw) + ey * math.cos(yaw)


# ----------------------------------------------------------------------------------------------
# Geometry: oriented bounding boxes, separating-axis test, sub-stepped sweep
# ----------------------------------------------------------------------------------------------
def box_corners(x, y, yaw, ex, ey):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(x + c * a - s * b, y + s * a + c * b) for a, b in ((ex, ey), (ex, -ey), (-ex, -ey), (-ex, ey))]


def sat_overlap(A, B):
    """Return penetration depth (> 0 if the convex quads A and B overlap), else 0."""
    depth = float("inf")
    for P in (A, B):
        for k in range(4):
            x1, y1 = P[k]; x2, y2 = P[(k + 1) % 4]
            nx, ny = y2 - y1, x1 - x2; n = math.hypot(nx, ny); nx, ny = nx / n, ny / n
            pa = [px * nx + py * ny for px, py in A]; pb = [px * nx + py * ny for px, py in B]
            o = min(max(pa), max(pb)) - max(min(pa), min(pb))
            if o <= 0.0:
                return 0.0
            depth = min(depth, o)
    return depth


def actor_pose2d(actor):
    tf = actor.get_transform(); bb = actor.bounding_box
    yaw = math.radians(tf.rotation.yaw)
    cx = tf.location.x + bb.location.x * math.cos(yaw) - bb.location.y * math.sin(yaw)
    cy = tf.location.y + bb.location.x * math.sin(yaw) + bb.location.y * math.cos(yaw)
    return cx, cy, yaw, bb.extent.x, bb.extent.y


def swept_contact(prev_e, cur_e, prev_h, cur_h, n):
    """First sub-step fraction in (0, 1] at which the interpolated boxes overlap, with depth; else None."""
    for k in range(1, n + 1):
        f = k / float(n)
        e = [prev_e[i] + f * (cur_e[i] - prev_e[i]) for i in range(3)]
        h = [prev_h[i] + f * (cur_h[i] - prev_h[i]) for i in range(3)]
        e[2] = prev_e[2] + f * yaw_diff_rad(cur_e[2], prev_e[2])
        h[2] = prev_h[2] + f * yaw_diff_rad(cur_h[2], prev_h[2])
        d = sat_overlap(box_corners(e[0], e[1], e[2], cur_e[3], cur_e[4]),
                        box_corners(h[0], h[1], h[2], cur_h[3], cur_h[4]))
        if d > 0.0:
            return f, d
    return None


def yaw_diff_rad(a, b):
    return (a - b + math.pi) % (2.0 * math.pi) - math.pi


def contact_face(e, h):
    """Which side of the ego the hazard centre lies on (ego frame)."""
    c, s = math.cos(e[2]), math.sin(e[2])
    dx, dy = h[0] - e[0], h[1] - e[1]
    lx, ly = c * dx + s * dy, -s * dx + c * dy
    if abs(lx) / max(e[3], 1e-6) >= abs(ly) / max(e[4], 1e-6):
        return "front" if lx > 0 else "rear"
    return "right" if ly > 0 else "left"


# ----------------------------------------------------------------------------------------------
# Hazard scripts: return (s, d, v_long, d_dot, active_event) at time t (t = 0 at end of warm-up)
# ----------------------------------------------------------------------------------------------
def quintic(u):
    u = min(max(u, 0.0), 1.0)
    return 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5, (30 * u ** 2 - 60 * u ** 3 + 30 * u ** 4)


def solve_quintic(fraction):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if quintic(mid)[0] < fraction: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)


class LeadScript(object):
    def __init__(self, s0, v0, a, t_e):
        self.s0, self.v0, self.a, self.t_e, self.W = s0, v0, a, t_e, CFG["WARMUP_S"]
    def state(self, t):
        tt = t + self.W; te = self.t_e + self.W
        if tt <= te:
            return self.s0 + self.v0 * tt, 0.0, self.v0, 0.0
        tau = min(tt - te, self.v0 / self.a)
        s = self.s0 + self.v0 * te + self.v0 * tau - 0.5 * self.a * tau * tau
        return s, 0.0, max(0.0, self.v0 - self.a * (tt - te)), 0.0


class CutScript(object):
    """Adjacent lane at lateral offset d_adj; lateral motion starts when triggered (event-based)."""
    def __init__(self, s0, v, d_adj, t_lc):
        self.s0, self.v, self.d_adj, self.tlc, self.W = s0, v, d_adj, t_lc, CFG["WARMUP_S"]
        self.t_trig = None
    def state(self, t):
        s = self.s0 + self.v * (t + self.W)
        if self.t_trig is None:
            return s, self.d_adj, self.v, 0.0
        q, dq = quintic((t - self.t_trig) / self.tlc)
        return s, self.d_adj * (1.0 - q), self.v, -self.d_adj * dq / self.tlc


# ----------------------------------------------------------------------------------------------
# Ego risk features (as in the submitted harness), with in-path TTC/headway (A2.4)
# ----------------------------------------------------------------------------------------------
class FeatureState(object):
    def __init__(self, dt):
        self.dt = dt; self.prev_speed = None; self.prev_accel = 0.0; self.jerk_f = 0.0
        self.steer_hist = deque(maxlen=int(round(1.0 / dt)))

    def risk(self, ego, wmap, vehicles, ttc, headway):
        speed = vlen(ego.get_velocity())
        if self.prev_speed is None:
            self.prev_speed = speed
        accel = (speed - self.prev_speed) / self.dt
        jerk = (accel - self.prev_accel) / self.dt
        a = self.dt / (CFG["JERK_TAU"] + self.dt)
        self.jerk_f = (1 - a) * self.jerk_f + a * jerk
        self.prev_speed, self.prev_accel = speed, accel
        self.steer_hist.append(ego.get_control().steer)
        steer_var = float(np.var(self.steer_hist)) if len(self.steer_hist) > 2 else 0.0
        if CFG["RISK_MODE"] == "exo":
            # sensitivity (A6): drop the terms the supervisor's own braking drives (acceleration, jerk,
            # steering variance); the score keeps speed, lane offset, TTC, headway and density
            r = composite_risk(speed, 0.0, 0.0, 0.0, lane_offset(wmap, ego), ttc, headway, density_within(ego, vehicles))
        else:
            r = composite_risk(speed, accel, self.jerk_f, steer_var, lane_offset(wmap, ego),
                               ttc, headway, density_within(ego, vehicles))
        return r, speed, accel


def inpath_ttc(e_pose, h_pose, e_vel, h_vel, margin):
    """Longitudinal bumper gap on the ego's forward axis, closing speed, TTC and in-path flag."""
    ex, ey, eyaw, elx, ely = e_pose; hx, hy, hyaw, hlx, hly = h_pose
    fx, fy = math.cos(eyaw), math.sin(eyaw)
    dx, dy = hx - ex, hy - ey
    lon = dx * fx + dy * fy; lat = -dx * fy + dy * fx
    # half extent of the hazard box along the ego's forward axis
    c = abs(math.cos(hyaw - eyaw)); s = abs(math.sin(hyaw - eyaw))
    h_half_lon = hlx * c + hly * s; h_half_lat = hlx * s + hly * c
    gap = lon - elx - h_half_lon
    closing = (e_vel[0] - h_vel[0]) * fx + (e_vel[1] - h_vel[1]) * fy
    inpath = lon > 0 and abs(lat) <= ely + h_half_lat + margin
    if not inpath:
        return gap, closing, TTC_MAX, HW_MAX, False, lat
    ttc = TTC_MAX if (closing <= 0.1 or gap <= 0) else min(gap / closing, TTC_MAX)
    if gap <= 0:
        ttc = 0.0
    return gap, closing, max(0.0, ttc), max(0.0, gap), True, lat


# ----------------------------------------------------------------------------------------------
# Episode
# ----------------------------------------------------------------------------------------------
def pick_event(scan, scenario, seed):
    key = "crossing" if scenario == "crossing" else scenario
    if key not in scan and scenario == "lead_brake":
        key = "lead_brake/crossing"          # Town04 scan file written by the first version of step 13b
    blk = scan[key]
    idx = blk["seed_to_point"][str(seed)] if str(seed) in blk["seed_to_point"] else blk["seed_to_point"][seed]
    return blk["points"][idx], blk["section_ids"][idx], idx


def spawn_at(world, bpname, x, y, z, yaw_rad, walker=False):
    bp = world.get_blueprint_library().find(bpname) if not walker else \
        world.get_blueprint_library().filter("walker.pedestrian.0001")[0]
    if walker and bp.has_attribute("is_invincible"):
        bp.set_attribute("is_invincible", "false")
    tf = carla.Transform(carla.Location(x, y, z + (1.0 if walker else 0.5)),
                         carla.Rotation(yaw=math.degrees(yaw_rad)))
    return world.try_spawn_actor(bp, tf)


class Cruise(object):
    """Ego PI speed control (addendum A3). The submitted harness used throttle = 0.3 + 0.1 (v* - v), which
    settles about 1.7 m/s below 13.89 m/s; the integral term removes that offset. The integrator is frozen
    while the supervisor brakes."""
    def __init__(self):
        self.I = 0.0
    def throttle(self, target, speed, dt):
        e = target - speed
        u = CFG["CRUISE_FF"] + CFG["CRUISE_KP"] * e + CFG["CRUISE_KI"] * self.I
        if 0.0 < u < 1.0:                       # anti-windup: integrate only when not saturated
            self.I += e * dt
        return float(max(0.0, min(1.0, u)))


def drive_ego(ego, route, s_ego, speed, fire, target, cruise):
    x, y, _, _ = route.pose(s_ego + CFG["LOOKAHEAD_M"])
    tf = ego.get_transform(); yaw = math.radians(tf.rotation.yaw)
    err = yaw_diff_rad(math.atan2(y - tf.location.y, x - tf.location.x), yaw)
    st = max(-1.0, min(1.0, err / (math.pi / 4.0)))
    if fire:
        ego.apply_control(carla.VehicleControl(throttle=0.0, brake=CFG["HARD_BRAKE"], steer=st))
        return 0.0, CFG["HARD_BRAKE"], st
    th = cruise.throttle(target, speed, CFG["DT"])
    ego.apply_control(carla.VehicleControl(throttle=th, brake=0.0, steer=st))
    return th, 0.0, st


def follow_with_camera(world, ego):
    """Spectator 10 m behind and 6 m above the ego (viewing only; no effect on the simulation)."""
    try:
        tf = ego.get_transform(); f = tf.get_forward_vector()
        loc = carla.Location(tf.location.x - 10 * f.x, tf.location.y - 10 * f.y, tf.location.z + 6)
        world.get_spectator().set_transform(carla.Transform(loc, carla.Rotation(pitch=-20, yaw=tf.rotation.yaw)))
    except Exception:
        pass


def run_episode(world, wmap, scenario, arm, seed, ev, B0, calib_R, writer, calibrate=False):
    C = CFG; DT = C["DT"]; W = C["WARMUP_S"]
    rng = np.random.default_rng(seed)
    jit_gap = float(rng.uniform(-C["JIT_GAP"], C["JIT_GAP"]))
    jit_v = float(rng.uniform(-C["JIT_V"], C["JIT_V"]))
    route = Route(wmap, ev, C["UPSTREAM_M"])
    actors = []
    try:
        x, y, z, yaw = route.pose(0.0)
        ego = spawn_at(world, C["EGO_BP"], x, y, z, yaw)
        if ego is None:
            return dict(status="ego_spawn_failed")
        actors.append(ego)
        Le, We = ego.bounding_box.extent.x, ego.bounding_box.extent.y
        haz = None; script = None; walker = False; ped = {}
        if True:                                  # hazard present also in calibration (A4), without the event
            if scenario == "lead_brake":
                s0 = Le + C["LEAD_GAP0"] + jit_gap + Le          # same model: half lengths both = Le
                script = LeadScript(s0, C["V_EGO"] + jit_v, C["LEAD_A"], 1e9 if calibrate else C["T_E"])
                hx, hy, hz, hyaw = route.pose(s0)
                haz = spawn_at(world, C["HAZ_BP"], hx, hy, hz, hyaw)
            elif scenario == "cut_in":
                side = ev["adj_side"]; sign = -1.0 if side == "left" else 1.0
                adj = route.event_wp.get_left_lane() if side == "left" else route.event_wp.get_right_lane()
                ew = route.event_wp.transform; eyaw = math.radians(ew.rotation.yaw)
                ddx = adj.transform.location.x - ew.location.x; ddy = adj.transform.location.y - ew.location.y
                d_adj = -ddx * math.sin(eyaw) + ddy * math.cos(eyaw)      # signed, positive = right
                if (d_adj > 0) != (sign > 0) or abs(d_adj) < 2.5:
                    return dict(status="adjacent_lane_geometry_mismatch", d_adj=d_adj)
                v_h = C["CUT_V"] + jit_v
                frac = (abs(d_adj) - (route.width / 2.0 + We)) / abs(d_adj)   # same model: half width = We
                t_ent = solve_quintic(frac) * C["CUT_TLC"]
                g_trig = C["CUT_GAP_ENTRY"] + (C["V_EGO"] - v_h) * t_ent
                g0 = g_trig + (C["V_EGO"] - v_h) * (W + C["T_E"]) + jit_gap
                s0 = Le + g0 + Le
                script = CutScript(s0, v_h, d_adj, C["CUT_TLC"])
                script.g_trig, script.t_ent_nominal = g_trig, t_ent
                hx, hy, hz, hyaw = route.pose(s0, d_adj)
                haz = spawn_at(world, C["HAZ_BP"], hx, hy, hz, hyaw)
            else:   # crossing
                walker = True
                # A8: criticality at detection. The pedestrian is detectable once it enters the ego's path
                # (lateral distance <= ego half-width + its half-size + INPATH_MARGIN). The trigger is set so
                # that, for an unsupervised ego at cruise speed, the remaining distance to the crossing line at
                # path entry gives a_req = PED_AREQ: t_rem = v / (2 a_req) (1.74 s at 13.89 m/s).
                d0 = route.width / 2.0 + C["PED_OUT"]
                t_rem = C["V_EGO"] / (2.0 * C["PED_AREQ"])
                def t_to_entry(half):
                    D = max(d0 - (We + half + C["INPATH_MARGIN"]), 0.0)
                    v, a_ = C["PED_V"], C["PED_A"]
                    return math.sqrt(2 * D / a_) if D <= v * v / (2 * a_) else D / v + v / (2 * a_)
                t_lead = t_to_entry(C["PED_HALF_NOM"]) + t_rem
                s_c = Le + C["V_EGO"] * (W + C["T_E"]) + C["V_EGO"] * t_lead + jit_gap
                ped = dict(s_c=s_c, d0=d0, t_rem=t_rem, t_trig=None)
                hx, hy, hz, hyaw = route.pose(s_c, d0)
                haz = spawn_at(world, None, hx, hy, hz, hyaw - math.pi / 2.0, walker=True)
                if haz is not None:
                    half = max(haz.bounding_box.extent.x, haz.bounding_box.extent.y)
                    ped["t_lead"] = t_to_entry(half) + t_rem; ped["half"] = half
            if haz is None:
                return dict(status="hazard_spawn_failed")
            actors.append(haz)
            if not walker and scenario in ("lead_brake", "cut_in"):
                st0 = script.state(-W)
                hx, hy, hz, hyaw = route.pose(st0[0], st0[1])
                haz.set_transform(carla.Transform(carla.Location(hx, hy, hz + 0.5),
                                                  carla.Rotation(yaw=math.degrees(hyaw))))
        # collision sensor
        col = dict(first_t=None, other="")
        sensor = world.spawn_actor(world.get_blueprint_library().find("sensor.other.collision"),
                                   carla.Transform(), attach_to=ego)
        actors.append(sensor)
        tick_info = dict(t=-W)
        def on_col(e):
            oa = getattr(e, "other_actor", None)
            if haz is not None and oa is not None and oa.id == haz.id and col["first_t"] is None:
                col["first_t"] = tick_info["t"]; col["other"] = oa.type_id
        sensor.listen(on_col)

        # start-up (A4): one tick to settle the spawn, set cruise speeds, one more tick so the speed is
        # established before the first feature update; supervisors start SETTLE_S after the loop starts
        world.tick()
        fwd = ego.get_transform().get_forward_vector()
        ego.set_target_velocity(carla.Vector3D(C["V_EGO"] * fwd.x, C["V_EGO"] * fwd.y, 0.0))
        if haz is not None and not walker:
            hf = haz.get_transform().get_forward_vector(); v0h = script.state(-W)[2]
            haz.set_target_velocity(carla.Vector3D(v0h * hf.x, v0h * hf.y, 0.0))
        world.tick()
        sup = None if calibrate else make_supervisor(arm, C["TAU"], B0, C["GAMMA"], C["MARGIN"], C["SLOW"], calib_R)
        fs = FeatureState(DT); cruise = Cruise()
        ph = rng.uniform(0, 2 * math.pi, size=2)
        def v_target_calib(t):
            return C["V_EGO"] + sum(a * math.sin(2 * math.pi * (t + W) / p + f)
                                    for a, p, f in zip(C["CALIB_AMP"], C["CALIB_PER"], ph))
        v_target = C["V_EGO"]; resolved_t = None; resolve_since = None; entered = False; closed = False
        hold = False; n_hold = 0; last_fire_t = -1e9
        vbuf = deque(maxlen=int(round(C["DECEL_WIN_S"] / DT)) + 1)
        n = int((W + C["EPISODE_S"]) / DT)
        R_samples = []
        prev_e = prev_h = None; prev_hpos = None
        geo = dict(first_t=None, depth=None, face=None, v_rel=None, v_e=None, v_h=None)
        ev_on = dict(t=None, gap=None, ttc=None, v_e=None, a_req=None)
        brake_on = dict(t=None, ttc=None)
        max_dec = 0.0; pre_event_fires = 0; pre_event_steps = 0
        stop_at = None; max_dev = 0.0; max_vdev = 0.0
        for k in range(n):
            t = k * DT - W; tick_info["t"] = t
            if not world.get_settings().no_rendering_mode:
                follow_with_camera(world, ego)
            # ---------------- hazard command (scripted, physics-driven) ----------------
            if haz is not None and not walker:
                s_ego_now, _ = route.project(ego.get_transform().location.x, ego.get_transform().location.y)
                if scenario == "cut_in" and not calibrate and script.t_trig is None and t >= 0.0:
                    hp = actor_pose2d(haz); ep = actor_pose2d(ego)
                    g = inpath_ttc(ep, hp, (0, 0), (0, 0), 1e9)[0]
                    if g <= script.g_trig:
                        # back-date the trigger to the sub-tick instant the gap crossed g_trig
                        rel = max(vlen(ego.get_velocity()) - script.v, 0.1)
                        script.t_trig = t - min((script.g_trig - g) / rel, CFG["DT"])
                s_t, d_t, v_t, dd_t = script.state(t)
                s_n, d_n, v_n, dd_n = script.state(t + DT)
                px, py, _, pyaw = route.pose(s_t, d_t)
                nx_, ny_, _, nyaw = route.pose(s_n, d_n)
                hl = haz.get_transform().location
                vx = (nx_ - px) / DT + C["TRACK_K"] * (px - hl.x)
                vy = (ny_ - py) / DT + C["TRACK_K"] * (py - hl.y)
                haz.set_target_velocity(carla.Vector3D(vx, vy, 0.0))
                yaw_des = nyaw + math.atan2(dd_n, max(v_n, 0.1)) if v_n > 0.05 else nyaw
                yaw_now = math.radians(haz.get_transform().rotation.yaw)
                w = C["YAW_K"] * yaw_diff_rad(yaw_des, yaw_now)
                haz.set_target_angular_velocity(carla.Vector3D(0.0, 0.0, math.degrees(w)))
                if v_t <= 0.0 and scenario == "lead_brake" and t > C["T_E"]:
                    haz.apply_control(carla.VehicleControl(throttle=0.0, brake=1.0, hand_brake=True))
                else:
                    haz.apply_control(carla.VehicleControl(throttle=0.0, brake=0.0))
                if (stop_at is None and geo["first_t"] is None and col["first_t"] is None and t >= -W + C["SETTLE_S"]
                        and resolved_t is None):                      # A9: adherence only within the conflict
                    max_dev = max(max_dev, math.hypot(px - hl.x, py - hl.y))
                    hv = haz.get_velocity()
                    max_vdev = max(max_vdev, abs(math.hypot(hv.x, hv.y) - math.hypot((nx_ - px) / DT, (ny_ - py) / DT)))
            elif haz is not None and walker:
                el = ego.get_transform().location
                s_e, _ = route.project(el.x, el.y)
                v_e_now = max(vlen(ego.get_velocity()), 0.1)
                tta = (ped["s_c"] - (s_e + Le)) / v_e_now
                if not calibrate and ped["t_trig"] is None and t >= 0.0 and tta <= ped["t_lead"]:
                    ped["t_trig"] = t; ped["tta_at_trig"] = tta
                hl = haz.get_transform().location
                if "x0" not in ped:
                    ped["x0"], ped["y0"] = hl.x, hl.y
                _, _, _, ryaw0 = route.pose(ped["s_c"])
                ux, uy = math.sin(ryaw0), -math.cos(ryaw0)
                if ped["t_trig"] is None:
                    walked = 0.0
                else:                                     # scripted walk with the measured start-up ramp (A8)
                    tw_, v_, a_ = max(t - ped["t_trig"], 0.0), C["PED_V"], C["PED_A"]
                    walked = 0.5 * a_ * tw_ * tw_ if tw_ <= v_ / a_ else v_ * tw_ - v_ * v_ / (2 * a_)
                if (t >= -W + C["SETTLE_S"] and geo["first_t"] is None and col["first_t"] is None
                        and resolved_t is None):
                    ex_, ey_ = ped["x0"] + walked * ux, ped["y0"] + walked * uy
                    max_dev = max(max_dev, math.hypot(hl.x - ex_, hl.y - ey_))
                c = carla.WalkerControl()
                if ped["t_trig"] is not None:
                    _, _, _, ryaw = route.pose(ped["s_c"])
                    c.speed = C["PED_V"]; c.direction = carla.Vector3D(math.sin(ryaw), -math.cos(ryaw), 0.0)
                else:
                    c.speed = 0.0
                haz.apply_control(c)
            # ---------------- ego perception ----------------
            ep = actor_pose2d(ego); ev_ = ego.get_velocity()
            vehicles = world.get_actors().filter("vehicle.*")
            if haz is not None:
                hp = actor_pose2d(haz)
                hvel = (0.0, 0.0) if prev_hpos is None else ((hp[0] - prev_hpos[0]) / DT, (hp[1] - prev_hpos[1]) / DT)
                gap, closing, ttc, headway, inpath, lat = inpath_ttc(ep, hp, (ev_.x, ev_.y), hvel, C["INPATH_MARGIN"])
            else:
                hp = None; hvel = (0.0, 0.0); gap = closing = lat = float("nan"); ttc, headway, inpath = TTC_MAX, HW_MAX, False
            R, speed, accel = fs.risk(ego, wmap, vehicles, ttc, headway)
            s_ego, d_ego = route.project(ep[0], ep[1])
            if calibrate:
                if haz is not None:
                    prev_hpos = hp                     # A10: hazard velocity must be measured in calibration too
                if t >= 0:
                    R_samples.append(R)
                drive_ego(ego, route, s_ego, speed, False, v_target_calib(t), cruise)
                world.tick(); continue
            if t < -W + C["SETTLE_S"]:
                fire, B_eff = False, B0                   # settling period: supervisor not yet active (A4)
            else:
                fire, B_eff = sup.step(R, ttc)
            # standstill hold (A3): after a supervisor stop behind an in-path hazard, keep the brake applied
            # until the hazard leaves the path or moves beyond HOLD_GAP; applies identically to every arm
            if fire:
                last_fire_t = t
            if not hold and t - last_fire_t <= C["HOLD_RECENT_S"] and speed < C["HOLD_V"] and inpath and gap < C["HOLD_GAP"]:
                hold = True
            elif hold and (not inpath or not (gap < C["HOLD_GAP"])):
                hold = False
            n_hold += int(hold)
            th, br, st = drive_ego(ego, route, s_ego, speed, fire or hold, v_target, cruise)
            # ---------------- event onset bookkeeping ----------------
            if scenario == "lead_brake":
                onset = t >= C["T_E"]
            elif scenario == "cut_in":
                onset = hp is not None and abs(route.project(hp[0], hp[1])[1]) - We <= route.width / 2.0
            else:
                onset = ped.get("t_trig") is not None and inpath          # A8: onset at path entry
            if onset and ev_on["t"] is None:
                v_l = math.hypot(*hvel) if scenario != "crossing" else 0.0
                if scenario == "lead_brake":
                    stop_l = (v_l * v_l) / (2 * C["LEAD_A"])
                    a_req = speed * speed / (2 * max(gap + stop_l, 0.01))
                elif scenario == "cut_in":
                    dv = max(speed - v_l, 0.0); a_req = dv * dv / (2 * max(gap, 0.01))
                else:
                    a_req = speed * speed / (2 * max(gap, 0.01))
                ev_on.update(t=t, gap=gap, ttc=ttc, v_e=speed, a_req=a_req)
            # conflict-window end (A5): after onset, resolved once (closing <= 0, hazard out of path, or ego
            # stopped) has held for RESOLVE_S; the ego's cruise target then becomes the hazard's speed
            if ev_on["t"] is not None and resolved_t is None:
                entered = entered or inpath            # "out of path" counts only after the hazard was in it (A7)
                # A10: "closing <= 0" ends the conflict only after the ego has actually closed on the hazard
                closed = closed or (inpath and closing == closing and closing > C["CLOSE_MIN"])
                ok = (speed < C["HOLD_V"]) or (entered and not inpath) or (closed and inpath and closing <= 0.0)
                if ok:
                    resolve_since = t if resolve_since is None else resolve_since
                    if t - resolve_since >= C["RESOLVE_S"]:
                        resolved_t = t
                else:
                    resolve_since = None
            if resolved_t is not None:
                v_target = math.hypot(*hvel) if (scenario != "crossing" and inpath) else C["V_EGO"]
            if t < 0 or ev_on["t"] is None:
                if t >= 0:
                    pre_event_steps += 1; pre_event_fires += int(fire)
            elif fire and brake_on["t"] is None:
                brake_on.update(t=t, ttc=ttc)
            vbuf.append(speed)
            if (t >= 0 and geo["first_t"] is None and col["first_t"] is None and len(vbuf) == vbuf.maxlen
                    and speed > C["DECEL_MIN_V"]):
                max_dec = max(max_dec, (vbuf[0] - vbuf[-1]) / C["DECEL_WIN_S"])
            # ---------------- tick ----------------
            world.tick()
            # ---------------- geometric collision check (swept, sub-stepped) ----------------
            ep2 = actor_pose2d(ego)
            if haz is not None:
                hp2 = actor_pose2d(haz)
                if prev_e is not None and geo["first_t"] is None:
                    hit = swept_contact(ep, ep2, hp, hp2, C["SUBSTEPS"])
                    if hit is not None:
                        # speeds just BEFORE the contact tick (post-tick velocities already include the impact)
                        geo.update(first_t=t + hit[0] * DT, depth=hit[1], face=contact_face(ep2, hp2),
                                   v_e=speed, v_h=math.hypot(*hvel),
                                   v_rel=math.hypot(ev_.x - hvel[0], ev_.y - hvel[1]))
                prev_hpos = hp
            prev_e = ep2
            if writer is not None:
                writer.writerow(dict(scenario=scenario, arm=arm, seed=seed, t=round(t, 3), s_ego=round(s_ego, 3),
                                     d_ego=round(d_ego, 3), speed=round(speed, 4), accel=round(accel, 4),
                                     throttle=round(th, 3), brake=br, steer=round(st, 4), risk=round(R, 5),
                                     B_eff=round(B_eff, 5), B_fast=round(getattr(sup, "B", float("nan")), 5),
                                     fire=int(fire), hold=int(hold), ttc=round(ttc, 4), headway=round(headway, 3),
                                     gap=round(gap, 3) if gap == gap else "", closing=round(closing, 3) if closing == closing else "",
                                     inpath=int(inpath), haz_lat=round(lat, 3) if lat == lat else "",
                                     haz_x=round(hp[0], 3) if hp else "", haz_y=round(hp[1], 3) if hp else "",
                                     haz_speed=round(math.hypot(*hvel), 4), onset=int(ev_on["t"] is not None),
                                     geo_contact=int(geo["first_t"] is not None), sensor_contact=int(col["first_t"] is not None)))
            if stop_at is None and (geo["first_t"] is not None or col["first_t"] is not None):
                stop_at = t + C["POST_CONTACT_S"]
            if stop_at is not None and t >= stop_at:
                break
        if calibrate:
            return R_samples
        g, s_ = geo["first_t"], col["first_t"]
        first = min([v for v in (g, s_) if v is not None], default=None)
        if first is not None and resolved_t is not None and first > resolved_t:
            cls = "post_resolution_contact"            # logged, not a conflict collision (A5)
        elif g is None and s_ is None:
            cls = "no_collision"
        elif g is not None and s_ is not None and abs(g - s_) <= C["DETECT_TOL_TICKS"] * DT + 1e-9:
            cls = "collision"
        else:
            cls = "COLLISION_DETECTION_DISAGREEMENT"
        pre_contact = (g is not None and ev_on["t"] is not None and g < ev_on["t"]) or \
                      (g is not None and ev_on["t"] is None) or \
                      (s_ is not None and (ev_on["t"] is None or s_ < ev_on["t"]))
        out = dict(status="ok", scenario=scenario, arm=arm, seed=seed, cls=cls,
                   collision=int(cls in ("collision", "COLLISION_DETECTION_DISAGREEMENT")), resolved_t=resolved_t, contact_before_event=int(bool(pre_contact)),
                   geo_t=g, sensor_t=s_, geo_depth=geo["depth"], geo_face=geo["face"], v_rel=geo["v_rel"],
                   v_ego_contact=geo["v_e"], v_haz_contact=geo["v_h"],
                   onset_t=ev_on["t"], onset_gap=ev_on["gap"], onset_ttc=ev_on["ttc"], onset_v_ego=ev_on["v_e"],
                   a_req=ev_on["a_req"], brake_onset_t=brake_on["t"], brake_onset_ttc=brake_on["ttc"],
                   max_ego_decel=max_dec, hold_steps=n_hold, pre_event_rate=(pre_event_fires / pre_event_steps if pre_event_steps else ""),
                   script_max_pos_dev=max_dev, script_max_speed_dev=max_vdev,
                   jit_gap=jit_gap, jit_v=jit_v, lane_width=route.width,
                   cut_trigger_t=getattr(script, "t_trig", None) if scenario == "cut_in" else None,
                   ped_trigger_t=ped.get("t_trig"), ped_tta_at_trigger=ped.get("tta_at_trig"))
        return out
    finally:
        for a in actors[::-1]:
            try:
                if a.type_id.startswith("sensor"):
                    a.stop()
                a.destroy()
            except Exception:
                pass


def parse_seeds(spec):
    if "-" in spec:
        a, b = spec.split("-"); return list(range(int(a), int(b) + 1))
    return [int(x) for x in spec.split(",")]


TICK_FIELDS = ["scenario", "arm", "seed", "t", "s_ego", "d_ego", "speed", "accel", "throttle", "brake", "steer",
               "risk", "B_eff", "B_fast", "fire", "hold", "ttc", "headway", "gap", "closing", "inpath", "haz_lat",
               "haz_x", "haz_y", "haz_speed", "onset", "geo_contact", "sensor_contact"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=["lead_brake", "cut_in", "crossing"])
    ap.add_argument("--scan", required=True)
    ap.add_argument("--seeds", default="0-2")
    ap.add_argument("--arms", default=",".join(ARMS_ALL))
    ap.add_argument("--replicate", default="A")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--risk", default="full", choices=["full", "exo"])
    a = ap.parse_args()
    CFG["RISK_MODE"] = a.risk
    arms = a.arms.split(",")
    town = CFG["TOWN"][a.scenario]
    scan = json.load(open(a.scan))
    if town not in scan["map"]:
        sys.exit("scan file is for %s, scenario needs %s" % (scan["map"], town))
    client = carla.Client("localhost", 2000); client.set_timeout(120.0)
    world = setup_world(client, town, CFG["DT"])
    if a.no_render:
        st = world.get_settings(); st.no_rendering_mode = True; world.apply_settings(st)
    wmap = world.get_map()
    out = "%s_%s%s" % (a.out, a.replicate, "" if a.risk == "full" else "_exo")
    cfg_txt = json.dumps(dict(CFG=CFG, scenario=a.scenario, arms=arms, seeds=a.seeds, replicate=a.replicate,
                              scan=os.path.basename(a.scan),
                              scan_sha256=hashlib.sha256(open(a.scan, "rb").read()).hexdigest(),
                              script_sha256=hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()),
                         indent=1, sort_keys=True)
    open(out + "_config.json", "w").write(cfg_txt)
    print("config sha256", hashlib.sha256(cfg_txt.encode()).hexdigest()[:16])

    # calibration (A4): normal driving in the same scene WITHOUT the conflict (lead never brakes, cut-in car
    # stays in its lane, pedestrian stays at the kerb), on N_CALIB drives with seeds 1000, 1001, ...; each
    # calibration seed picks its event point as the first point of default_rng(seed).permutation(points)
    key = "crossing" if a.scenario == "crossing" else (a.scenario if a.scenario in scan else "lead_brake/crossing")
    pts = scan[key]["points"]
    calib_R = []; calib_info = []
    for i in range(CFG["N_CALIB"]):
        cs = CFG["CALIB_SEED0"] + i
        for j in (int(x) for x in np.random.default_rng(cs).permutation(len(pts))):
            Ri = run_episode(world, wmap, a.scenario, "none", cs, pts[j], None, None, None, calibrate=True)
            if isinstance(Ri, list):
                break
            # a failed calibration drive (e.g. spawn failure) is logged and the next point of the same
            # fixed order is used; nothing else changes
            print("calibration drive seed %d point %d FAILED: %s; next point" % (cs, j, Ri.get("status")))
            calib_info.append(dict(seed=cs, point=j, failed=Ri.get("status")))
        calib_R += Ri; calib_info.append(dict(seed=cs, point=j, n=len(Ri)))
        print("calibration drive seed %d point %d: %d samples, p90 %.4f" % (cs, j, len(Ri), float(np.quantile(Ri, 0.9))))
    B0 = float(np.quantile(calib_R, 1.0 - CFG["TAU"]))
    print("B0 = %.4f from %d samples" % (B0, len(calib_R)))
    json.dump(dict(B0=B0, calib_R=calib_R, drives=calib_info), open(out + "_calib.json", "w"))

    tf = open(out + "_ticks.csv", "w", newline=""); tw = csv.DictWriter(tf, fieldnames=TICK_FIELDS); tw.writeheader()
    rows = []
    for seed in parse_seeds(a.seeds):
        ev, sec, idx = pick_event(scan, a.scenario, seed)
        for arm in arms:
            t0 = time.time()
            r = run_episode(world, wmap, a.scenario, arm, seed, ev, B0, calib_R, tw)
            r.update(seed=seed, arm=arm, scenario=a.scenario, section=sec, point=idx, replicate=a.replicate)
            rows.append(r); tf.flush()
            print("seed %2d %-6s %-34s geo_t=%s sensor_t=%s a_req=%s pre_rate=%s dev=%.3f (%.0fs)" % (
                seed, arm, r.get("cls", r.get("status")), r.get("geo_t"), r.get("sensor_t"),
                None if r.get("a_req") is None else round(r["a_req"], 2), r.get("pre_event_rate"),
                r.get("script_max_pos_dev") or 0.0, time.time() - t0), flush=True)
    tf.close()
    keys = sorted({k for r in rows for k in r})
    with open(out + "_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in rows]
    print("wrote %s_summary.csv, %s_ticks.csv, %s_config.json, %s_calib.json" % (out, out, out, out))


if __name__ == "__main__":
    main()
