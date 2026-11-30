# Step 6 (R3-8): weight sum 0.94 versus clip_[0,1]

Sum of frozen weights: 0.94. Observed risk score range per corpus: highd [0.066, 0.597]; ngsim [0.005, 0.940]; waymo [0.007, 0.688]

Steps after warm-up (all 547 segments) at which the boundary is at or above 0.94, at or above the segment's maximum score, exactly 1 (upper clip binding) or exactly 0 (lower clip binding):

| gamma | boundary | steps | >= 0.94 | >= segment max score | = 1 | = 0 | segments reaching 0.94 | largest value |
|---|---|---|---|---|---|---|---|---|
| 0.002 | online (unclamped) | 7,384,500 | 0 | 90 | 0 | 0 | 0 | 0.691 |
| 0.002 | clamp: fast B_t | 7,384,500 | 7,592 | 329,777 | 286 | 0 | 22 | 1.000 |
| 0.002 | clamp: enforced min(B_t, U_t+m) | 7,384,500 | 0 | 3,620 | 0 | 0 | 0 | 0.600 |
| 0.05 | online (unclamped) | 7,384,500 | 3 | 7,751 | 0 | 0 | 3 | 0.943 |
| 0.05 | clamp: fast B_t | 7,384,500 | 629,318 | 1,019,626 | 322,961 | 0 | 547 | 1.000 |
| 0.05 | clamp: enforced min(B_t, U_t+m) | 7,384,500 | 0 | 442 | 0 | 0 | 0 | 0.628 |
| 0.2 | online (unclamped) | 7,384,500 | 3,401 | 142,902 | 385 | 34 | 388 | 1.000 |
| 0.2 | clamp: fast B_t | 7,384,500 | 617,604 | 889,186 | 465,107 | 111 | 547 | 1.000 |
| 0.2 | clamp: enforced min(B_t, U_t+m) | 7,384,500 | 0 | 1,510 | 0 | 111 | 0 | 0.631 |
