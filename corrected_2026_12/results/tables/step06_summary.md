# Weight sum 0.94 and the clip to [0, 1]

Sum of frozen weights: 0.94. Observed risk score range per corpus: highd [0.030, 0.583]; ngsim [0.000, 0.900]; waymo [0.007, 0.683]

Steps after warm-up (all segments) at which the boundary is at or above 0.94, at or above the segment's maximum score, exactly 1 (upper clip binding) or exactly 0 (lower clip binding):

| gamma | boundary | steps | >= 0.94 | >= segment max score | = 1 | = 0 | segments reaching 0.94 | largest value |
|---|---|---|---|---|---|---|---|---|
| 0.002 | online (unclamped) | 5,346,000 | 0 | 52 | 0 | 0 | 0 | 0.712 |
| 0.002 | clamp: fast B_t | 5,346,000 | 1,125 | 234,192 | 53 | 0 | 4 | 1.000 |
| 0.002 | clamp: enforced min(B_t, U_t+m) | 5,346,000 | 0 | 1,437 | 0 | 0 | 0 | 0.616 |
| 0.05 | online (unclamped) | 5,346,000 | 0 | 3,735 | 0 | 34 | 0 | 0.917 |
| 0.05 | clamp: fast B_t | 5,346,000 | 422,376 | 998,815 | 219,937 | 54 | 396 | 1.000 |
| 0.05 | clamp: enforced min(B_t, U_t+m) | 5,346,000 | 0 | 128 | 0 | 54 | 0 | 0.616 |
| 0.2 | online (unclamped) | 5,346,000 | 70 | 64,113 | 6 | 541 | 24 | 1.000 |
| 0.2 | clamp: fast B_t | 5,346,000 | 425,281 | 746,410 | 319,498 | 1,189 | 396 | 1.000 |
| 0.2 | clamp: enforced min(B_t, U_t+m) | 5,346,000 | 0 | 364 | 0 | 1,189 | 0 | 0.616 |
