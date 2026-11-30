# Step 4 (R2-M8): completed Tables 6 and 8, realized rates, and the full trade-off frontier

## Table 6 completed: share of danger steps not intervened (step missed); false-alarm rate in brackets

| measure | danger steps | fixed boundary | online (unclamped) | online, rate-matched (tau=0.14) | online + clamp (proposed) | fixed-TTC AEB |
|---|---|---|---|---|---|---|
| TTC<1.5s | 24,803 | 0.018 (0.173) | 0.271 (0.098) | 0.231 (0.138) | 0.013 (0.135) | 0.001 (0.002) |
| TTC<1.0s | 14,076 | 0.016 (0.174) | 0.202 (0.099) | 0.169 (0.139) | 0.010 (0.136) | 0.000 (0.004) |
| DRAC>3.4 | 24,745 | 0.029 (0.173) | 0.223 (0.098) | 0.188 (0.138) | 0.026 (0.135) | 0.067 (0.003) |
| DRAC>7.5 | 12,935 | 0.024 (0.174) | 0.142 (0.099) | 0.117 (0.139) | 0.019 (0.136) | 0.005 (0.004) |

## Table 8 completed: episodes missed / released (of multi-step episodes) / fully covered

| measure | episodes | multi-step | fixed boundary | online (unclamped) | online, rate-matched (tau=0.14) | online + clamp (proposed) | fixed-TTC AEB |
|---|---|---|---|---|---|---|---|
| TTC<1.5s | 5,177 | 4,405 | 0.012 / 0.010 / 0.974 | 0.031 / 0.421 / 0.603 | 0.021 / 0.365 / 0.661 | 0.004 / 0.015 / 0.980 | 0.000 / 0.000 / 0.997 |
| TTC<1.0s | 3,655 | 2,954 | 0.011 / 0.005 / 0.981 | 0.033 / 0.267 / 0.740 | 0.022 / 0.237 / 0.779 | 0.003 / 0.008 / 0.987 | 0.000 / 0.000 / 1.000 |
| DRAC>3.4 | 5,548 | 4,763 | 0.017 / 0.017 / 0.947 | 0.033 / 0.355 / 0.653 | 0.026 / 0.298 / 0.710 | 0.007 / 0.025 / 0.952 | 0.035 / 0.073 / 0.882 |
| DRAC>7.5 | 3,849 | 3,042 | 0.012 / 0.010 / 0.962 | 0.015 / 0.184 / 0.835 | 0.009 / 0.159 / 0.860 | 0.003 / 0.017 / 0.970 | 0.000 / 0.000 / 0.982 |

## Realized intervention rate (after warm-up, mean over segments); target 0.10

| arm | realized rate | relative to target |
|---|---|---|
| fixed-TTC AEB | 0.006 | -94% |
| online (unclamped) | 0.100 | -0% |
| clamp, inclusive window | 0.137 | +37% |
| online + clamp (proposed) | 0.138 | +38% |
| online, rate-matched (tau=0.14) | 0.140 | +40% |
| periodic batch | 0.170 | +70% |
| fixed boundary | 0.176 | +76% |

## Fig. 4 points: (rate deviation, mean-max under-protection)

Trailing (primary) reference:

- fixed boundary: (0.1399, 0.114)
- periodic batch: (0.1268, 0.161)
- change-point batch: (0.0628, 0.197)
- DtACI: (0.0594, 0.524)
- SAOCP-style: (0.0161, 0.505)
- decaying-step ACI, eta0=0.05: (0.0629, 0.116)
- decaying-step ACI, eta0=0.5: (0.0210, 0.186)
- U_t alone: (0.0797, 0.138)
- online_gamma 0.002: (0.0401, 0.098)
- online_gamma 0.005: (0.0233, 0.156)
- online_gamma 0.01: (0.0138, 0.220)
- online_gamma 0.02: (0.0077, 0.293)
- online_gamma 0.05: (0.0033, 0.413)
- online_gamma 0.1: (0.0016, 0.475)
- online_gamma 0.2: (0.0008, 0.551)
- clamp_margins clamp_m0.0: (0.0654, 0.127)
- clamp_margins clamp_m0.01: (0.0509, 0.135)
- clamp_margins clamp_m0.02: (0.0408, 0.143)
- clamp_margins clamp_m0.04: (0.0273, 0.159)

Centered (retrospective) reference:

- fixed boundary: (0.1399, 0.114)
- periodic batch: (0.1268, 0.168)
- change-point batch: (0.0628, 0.199)
- DtACI: (0.0594, 0.494)
- SAOCP-style: (0.0161, 0.478)
- decaying-step ACI, eta0=0.05: (0.0629, 0.131)
- decaying-step ACI, eta0=0.5: (0.0210, 0.157)
- U_t alone: (0.0797, 0.144)
- online_gamma 0.002: (0.0401, 0.121)
- online_gamma 0.005: (0.0233, 0.129)
- online_gamma 0.01: (0.0138, 0.184)
- online_gamma 0.02: (0.0077, 0.262)
- online_gamma 0.05: (0.0033, 0.382)
- online_gamma 0.1: (0.0016, 0.442)
- online_gamma 0.2: (0.0008, 0.522)
- clamp_margins clamp_m0.0: (0.0654, 0.104)
- clamp_margins clamp_m0.01: (0.0509, 0.111)
- clamp_margins clamp_m0.02: (0.0408, 0.118)
- clamp_margins clamp_m0.04: (0.0273, 0.133)

