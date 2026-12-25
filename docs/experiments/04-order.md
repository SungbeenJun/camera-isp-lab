# 04 · Stage order and sharpening

## Question

What changes when the frozen bilateral filter moves across demosaicing and color correction, or is followed by sharpening?

![Denoising placement and sharpening](../../reports/04-order.png)

| Variant | sRGB PSNR dB | sRGB SSIM |
|---|---|---|
| identity | 25.194 | 0.417 |
| RAW bilateral | 30.816 | 0.728 |
| RGB bilateral | 28.526 | 0.621 |
| RAW + sharpen 0.75 | 28.871 | 0.652 |
| RAW + sharpen 1.5 | 26.997 | 0.581 |

## Per-instance results

| Instance | Variant | sRGB PSNR dB | sRGB SSIM |
|---|---|---|---|
| siddcc-0055 | identity | 27.457 | 0.579 |
| siddcc-0055 | RAW bilateral | 31.340 | 0.815 |
| siddcc-0055 | RGB bilateral | 30.207 | 0.744 |
| siddcc-0055 | RAW + sharpen 0.75 | 27.788 | 0.680 |
| siddcc-0055 | RAW + sharpen 1.5 | 24.826 | 0.549 |
| siddcc-0064 | identity | 25.814 | 0.419 |
| siddcc-0064 | RAW bilateral | 32.936 | 0.797 |
| siddcc-0064 | RGB bilateral | 30.007 | 0.655 |
| siddcc-0064 | RAW + sharpen 0.75 | 30.327 | 0.676 |
| siddcc-0064 | RAW + sharpen 1.5 | 27.921 | 0.562 |
| siddcc-0070 | identity | 28.101 | 0.495 |
| siddcc-0070 | RAW bilateral | 36.378 | 0.919 |
| siddcc-0070 | RGB bilateral | 32.883 | 0.791 |
| siddcc-0070 | RAW + sharpen 0.75 | 35.555 | 0.888 |
| siddcc-0070 | RAW + sharpen 1.5 | 34.599 | 0.849 |
| siddcc-0076 | identity | 16.869 | 0.123 |
| siddcc-0076 | RAW bilateral | 19.917 | 0.228 |
| siddcc-0076 | RGB bilateral | 18.274 | 0.178 |
| siddcc-0076 | RAW + sharpen 0.75 | 18.130 | 0.147 |
| siddcc-0076 | RAW + sharpen 1.5 | 16.736 | 0.107 |
| siddcc-0087 | identity | 25.618 | 0.382 |
| siddcc-0087 | RAW bilateral | 30.313 | 0.730 |
| siddcc-0087 | RGB bilateral | 28.424 | 0.603 |
| siddcc-0087 | RAW + sharpen 0.75 | 29.233 | 0.682 |
| siddcc-0087 | RAW + sharpen 1.5 | 27.941 | 0.627 |
| siddcc-0090 | identity | 27.305 | 0.507 |
| siddcc-0090 | RAW bilateral | 34.015 | 0.879 |
| siddcc-0090 | RGB bilateral | 31.360 | 0.757 |
| siddcc-0090 | RAW + sharpen 0.75 | 32.192 | 0.841 |
| siddcc-0090 | RAW + sharpen 1.5 | 29.960 | 0.791 |

![Linear signal profile](../../reports/04-profile.png)

## Interpretation and limits

Sharpening at 1.5 changes mean sRGB PSNR by -3.819 dB relative to the same RAW denoiser without sharpening. Inspect the profile for larger residual excursions. The plotted signal is a five-row mean of linear RGB, not a calibrated MTF measurement.

Moving the filter changes both the noise correlation and its units. RAW sigma is in same-color samples (twice sensor pitch); RGB sigma is in sensor pixels. The bilateral RGB distance is the mean squared three-channel difference after color correction. Holding numeric settings fixed demonstrates this interaction; it does not isolate order at equal physical support or optimize RGB filtering separately. The clean reference always has denoising and sharpening disabled.

## Your reflection

Repeat with matched physical support and separately tuned range sigma. State which comparison isolates ordering and which compares complete practical configurations.


## Reproduce

```powershell
python scripts/run_studies.py
```

Full per-instance records, timings, and environment are in [results.json](../../reports/results.json). These are builder-generated measurements; the owner should add their own interpretation after reproducing them.
