#!/usr/bin/env python3
"""
RESS revision, Step 13 addendum A14 (R3-6): a graded supervisory-to-brake interface, in closed loop.

Runs the FROZEN harness carla_v2_scenarios.py unchanged (sha256 checked) and replaces the binary
"full brake when I_t = 1" by a graded command for the fixed, online and clamp arms. The supervisors
themselves are unchanged and still learn from their own decision I_t = 1[R_t > B_t] (B_t = boundary used
for that decision; for the clamp, B_eff).

Interface (fixed before running, 27 Nov 2026; see carla_v2_design_addendum_A14.md):
  exceedance level  s_t = clip((R_t - B_t) / delta, 0, 1),  delta = clip(IQR/2, 0.06, 0.18) of the
                    1,200 calibration scores (the IV 2027 scale rule; gives 0.06 in every run here)
  blend             throttle = (1 - c_t) * u_cruise,  brake = c_t       (IV 2027 blend form)
  mode "grad"   :   c_t = s_t
  mode "gradrl" :   c_t = max(s_t, c_{t-1} - 0.40 * dt)   (onset immediate; release limited to 40%/s,
                    the IV 2027 rate limit)
  standstill    :   if c_t > 0 and speed < HOLD_V (0.1 m/s) the brake is full, as in the frozen harness;
                    the harness's standstill hold (A3) still applies full brake when it is active.
"fire" (used by the harness for the pre-event rate, brake onsets and the standstill hold) is c_t > 0.

USAGE (CARLA server running):
  python carla_v2_graded_arm.py --mode grad --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out grad_lead --replicate A --arms fixed,online,clamp --no-render [--risk exo]
"""
import hashlib, os, sys
import numpy as np

FROZEN_SHA = "e0b89cd2acdb382c74742bc566f280ff01a16df26a4cb077853b666fd79a458a"
here = os.path.dirname(os.path.abspath(__file__))
sha = hashlib.sha256(open(os.path.join(here, "carla_v2_scenarios.py"), "rb").read()).hexdigest()
if sha != FROZEN_SHA:
    sys.exit("carla_v2_scenarios.py is not the frozen version (sha256 %s)" % sha)

argv = sys.argv[1:]
if "--mode" not in argv:
    sys.exit("--mode grad|gradrl is required")
i = argv.index("--mode"); mode = argv[i + 1]; del argv[i:i + 2]
if mode not in ("grad", "gradrl"):
    sys.exit("mode must be grad or gradrl")

sys.path.insert(0, here)
import carla_v2_scenarios as S
import carla

DELTA_MIN, DELTA_MAX, RATE = 0.06, 0.18, 0.40
DT = S.CFG["DT"]
FULL = S.CFG["HARD_BRAKE"]
S.CFG["GRADED"] = dict(mode=mode, delta_rule="clip(IQR/2, 0.06, 0.18) of calibration scores",
                       release_rate_per_s=RATE if mode == "gradrl" else None)
STATE = {"c": 0.0}


def delta_from(calib_R):
    q75, q25 = np.percentile(np.asarray(calib_R, float), [75, 25])
    return float(min(DELTA_MAX, max(DELTA_MIN, (q75 - q25) / 2.0)))


class GradedSup(object):
    def __init__(self, inner, delta):
        self.inner = inner; self.delta = delta; self.c = 0.0
        self.name = getattr(inner, "name", "?")
        STATE["c"] = 0.0

    @property
    def B(self):                              # read by the harness for the B_fast log column
        return self.inner.B

    def step(self, R, ttc):
        B_used = self.inner.B                 # boundary used for this decision (fixed, online)
        raw, B = self.inner.step(R, ttc)
        if self.name == "clamp":
            B_used = B                        # clamp returns its enforced boundary B_eff
        s = min(1.0, max(0.0, (R - B_used) / self.delta))
        c = max(s, self.c - RATE * DT) if mode == "gradrl" else s
        self.c = c; STATE["c"] = c
        return (c > 0.0), B


def drive_ego(ego, route, s_ego, speed, fire, target, cruise):
    if not fire:
        return _orig_drive(ego, route, s_ego, speed, fire, target, cruise)
    x, y, _, _ = route.pose(s_ego + S.CFG["LOOKAHEAD_M"])
    tf = ego.get_transform(); yaw = S.math.radians(tf.rotation.yaw)
    err = S.yaw_diff_rad(S.math.atan2(y - tf.location.y, x - tf.location.x), yaw)
    st = max(-1.0, min(1.0, err / (S.math.pi / 4.0)))
    c = STATE["c"]
    if c <= 0.0:
        c = FULL                              # fire without a graded command = standstill hold: full brake
    if speed < S.CFG["HOLD_V"]:
        c = FULL                              # standstill: full brake, as in the frozen harness
    if c >= 1.0:
        th = 0.0
    else:
        th = (1.0 - c) * cruise.throttle(target, speed, DT)
    ego.apply_control(carla.VehicleControl(throttle=th, brake=c, steer=st))
    return th, c, st


_orig_drive = S.drive_ego
S.drive_ego = drive_ego

_orig_make = S.make_supervisor
def make_supervisor(arm, *a):
    sup = _orig_make(arm, *a)
    if arm in ("fixed", "online", "clamp"):
        calib_R = a[-1]
        return GradedSup(sup, delta_from(calib_R))
    STATE["c"] = 0.0
    return sup
S.make_supervisor = make_supervisor

print("A14: frozen harness sha256 %s..., graded interface mode %s" % (sha[:16], mode), flush=True)
if __name__ == "__main__":
    sys.argv = [os.path.join(here, "carla_v2_scenarios.py")] + argv
    S.main()
