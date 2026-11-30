@echo off
REM Step 13 addendum A14 (R3-6): graded supervisory-to-brake interface; fixed, online and clamp arms.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
echo START %date% %time% > graded_progress.txt
python carla_v2_graded_arm.py --mode grad --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out grad_lead --replicate A --arms fixed,online,clamp --no-render > grad_lead_A.log 2>&1
echo grad lead full done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode grad --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out grad_lead --replicate A --arms fixed,online,clamp --risk exo --no-render > grad_lead_A_exo.log 2>&1
echo grad lead exo done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode grad --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out grad_cut --replicate A --arms fixed,online,clamp --no-render > grad_cut_A.log 2>&1
echo grad cut full done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode grad --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out grad_cut --replicate A --arms fixed,online,clamp --risk exo --no-render > grad_cut_A_exo.log 2>&1
echo grad cut exo done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode grad --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out grad_cross --replicate A --arms fixed,online,clamp --no-render > grad_cross_A.log 2>&1
echo grad cross full done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode grad --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out grad_cross --replicate A --arms fixed,online,clamp --risk exo --no-render > grad_cross_A_exo.log 2>&1
echo grad cross exo done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode gradrl --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out gradrl_lead --replicate A --arms fixed,online,clamp --no-render > gradrl_lead_A.log 2>&1
echo gradrl lead full done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode gradrl --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out gradrl_lead --replicate A --arms fixed,online,clamp --risk exo --no-render > gradrl_lead_A_exo.log 2>&1
echo gradrl lead exo done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode gradrl --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out gradrl_cut --replicate A --arms fixed,online,clamp --no-render > gradrl_cut_A.log 2>&1
echo gradrl cut full done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode gradrl --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out gradrl_cut --replicate A --arms fixed,online,clamp --risk exo --no-render > gradrl_cut_A_exo.log 2>&1
echo gradrl cut exo done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode gradrl --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out gradrl_cross --replicate A --arms fixed,online,clamp --no-render > gradrl_cross_A.log 2>&1
echo gradrl cross full done %time% >> graded_progress.txt
python carla_v2_graded_arm.py --mode gradrl --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out gradrl_cross --replicate A --arms fixed,online,clamp --risk exo --no-render > gradrl_cross_A_exo.log 2>&1
echo gradrl cross exo done %time% >> graded_progress.txt
echo END %date% %time% >> graded_progress.txt
echo GRADED RUN FINISHED
