@echo off
REM Step 17 (R3-6): chattering of the intervention signal. About 4-6 minutes.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step17_chattering
python step17_chattering.py ..\data\compact_causal carla_weights.json ..\data\compact ..\pipeline_v1.3.0\results\final\causal\final_causal.json step17_results.json --workers 2 > step17_run.log 2>&1
type step17_run.log | findstr /C:"SELF-CHECK" /C:"done in"
