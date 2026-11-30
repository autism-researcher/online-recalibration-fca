# Step 2 (R2-M5): hold and hysteresis baselines, tau = 0.10, gamma = 0.05, all 547 segments

Self-check: fixed, online and clamp reproduce the submitted run (counts exact); H = 0 and delta = 0 equal the online update.

| arm | realized rate | rate dev. | composite missed | composite false alarm | TTC<1.5 s step missed | TTC<1.5 s episodes missed | TTC<1.5 s released | TTC<1.5 s full coverage | TTC<1.5 s false alarm |
|---|---|---|---|---|---|---|---|---|---|
| fixed boundary | 0.176 | 0.1399 | 0.007 | 0.159 | 0.018 | 0.0120 | 0.010 | 0.974 | 0.173 |
| unclamped online | 0.100 | 0.0033 | 0.610 | 0.094 | 0.271 | 0.0305 | 0.421 | 0.603 | 0.098 |
| clamp m=0.02 | 0.138 | 0.0408 | 0.006 | 0.120 | 0.013 | 0.0039 | 0.015 | 0.980 | 0.135 |
| online + hold 0.5 s | 0.528 | 0.4280 | 0.217 | 0.523 | 0.051 | 0.0164 | 0.054 | 0.926 | 0.527 |
| online + hold 1.0 s | 0.692 | 0.5916 | 0.078 | 0.687 | 0.022 | 0.0112 | 0.011 | 0.969 | 0.691 |
| online + hold 2.0 s | 0.847 | 0.7467 | 0.020 | 0.844 | 0.009 | 0.0058 | 0.003 | 0.987 | 0.846 |
| online + hysteresis 0.02 | 0.128 | 0.0284 | 0.555 | 0.122 | 0.223 | 0.0284 | 0.346 | 0.669 | 0.126 |
| online + hysteresis 0.05 | 0.540 | 0.4403 | 0.400 | 0.539 | 0.103 | 0.0207 | 0.168 | 0.825 | 0.539 |
| online + hysteresis 0.1 | 0.754 | 0.6543 | 0.206 | 0.753 | 0.027 | 0.0151 | 0.022 | 0.958 | 0.753 |

Release rate (released / multi-step episodes) and step-missed on all four measures:

| arm | released TTC<1.5 | TTC<1.0 | DRAC>3.4 | DRAC>7.5 | step missed TTC<1.5 | TTC<1.0 | DRAC>3.4 | DRAC>7.5 |
|---|---|---|---|---|---|---|---|---|
| fixed boundary | 0.010 | 0.005 | 0.017 | 0.010 | 0.018 | 0.016 | 0.029 | 0.024 |
| unclamped online | 0.421 | 0.267 | 0.355 | 0.184 | 0.271 | 0.202 | 0.223 | 0.142 |
| clamp m=0.02 | 0.015 | 0.008 | 0.025 | 0.017 | 0.013 | 0.010 | 0.026 | 0.019 |
| online + hold 0.5 s | 0.054 | 0.031 | 0.035 | 0.017 | 0.051 | 0.038 | 0.040 | 0.023 |
| online + hold 1.0 s | 0.011 | 0.007 | 0.006 | 0.002 | 0.022 | 0.018 | 0.019 | 0.011 |
| online + hold 2.0 s | 0.003 | 0.002 | 0.002 | 0.001 | 0.009 | 0.007 | 0.009 | 0.006 |
| online + hysteresis 0.02 | 0.346 | 0.205 | 0.278 | 0.141 | 0.223 | 0.162 | 0.181 | 0.113 |
| online + hysteresis 0.05 | 0.168 | 0.076 | 0.126 | 0.064 | 0.103 | 0.063 | 0.089 | 0.054 |
| online + hysteresis 0.1 | 0.022 | 0.007 | 0.022 | 0.013 | 0.027 | 0.018 | 0.034 | 0.019 |
