# 01 · Shadow and color sensitivity

## Question

How sensitive are dark regions to an additive black offset and multiplicative white-balance error?

All six CC0 captures use +2 EV. The shadow mask is frozen from the lowest 20% of baseline mean linear RGB. Each variant changes one factor. Black offset is a fraction of the normalized white range, not DN.

![Matched shadow and color variants](../../reports/01-shadow.png)

| Capture | Change | Mean linear RGB in fixed shadows | Below zero % |
|---|---|---|---|
| pixls-131 | baseline | 0.535 | 1.980 |
| pixls-131 | black +0.002 | 0.521 | 3.062 |
| pixls-131 | black -0.002 | 0.550 | 1.264 |
| pixls-131 | red gain 1.2 | 0.621 | 2.474 |
| pixls-131 | early floor | 0.535 | 1.979 |
| pixls-830 | baseline | 0.504 | 0.011 |
| pixls-830 | black +0.002 | 0.491 | 0.022 |
| pixls-830 | black -0.002 | 0.516 | 0.003 |
| pixls-830 | red gain 1.2 | 0.566 | 0.011 |
| pixls-830 | early floor | 0.504 | 0.011 |
| pixls-880 | baseline | 0.016 | 0.154 |
| pixls-880 | black +0.002 | 0.002 | 34.315 |
| pixls-880 | black -0.002 | 0.030 | 0.040 |
| pixls-880 | red gain 1.2 | 0.018 | 0.126 |
| pixls-880 | early floor | 0.016 | 0.154 |
| pixls-1035 | baseline | 0.025 | 0.117 |
| pixls-1035 | black +0.002 | 0.011 | 16.137 |
| pixls-1035 | black -0.002 | 0.039 | 0.006 |
| pixls-1035 | red gain 1.2 | 0.028 | 0.179 |
| pixls-1035 | early floor | 0.025 | 0.117 |
| pixls-1325 | baseline | 0.194 | 0.011 |
| pixls-1325 | black +0.002 | 0.181 | 0.032 |
| pixls-1325 | black -0.002 | 0.207 | 0.005 |
| pixls-1325 | red gain 1.2 | 0.222 | 0.029 |
| pixls-1325 | early floor | 0.194 | 0.011 |
| pixls-2249 | baseline | 0.186 | 2.062 |
| pixls-2249 | black +0.002 | 0.174 | 2.611 |
| pixls-2249 | black -0.002 | 0.198 | 1.647 |
| pixls-2249 | red gain 1.2 | 0.208 | 1.462 |
| pixls-2249 | early floor | 0.186 | 2.062 |

## Interpretation and limits

The table measures sensitivity, not color accuracy. A common black offset propagates through unequal white-balance gains and the color matrix. Clipping negative noise changes its mean; the effect depends on how many source samples fall below black. The as-shot white balance and fixed matrix are an approximate baseline. These scenes have no calibrated reflectance reference.

## Your reflection

Which crop changes most? Predict what a channel-specific black error would do, then implement and test it.


## Reproduce

```powershell
python scripts/run_studies.py
```

Full per-instance records, timings, and environment are in [results.json](../../reports/results.json). These are builder-generated measurements; the owner should add their own interpretation after reproducing them.
