# 02 · Demosaicing trade-offs

## Question

How do bilinear and Malvar–He–Cutler reconstruction differ with every later stage fixed?

![Matched demosaicing views and difference](../../reports/02-demosaic.png)

| Capture | sRGB RMS difference | Maximum difference | Bilinear ms | MHC ms |
|---|---|---|---|---|
| pixls-131 | 0.025 | 0.294 | 62.116 | 54.898 |
| pixls-830 | 0.011 | 0.123 | 73.152 | 101.283 |
| pixls-880 | 0.007 | 0.165 | 76.539 | 61.153 |
| pixls-1035 | 0.010 | 0.238 | 284.480 | 91.888 |
| pixls-1325 | 0.023 | 0.279 | 59.371 | 52.100 |
| pixls-2249 | 0.036 | 0.485 | 60.230 | 48.786 |

## Interpretation and limits

The RMS difference quantifies disagreement, not error against ground truth. Inspect fine edges at native scale for zippering, false color, and blur. MHC uses cross-channel gradients and negative filter coefficients; it can reconstruct sharper transitions while introducing overshoot. Both preserve the measured CFA samples before the color matrix. Timings are the median of three warm native runs on 544×544 pixels; they do not predict hardware ISP throughput.

## Your reflection

Choose a difficult edge and explain the actual interpolation stencil. Which artifact is visible, and what alternative reference would be needed to claim accuracy?


## Reproduce

```powershell
python scripts/run_studies.py
```

Full per-instance records, timings, and environment are in [results.json](../../reports/results.json). These are builder-generated measurements; the owner should add their own interpretation after reproducing them.
