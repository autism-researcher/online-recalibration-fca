@echo off
REM A14 rest: the four gradrl parts that failed at 18:16 (CARLA not reachable).
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step13_CARLA_v2
echo START REST %date% %time% > graded_progress_rest.txt
python carla_v2_graded_arm.py --mode gradrl --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out gradrl_cut --replicate A --arms fixed,online,clamp --no-render > gradrl_cut_A.log 2>&1
echo gradrl cut full done %time% >> graded_progress_rest.txt
python carla_v2_graded_arm.py --mode gradrl --scenario cut_in --scan event_scan_Town04.json --seeds 0-49 --out gradrl_cut --replicate A --arms fixed,online,clamp --risk exo --no-render > gradrl_cut_A_exo.log 2>&1
echo gradrl cut exo done %time% >> graded_progress_rest.txt
python carla_v2_graded_arm.py --mode gradrl --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out gradrl_cross --replicate A --arms fixed,online,clamp --no-render > gradrl_cross_A.log 2>&1
echo gradrl cross full done %time% >> graded_progress_rest.txt
python carla_v2_graded_arm.py --mode gradrl --scenario crossing --scan event_scan_crossing_Town01.json --seeds 0-49 --out gradrl_cross --replicate A --arms fixed,online,clamp --risk exo --no-render > gradrl_cross_A_exo.log 2>&1
echo gradrl cross exo done %time% >> graded_progress_rest.txt
echo END %date% %time% >> graded_progress_rest.txt
echo GRADED REST FINISHED
