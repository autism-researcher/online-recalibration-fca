@echo off
REM Step 19 (R2-M7): boundary rise and recovery around conflicts, by gamma. About 10-15 minutes.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step19_recovery
python step19_recovery.py ..\data\compact_causal ..\Step17_chattering\carla_weights.json ..\data\compact ..\pipeline_v1.3.0\results\final\causal\final_causal.json step19_results.json --workers 2 > step19_run.log 2>&1
type step19_run.log | findstr /C:"SELF-CHECK" /C:"done in"
