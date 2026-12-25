# 02 · Demosaicing trade-offs

## Question

How do bilinear and Malvar–He–Cutler reconstruction differ with every later stage fixed?

![Matched demosaicing views and difference](../../reports/02-demosaic.png)

| Capture | sRGB RMS difference | Maximum difference | Bilinear ms | MHC ms |
|---|---|---|---|---|
| pixls-131 | 0.025 | 0.294 | 67.046 | 55.287 |
| pixls-830 | 0.011 | 0.123 | 66.778 | 56.262 |
| pixls-880 | 0.007 | 0.165 | 67.155 | 52.546 |
| pixls-1035 | 0.010 | 0.238 | 73.024 | 57.836 |
| pixls-1325 | 0.023 | 0.279 | 57.204 | 51.353 |
| pixls-2249 | 0.036 | 0.485 | 56.555 | 48.127 |

## Interpretation and limits

The RMS difference quantifies disagreement, not error against ground truth. Inspect fine edges at native scale for zippering, false color, and blur. MHC uses cross-channel gradients and negative filter coefficients; it can reconstruct sharper transitions while introducing overshoot. Both preserve the measured CFA samples before the color matrix. Timings are the median of three warm native runs on 544×544 pixels; they do not predict hardware ISP throughput.

## Your reflection

Choose a difficult edge and explain the actual interpolation stencil. Which artifact is visible, and what alternative reference would be needed to claim accuracy?


## Reproduce

```powershell
python scripts/run_studies.py
```

Full per-instance records, timings, and environment are in [results.json](../../reports/results.json). These are builder-generated measurements; the owner should add their own interpretation after reproducing them.
