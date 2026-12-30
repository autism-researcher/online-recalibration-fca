# Parts of Tables 9 and 10, realized rates, and points of Fig. 4

## Table 9, part: share of danger steps without intervention; false-alarm rate in brackets

| measure | danger steps | fixed boundary | online (unclamped) | online, rate-matched (tau=0.14) | online + clamp (proposed) | fixed-TTC AEB |
|---|---|---|---|---|---|---|
| TTC<1.5s | 16,881 | 0.043 (0.172) | 0.747 (0.100) | 0.700 (0.139) | 0.066 (0.133) | 0.059 (0.003) |
| TTC<1.0s | 7,068 | 0.061 (0.174) | 0.760 (0.100) | 0.716 (0.140) | 0.084 (0.134) | 0.095 (0.005) |
| DRAC>3.4 | 3,066 | 0.079 (0.174) | 0.661 (0.100) | 0.616 (0.140) | 0.106 (0.135) | 0.158 (0.006) |
| DRAC>7.5 | 1,050 | 0.113 (0.174) | 0.738 (0.100) | 0.686 (0.140) | 0.174 (0.135) | 0.246 (0.006) |

## Table 10, part: episodes missed / released (of multi-step episodes) / fully covered

| measure | episodes | multi-step | fixed boundary | online (unclamped) | online, rate-matched (tau=0.14) | online + clamp (proposed) | fixed-TTC AEB |
|---|---|---|---|---|---|---|---|
| TTC<1.5s | 2,819 | 2,502 | 0.039 / 0.053 / 0.900 | 0.333 / 0.529 / 0.150 | 0.257 / 0.580 / 0.176 | 0.041 / 0.096 / 0.851 | 0.050 / 0.126 / 0.827 |
| TTC<1.0s | 1,281 | 1,155 | 0.043 / 0.092 / 0.859 | 0.363 / 0.492 / 0.141 | 0.286 / 0.545 / 0.158 | 0.043 / 0.151 / 0.803 | 0.057 / 0.196 / 0.753 |
| DRAC>3.4 | 795 | 613 | 0.101 / 0.090 / 0.811 | 0.397 / 0.383 / 0.234 | 0.355 / 0.408 / 0.257 | 0.108 / 0.170 / 0.738 | 0.164 / 0.259 / 0.618 |
| DRAC>7.5 | 383 | 253 | 0.123 / 0.126 / 0.778 | 0.632 / 0.261 / 0.172 | 0.554 / 0.348 / 0.191 | 0.180 / 0.281 / 0.627 | 0.219 / 0.415 / 0.496 |

## Realized intervention rate (after warm-up, mean over segments); target 0.10

| arm | realized rate | relative to target |
|---|---|---|
| fixed-TTC AEB | 0.006 | -94% |
| online (unclamped) | 0.100 | +0% |
| clamp, inclusive window | 0.135 | +35% |
| online + clamp (proposed) | 0.135 | +35% |
| online, rate-matched (tau=0.14) | 0.140 | +40% |
| periodic batch | 0.168 | +68% |
| fixed boundary | 0.175 | +75% |

## Fig. 4 points: (rate deviation, mean-max under-protection)

Trailing (primary) reference:

- fixed boundary: (0.1423, 0.136)
- periodic batch: (0.1305, 0.170)
- change-point batch: (0.0664, 0.207)
- DtACI: (0.0614, 0.429)
- SAOCP-style: (0.0166, 0.434)
- decaying-step ACI, eta0=0.05: (0.0629, 0.126)
- decaying-step ACI, eta0=0.5: (0.0216, 0.191)
- U_t alone: (0.0817, 0.145)
- online_gamma 0.002: (0.0413, 0.105)
- online_gamma 0.005: (0.0240, 0.167)
- online_gamma 0.01: (0.0138, 0.223)
- online_gamma 0.02: (0.0075, 0.271)
- online_gamma 0.05: (0.0031, 0.327)
- online_gamma 0.1: (0.0015, 0.375)
- online_gamma 0.2: (0.0007, 0.456)
- clamp_margins clamp_m0.0: (0.0667, 0.130)
- clamp_margins clamp_m0.01: (0.0502, 0.138)
- clamp_margins clamp_m0.02: (0.0392, 0.146)
- clamp_margins clamp_m0.04: (0.0250, 0.160)

Centered (retrospective) reference:

- fixed boundary: (0.1423, 0.135)
- periodic batch: (0.1305, 0.175)
- change-point batch: (0.0664, 0.207)
- DtACI: (0.0614, 0.378)
- SAOCP-style: (0.0166, 0.390)
- decaying-step ACI, eta0=0.05: (0.0629, 0.141)
- decaying-step ACI, eta0=0.5: (0.0216, 0.155)
- U_t alone: (0.0817, 0.151)
- online_gamma 0.002: (0.0413, 0.126)
- online_gamma 0.005: (0.0240, 0.137)
- online_gamma 0.01: (0.0138, 0.179)
- online_gamma 0.02: (0.0075, 0.223)
- online_gamma 0.05: (0.0031, 0.279)
- online_gamma 0.1: (0.0015, 0.327)
- online_gamma 0.2: (0.0007, 0.409)
- clamp_margins clamp_m0.0: (0.0667, 0.094)
- clamp_margins clamp_m0.01: (0.0502, 0.100)
- clamp_margins clamp_m0.02: (0.0392, 0.107)
- clamp_margins clamp_m0.04: (0.0250, 0.119)

