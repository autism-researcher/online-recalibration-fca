# Step 3 (R2-m3): Table 2 with the clamp added (m = 0.02, N_s = 2500, gamma = 0.05), all 547 segments

Rate deviation (mean over segments); realized intervention rate in brackets.

| tau | fixed boundary | periodic batch | change-point batch | online (unclamped) | online + clamp (proposed) |
|---|---|---|---|---|---|
| 0.05 | 0.1086 (0.125) | 0.0961 (0.115) | 0.0368 (0.036) | 0.0036 (0.050) | 0.0240 (0.069) |
| 0.1 | 0.1399 (0.176) | 0.1268 (0.170) | 0.0628 (0.080) | 0.0033 (0.100) | 0.0408 (0.138) |
| 0.15 | 0.1622 (0.221) | 0.1484 (0.217) | 0.0842 (0.123) | 0.0032 (0.150) | 0.0553 (0.203) |
| 0.2 | 0.1795 (0.262) | 0.1655 (0.262) | 0.1028 (0.164) | 0.0031 (0.200) | 0.0678 (0.266) |

Per corpus at tau = 0.10:

| corpus | segments | fixed boundary | periodic batch | change-point batch | online (unclamped) | online + clamp (proposed) |
|---|---|---|---|---|---|---|
| highd | 117 | 0.2245 (0.238) | 0.2043 (0.227) | 0.0927 (0.036) | 0.0019 (0.100) | 0.0423 (0.140) |
| ngsim | 400 | 0.1192 (0.160) | 0.1071 (0.155) | 0.0551 (0.092) | 0.0038 (0.100) | 0.0411 (0.138) |
| waymo | 30 | 0.0870 (0.139) | 0.0878 (0.142) | 0.0491 (0.093) | 0.0028 (0.100) | 0.0309 (0.126) |

Fig. 3 panel B: online below fixed on 547/547 segments, clamp below fixed on 547/547.
