@echo off
REM Step 13 addendum A12 (R2-M7/M8): online and clamp arms with gamma = 0.002, frozen harness otherwise.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
echo START %date% %time% > g0002_progress.txt
python carla_v2_gamma_arm.py --gamma 0.002 --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out g0002_lead --replicate A --arms online,clamp --no-render > g0002_lead_A.log 2>&1
echo lead full done %time% >> g0002_progress.txt
python carla_v2_gamma_arm.py --gamma 0.002 --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out g0002_lead --replicate A --arms online,clamp --risk exo --no-render > g0002_lead_A_exo.log 2>&1
echo lead exo done %time% >> g0002_progress.txt
python carla_v2_gamma_arm.py --gamma 0.002 --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out g0002_cut --replicate A --arms online,clamp --no-render > g0002_cut_A.log 2>&1
echo cut full done %time% >> g0002_progress.txt
python carla_v2_gamma_arm.py --gamma 0.002 --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out g0002_cut --replicate A --arms online,clamp --risk exo --no-render > g0002_cut_A_exo.log 2>&1
echo cut exo done %time% >> g0002_progress.txt
python carla_v2_gamma_arm.py --gamma 0.002 --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out g0002_cross --replicate A --arms online,clamp --no-render > g0002_cross_A.log 2>&1
echo cross full done %time% >> g0002_progress.txt
python carla_v2_gamma_arm.py --gamma 0.002 --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out g0002_cross --replicate A --arms online,clamp --risk exo --no-render > g0002_cross_A_exo.log 2>&1
echo cross exo done %time% >> g0002_progress.txt
echo END %date% %time% >> g0002_progress.txt
echo GAMMA RUN FINISHED
