# 03 · Real noise versus detail

## Question

Can simple same-color RAW filters improve agreement with a paired estimated reference without erasing structure?

Dataset: SIDD-CC, revision `5eb2ab6375d7f99f36b59bb5aacb46af18409412`. Twelve instances from four physical scenes and three phone models. Scenes 001/002 tune eight configurations. Scenes 003/004 are held out, three instances per scene. We selected one configuration per method by scene-averaged RAW PSNR and froze it before evaluation. This is a custom split of the upstream train pool.

```json
{
  "gaussian": {
    "denoise": "gaussian",
    "noise_spatial": 1.0
  },
  "bilateral": {
    "denoise": "bilateral",
    "noise_spatial": 1.0,
    "noise_sigma": 0.05
  }
}
```

![Noisy, filtered and reference crop](../../reports/03-denoise.png)

## Held-out scene-weighted results

| Method | RAW PSNR dB | sRGB PSNR dB | sRGB SSIM |
|---|---|---|---|
| identity | 35.524 | 25.194 | 0.417 |
| gaussian | 39.214 | 31.418 | 0.798 |
| bilateral | 39.362 | 30.816 | 0.728 |

## Per-instance evidence

| Instance | Physical scene | Method | RAW PSNR dB | sRGB PSNR dB | sRGB SSIM |
|---|---|---|---|---|---|
| siddcc-0055 | 003 | identity | 29.543 | 27.457 | 0.579 |
| siddcc-0055 | 003 | gaussian | 35.312 | 32.425 | 0.913 |
| siddcc-0055 | 003 | bilateral | 33.153 | 31.340 | 0.815 |
| siddcc-0064 | 003 | identity | 30.026 | 25.814 | 0.419 |
| siddcc-0064 | 003 | gaussian | 37.686 | 34.262 | 0.898 |
| siddcc-0064 | 003 | bilateral | 33.676 | 32.936 | 0.797 |
| siddcc-0070 | 003 | identity | 44.535 | 28.101 | 0.495 |
| siddcc-0070 | 003 | gaussian | 54.263 | 36.417 | 0.921 |
| siddcc-0070 | 003 | bilateral | 54.180 | 36.378 | 0.919 |
| siddcc-0076 | 004 | identity | 27.508 | 16.869 | 0.123 |
| siddcc-0076 | 004 | gaussian | 34.446 | 22.901 | 0.462 |
| siddcc-0076 | 004 | bilateral | 30.367 | 19.917 | 0.228 |
| siddcc-0087 | 004 | identity | 40.717 | 25.618 | 0.382 |
| siddcc-0087 | 004 | gaussian | 37.220 | 29.766 | 0.727 |
| siddcc-0087 | 004 | bilateral | 42.642 | 30.313 | 0.730 |
| siddcc-0090 | 004 | identity | 40.813 | 27.305 | 0.507 |
| siddcc-0090 | 004 | gaussian | 36.357 | 32.736 | 0.865 |
| siddcc-0090 | 004 | bilateral | 42.151 | 34.015 | 0.879 |

![Absolute rendered error multiplied by four](../../reports/03-error-x4.png)

## Interpretation and limits

Bilateral minus identity RAW PSNR is +3.838 dB on the mean of two held-out scene means. Read individual rows for regressions. Gaussian filtering can reduce variance while losing texture; bilateral filtering conditions averaging on signal distance. A single range sigma does not model signal-dependent shot noise across cameras or ISO levels. The burst estimate is not perfect truth.

RAW metrics retain signed values and use nominal data range 1. Rendered metrics use floating encoded sRGB, with the same unfiltered and unsharpened reference renderer for every candidate. SSIM averages valid 11×11 Gaussian windows (sigma 1.5) over channels. The 16-pixel halo is excluded. No full-dataset or leaderboard claim is made.

## Your reflection

Find the worst regression. Explain why a higher score can coexist with missing texture. Add a residual histogram and test a signal-dependent denoiser.


## Reproduce

```powershell
python scripts/run_studies.py
```

Full per-instance records, timings, and environment are in [results.json](../../reports/results.json). These are builder-generated measurements; the owner should add their own interpretation after reproducing them.
