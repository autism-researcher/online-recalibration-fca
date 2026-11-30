@echo off
REM Step 16 (R3-9): CUSUM change-point baseline diagnosis. About 2-4 minutes.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step16_cusum_diagnosis
python step16_cusum_diagnosis.py ..\data\compact_causal carla_weights.json ..\data\compact ..\pipeline_v1.3.0\results\final\causal\final_causal.json step16_results.json --workers 2 > step16_run.log 2>&1
type step16_run.log | findstr /C:"SELF-CHECK" /C:"done in"
