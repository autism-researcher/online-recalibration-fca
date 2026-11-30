@echo off
REM Step 13: re-run of the lead-braking 3-seed pilots after addendum A10 (full and exogenous score).
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-2 --out pilot3b_lead > pilot3b_lead_full.log 2>&1
type pilot3b_lead_full.log
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-2 --out pilot3b_lead --risk exo > pilot3b_lead_exo.log 2>&1
type pilot3b_lead_exo.log
echo BOTH LEAD PILOT RUNS FINISHED
