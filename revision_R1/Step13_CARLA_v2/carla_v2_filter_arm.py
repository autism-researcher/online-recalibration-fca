#!/usr/bin/env python3
"""
RESS revision, Step 13 addendum A13 (R3-6): actuation filters against chattering, in closed loop.

Runs the FROZEN harness carla_v2_scenarios.py unchanged (sha256 checked) and inserts a filter between the
supervisor's decision and the brake, for the online and clamp arms only. The supervisor itself (boundary,
update, clamp) is untouched: it still learns from its own unfiltered decision I_t. Only the brake command
changes. Filters (fixed before running, 26 Nov 2026):
  minon : minimum on-time. After any I_t = 1 the brake stays fully applied for at least 0.5 s
          (10 ticks at 20 Hz). No delay at onset; brief pulses become 0.5 s brake applications.
  ma    : moving average, the filter element of the IV 2027 supervisory law. Brake level = mean of I_t over
          the last 0.55 s (11 ticks); graded brake 0..1. Brief pulses become light braking; a sustained
          intervention ramps to full brake over 0.55 s (onset delay).
The standstill hold (A3) is unchanged. At standstill (speed < HOLD_V = 0.1 m/s) any brake command is full
brake, as in the frozen harness, so a graded moving-average level never weakens the hold.
Notes: (1) in this harness "fire" (used for pre-event rate and brake-onset bookkeeping) is the FILTERED
command, i.e. a non-zero brake command; (2) the logged B_fast is the inner supervisor's fast boundary.

USAGE (CARLA server running):
  python carla_v2_filter_arm.py --filter minon --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out fmin_lead --replicate A --arms online,clamp --no-render [--risk exo]
"""
import hashlib, os, sys
from collections import deque

FROZEN_SHA = "e0b89cd2acdb382c74742bc566f280ff01a16df26a4cb077853b666fd79a458a"
here = os.path.dirname(os.path.abspath(__file__))
sha = hashlib.sha256(open(os.path.join(here, "carla_v2_scenarios.py"), "rb").read()).hexdigest()
if sha != FROZEN_SHA:
    sys.exit("carla_v2_scenarios.py is not the frozen version (sha256 %s)" % sha)

argv = sys.argv[1:]
if "--filter" not in argv:
    sys.exit("--filter minon|ma is required")
i = argv.index("--filter"); mode = argv[i + 1]; del argv[i:i + 2]
if mode not in ("minon", "ma"):
    sys.exit("filter must be minon or ma")

sys.path.insert(0, here)
import carla_v2_scenarios as S

MINON_TICKS = 10      # 0.5 s at DT = 0.05
MA_TICKS = 11         # 0.55 s at DT = 0.05
S.CFG["FILTER"] = dict(mode=mode, minon_ticks=MINON_TICKS, ma_ticks=MA_TICKS)
FULL = S.CFG["HARD_BRAKE"]


class FilteredSup(object):
    def __init__(self, inner):
        self.inner = inner; self.since = 10 ** 9; self.buf = deque(maxlen=MA_TICKS)
        self.name = getattr(inner, "name", "?")
        S.CFG["HARD_BRAKE"] = FULL            # every episode starts with the frozen brake level

    @property
    def B(self):                              # read by the harness for the B_fast log column
        return self.inner.B

    def step(self, R, ttc):
        raw, B = self.inner.step(R, ttc)
        if mode == "minon":
            self.since = 0 if raw else self.since + 1
            S.CFG["HARD_BRAKE"] = FULL
            return (self.since < MINON_TICKS), B
        self.buf.append(1.0 if raw else 0.0)
        level = sum(self.buf) / float(MA_TICKS)
        S.CFG["HARD_BRAKE"] = level if level > 0 else FULL
        return (level > 0), B


_orig_drive = S.drive_ego
def drive_ego(ego, route, s_ego, speed, fire, target, cruise):
    level = S.CFG["HARD_BRAKE"]
    if fire and speed < S.CFG["HOLD_V"]:
        S.CFG["HARD_BRAKE"] = FULL            # standstill: full brake, as in the frozen harness
    try:
        return _orig_drive(ego, route, s_ego, speed, fire, target, cruise)
    finally:
        S.CFG["HARD_BRAKE"] = level
S.drive_ego = drive_ego

_orig = S.make_supervisor
def make_supervisor(arm, *a):
    sup = _orig(arm, *a)
    return FilteredSup(sup) if arm in ("online", "clamp") else sup
S.make_supervisor = make_supervisor

print("A13: frozen harness sha256 %s..., filter %s (min-on %d ticks, moving average %d ticks)"
      % (sha[:16], mode, MINON_TICKS, MA_TICKS), flush=True)
sys.argv = [os.path.join(here, "carla_v2_scenarios.py")] + argv
S.main()
