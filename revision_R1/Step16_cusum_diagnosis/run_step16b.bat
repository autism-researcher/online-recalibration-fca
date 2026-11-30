@echo off
REM Step 16b (R3-9): CUSUM sensitivity, k = 0.25. About 4 minutes.
cd /d E:\RESS_JRESS-D-26-07685\5_Revision_runs\Step16_cusum_diagnosis
python step16b_cusum_k025.py ..\data\compact_causal carla_weights.json ..\data\compact ..\pipeline_v1.3.0\results\final\causal\final_causal.json step16b_results.json --workers 2 > step16b_run.log 2>&1
type step16b_run.log | findstr /C:"SELF-CHECK" /C:"done in"
