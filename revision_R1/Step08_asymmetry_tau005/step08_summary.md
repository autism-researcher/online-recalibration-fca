# Step 8 (R3-7): the 19:1 step asymmetry at tau = 0.05

Update: B <- clip(B + gamma*(1[R > B] - tau)). Exceedance step up gamma*(1-tau), non-exceedance step down gamma*tau.
All 547 segments, gamma = 0.05. Self-check passed: tau = 0.10 reproduces the submitted run (largest float difference 2.1e-17).

| | tau = 0.05 | tau = 0.10 |
|---|---|---|
| step up / step down | 0.0475 / 0.0025 | 0.045 / 0.005 |
| ratio | **19:1** | 9:1 |

Unclamped online update:

| | tau = 0.05 | tau = 0.10 |
|---|---|---|
| rate deviation (realized rate) | 0.0036 (0.050) | 0.0033 (0.100) |
| mean-max under-protection, trailing / centered | 0.390 / 0.338 | 0.413 / 0.382 |
| mean under-protection, trailing / centered | 0.0192 / 0.0167 | 0.0195 / 0.0164 |
| share of steps above trailing reference | 28.6% | 29.5% |
| excursions above trailing reference: mean / p95 / max length (steps) | 26.4 / 108 / 395 | 13.7 / 60 / 409 |

Clamp (m = 0.02, N_s = 2500):

| | tau = 0.05 | tau = 0.10 |
|---|---|---|
| rate deviation (realized rate) | 0.024 (0.069) | 0.041 (0.138) |
| mean-max under-protection, trailing / centered | 0.157 / 0.127 | 0.143 / 0.118 |
| share of steps above trailing reference | 31.7% | 33.0% |
| excursions: mean / p95 / max length (steps) | 36.3 / 201 / 764 | 21.0 / 124 / 838 |

## Findings
* 19:1 at tau = 0.05 is confirmed (arithmetic).
* The reviewer's added clause ("further accelerating threshold overshoots") is NOT supported for the overshoot height:
  the upward step grows only 5.6% (0.045 -> 0.0475), and the unclamped mean-max under-protection is slightly
  lower at tau = 0.05 (0.390 vs 0.413 trailing; 0.338 vs 0.382 centered).
* What the larger asymmetry does change is recovery: the downward step halves, and excursions above the
  reference last about twice as long (mean 26.4 vs 13.7 steps; p95 108 vs 60). The share of time above is similar.
* Caveat: under-protection at the two tau values is measured against different reference quantiles (0.95 vs 0.90),
  so heights are compared in score units, not as the same quantity.
