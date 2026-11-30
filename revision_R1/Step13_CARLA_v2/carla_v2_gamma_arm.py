#!/usr/bin/env python3
"""
RESS revision, Step 13, addendum A12 (R2-M7 / R2-M8): small step size in closed loop.

Runs the FROZEN harness carla_v2_scenarios.py unchanged, with one setting overridden: the ACI step
size gamma (CFG["GAMMA"]), for the online and clamp arms only. Everything else (scenarios, seeds,
calibration, risk score, detectors, validity checks) is identical to the frozen full run.

USAGE (CARLA server running):
  python carla_v2_gamma_arm.py --gamma 0.002 --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out g0002_lead --replicate A --arms online,clamp --no-render [--risk exo]
Output names get the suffix as in the frozen harness (e.g. g0002_lead_A_summary.csv, g0002_lead_A_exo_summary.csv).
"""
import hashlib, os, sys

FROZEN_SHA = "e0b89cd2acdb382c74742bc566f280ff01a16df26a4cb077853b666fd79a458a"
here = os.path.dirname(os.path.abspath(__file__))
sha = hashlib.sha256(open(os.path.join(here, "carla_v2_scenarios.py"), "rb").read()).hexdigest()
if sha != FROZEN_SHA:
    sys.exit("carla_v2_scenarios.py is not the frozen version (sha256 %s)" % sha)

argv = sys.argv[1:]
if "--gamma" not in argv:
    sys.exit("--gamma is required")
i = argv.index("--gamma"); gamma = float(argv[i + 1]); del argv[i:i + 2]
if not (0.0 < gamma <= 1.0):
    sys.exit("gamma out of range")

sys.path.insert(0, here)
import carla_v2_scenarios as S
S.CFG["GAMMA"] = gamma
print("A12: frozen harness sha256 %s..., GAMMA overridden to %g" % (sha[:16], gamma), flush=True)
sys.argv = [os.path.join(here, "carla_v2_scenarios.py")] + argv
S.main()
