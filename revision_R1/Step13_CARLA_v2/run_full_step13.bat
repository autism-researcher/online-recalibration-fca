@echo off
REM Step 13 full run (frozen; see step13_freeze_record.md). Rendering off. Logs: full_*.log
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
echo START %date% %time% > full_progress.txt
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out full_lead --replicate A --no-render > full_lead_A.log 2>&1
echo lead A done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out full_cut --replicate A --no-render > full_cut_A.log 2>&1
echo cut A done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out full_lead --replicate A --risk exo --no-render > full_lead_A_exo.log 2>&1
echo lead A exo done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out full_cut --replicate A --risk exo --no-render > full_cut_A_exo.log 2>&1
echo cut A exo done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out full_lead --replicate B --no-render > full_lead_B.log 2>&1
echo lead B done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out full_cut --replicate B --no-render > full_cut_B.log 2>&1
echo cut B done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out full_cross --replicate A --no-render > full_cross_A.log 2>&1
echo cross A done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out full_cross --replicate A --risk exo --no-render > full_cross_A_exo.log 2>&1
echo cross A exo done %time% >> full_progress.txt
python carla_v2_scenarios.py --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out full_cross --replicate B --no-render > full_cross_B.log 2>&1
echo cross B done %time% >> full_progress.txt
echo END %date% %time% >> full_progress.txt
echo FULL RUN FINISHED
