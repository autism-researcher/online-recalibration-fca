@echo off
REM Step 13 addendum A13 (R3-6): actuation filters (minimum on-time, moving average); online and clamp arms.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
echo START %date% %time% > filter_progress.txt
python carla_v2_filter_arm.py --filter minon --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out fmin_lead --replicate A --arms online,clamp --no-render > fmin_lead_A.log 2>&1
echo minon lead full done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter minon --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out fmin_lead --replicate A --arms online,clamp --risk exo --no-render > fmin_lead_A_exo.log 2>&1
echo minon lead exo done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter minon --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out fmin_cut --replicate A --arms online,clamp --no-render > fmin_cut_A.log 2>&1
echo minon cut full done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter minon --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out fmin_cut --replicate A --arms online,clamp --risk exo --no-render > fmin_cut_A_exo.log 2>&1
echo minon cut exo done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter minon --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out fmin_cross --replicate A --arms online,clamp --no-render > fmin_cross_A.log 2>&1
echo minon cross full done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter minon --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out fmin_cross --replicate A --arms online,clamp --risk exo --no-render > fmin_cross_A_exo.log 2>&1
echo minon cross exo done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter ma --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out fma_lead --replicate A --arms online,clamp --no-render > fma_lead_A.log 2>&1
echo ma lead full done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter ma --scenario lead_brake --scan event_scan_Town04.json --seeds 0-49 --out fma_lead --replicate A --arms online,clamp --risk exo --no-render > fma_lead_A_exo.log 2>&1
echo ma lead exo done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter ma --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out fma_cut --replicate A --arms online,clamp --no-render > fma_cut_A.log 2>&1
echo ma cut full done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter ma --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out fma_cut --replicate A --arms online,clamp --risk exo --no-render > fma_cut_A_exo.log 2>&1
echo ma cut exo done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter ma --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out fma_cross --replicate A --arms online,clamp --no-render > fma_cross_A.log 2>&1
echo ma cross full done %time% >> filter_progress.txt
python carla_v2_filter_arm.py --filter ma --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out fma_cross --replicate A --arms online,clamp --risk exo --no-render > fma_cross_A_exo.log 2>&1
echo ma cross exo done %time% >> filter_progress.txt
echo END %date% %time% >> filter_progress.txt
echo FILTER RUN FINISHED
