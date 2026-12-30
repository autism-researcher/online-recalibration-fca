# Table 4: rate deviation; clamp with (m = 0.02, N_s = 2500, gamma = 0.05), all segments

Rate deviation (mean over segments); realized intervention rate in brackets.

| tau | fixed boundary | periodic batch | change-point batch | online (unclamped) | online + clamp (proposed) |
|---|---|---|---|---|---|
| 0.05 | 0.1124 (0.125) | 0.1029 (0.118) | 0.0393 (0.032) | 0.0032 (0.050) | 0.0239 (0.069) |
| 0.1 | 0.1423 (0.175) | 0.1305 (0.168) | 0.0664 (0.072) | 0.0031 (0.100) | 0.0392 (0.135) |
| 0.15 | 0.1652 (0.221) | 0.1517 (0.215) | 0.0886 (0.114) | 0.0030 (0.150) | 0.0528 (0.200) |
| 0.2 | 0.1842 (0.267) | 0.1683 (0.259) | 0.1075 (0.156) | 0.0030 (0.200) | 0.0649 (0.262) |

Per corpus at tau = 0.10:

| corpus | segments | fixed boundary | periodic batch | change-point batch | online (unclamped) | online + clamp (proposed) |
|---|---|---|---|---|---|---|
| highd | 119 | 0.2040 (0.213) | 0.2014 (0.221) | 0.0895 (0.036) | 0.0019 (0.100) | 0.0424 (0.139) |
| ngsim | 247 | 0.1193 (0.163) | 0.1007 (0.147) | 0.0559 (0.088) | 0.0037 (0.100) | 0.0378 (0.134) |
| waymo | 30 | 0.0865 (0.114) | 0.0940 (0.132) | 0.0613 (0.078) | 0.0032 (0.100) | 0.0377 (0.133) |

Fig. 3 panel B: online below fixed on 396/396 segments, clamp below fixed on 396/396.
