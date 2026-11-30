# Step 2b (R2-M5): rate-coupled hold and hysteresis (boundary learns from the enforced decision), tau = 0.10, gamma = 0.05, all 547 segments

Self-check: fixed, online and clamp reproduce the submitted run (counts exact); H = 0 and delta = 0 equal the online update (boundary and decisions).

| arm | realized rate | rate dev. | composite missed | composite false alarm | TTC<1.5 s step missed | TTC<1.5 s episodes missed | TTC<1.5 s released | TTC<1.5 s full coverage | TTC<1.5 s false alarm |
|---|---|---|---|---|---|---|---|---|---|
| fixed boundary | 0.176 | 0.1399 | 0.007 | 0.159 | 0.018 | 0.0120 | 0.010 | 0.974 | 0.173 |
| unclamped online | 0.100 | 0.0033 | 0.610 | 0.094 | 0.271 | 0.0305 | 0.421 | 0.603 | 0.098 |
| clamp m=0.02 | 0.138 | 0.0408 | 0.006 | 0.120 | 0.013 | 0.0039 | 0.015 | 0.980 | 0.135 |
| online + hold 0.5 s (rate-coupled) | 0.100 | 0.0061 | 0.552 | 0.093 | 0.246 | 0.1706 | 0.116 | 0.701 | 0.098 |
| online + hold 1.0 s (rate-coupled) | 0.111 | 0.0151 | 0.547 | 0.104 | 0.314 | 0.3025 | 0.035 | 0.640 | 0.109 |
| online + hold 2.0 s (rate-coupled) | 0.162 | 0.0618 | 0.524 | 0.155 | 0.387 | 0.3807 | 0.028 | 0.569 | 0.160 |
| online + hysteresis 0.02 (rate-coupled) | 0.100 | 0.0034 | 0.603 | 0.094 | 0.263 | 0.0342 | 0.389 | 0.628 | 0.098 |
| online + hysteresis 0.05 (rate-coupled) | 0.100 | 0.0034 | 0.596 | 0.094 | 0.256 | 0.0435 | 0.347 | 0.650 | 0.098 |
| online + hysteresis 0.1 (rate-coupled) | 0.100 | 0.0037 | 0.583 | 0.094 | 0.239 | 0.0612 | 0.291 | 0.678 | 0.098 |

Release rate and step-missed on all four measures:

| arm | released TTC<1.5 | TTC<1.0 | DRAC>3.4 | DRAC>7.5 | step missed TTC<1.5 | TTC<1.0 | DRAC>3.4 | DRAC>7.5 |
|---|---|---|---|---|---|---|---|---|
| fixed boundary | 0.010 | 0.005 | 0.017 | 0.010 | 0.018 | 0.016 | 0.029 | 0.024 |
| unclamped online | 0.421 | 0.267 | 0.355 | 0.184 | 0.271 | 0.202 | 0.223 | 0.142 |
| clamp m=0.02 | 0.015 | 0.008 | 0.025 | 0.017 | 0.013 | 0.010 | 0.026 | 0.019 |
| online + hold 0.5 s (rate-coupled) | 0.116 | 0.078 | 0.084 | 0.051 | 0.246 | 0.214 | 0.226 | 0.182 |
| online + hold 1.0 s (rate-coupled) | 0.035 | 0.022 | 0.030 | 0.016 | 0.314 | 0.292 | 0.312 | 0.281 |
| online + hold 2.0 s (rate-coupled) | 0.028 | 0.023 | 0.023 | 0.017 | 0.387 | 0.373 | 0.396 | 0.369 |
| online + hysteresis 0.02 (rate-coupled) | 0.389 | 0.246 | 0.322 | 0.172 | 0.263 | 0.198 | 0.216 | 0.137 |
| online + hysteresis 0.05 (rate-coupled) | 0.347 | 0.212 | 0.284 | 0.154 | 0.256 | 0.191 | 0.208 | 0.133 |
| online + hysteresis 0.1 (rate-coupled) | 0.291 | 0.176 | 0.230 | 0.127 | 0.239 | 0.181 | 0.194 | 0.127 |
