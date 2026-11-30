@echo off
REM Step 13 pilot (3 seeds) for the two Town04 scenarios, full and exogenous score.
REM Run from E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2 with the CARLA server running.
REM Each run is also written to a log file pilot3_*.log.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-2 --out pilot3_lead > pilot3_lead_full.log 2>&1
type pilot3_lead_full.log
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-2 --out pilot3_lead --risk exo > pilot3_lead_exo.log 2>&1
type pilot3_lead_exo.log
python carla_v2_scenarios.py --scenario cut_in --scan event_scan_Town04.json --seeds 0-2 --out pilot3_cut > pilot3_cut_full.log 2>&1
type pilot3_cut_full.log
python carla_v2_scenarios.py --scenario cut_in --scan event_scan_Town04.json --seeds 0-2 --out pilot3_cut --risk exo > pilot3_cut_exo.log 2>&1
type pilot3_cut_exo.log
echo ALL FOUR PILOT RUNS FINISHED
