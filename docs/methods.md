# Pipeline and evaluation methods

## What is implemented

This is a spatial, single-frame, floating-point Bayer reference ISP. The **same NumPy core** runs in native Python and in a pinned Pyodide module worker. The browser consumes small real RAW crops; the CLI can decode supported local camera files and process full frames in tiles with real neighboring context.

The implementation intentionally exposes simple algorithms whose assumptions and failure modes are easy to inspect. It does not model a complete commercial camera or an embedded ISP's fixed-point arithmetic.

## Signal path

1. **Normalize sensor DN.** For CFA site `i`, `x = (DN - black[i]) / (white[i] - black[i])`. Both green positions retain their site-specific levels. Already normalized research arrays bypass this operation.
2. **Manual black residual.** Subtract the control value in normalized white-range units. The optional early floor clips negative values at this point; it is an experiment, disabled by default.
3. **RAW denoise.** Separate the four CFA parity planes. Each filter sees only samples at the same CFA site. Gaussian and bilateral filters use reflected boundaries; a radius of at most four plane pixels corresponds to eight sensor pixels. Neither is a calibrated shot/read-noise model.
4. **White balance.** Multiply each channel by its explicit as-shot gain, then by the user's relative gain. Missing gains are rejected, not assumed neutral. The optional gray-world estimate uses the full source camera mosaic; a colored scene can bias it. It is not a measured illuminant.
5. **Demosaic.** Bilinear interpolation or the published 5×5 Malvar–He–Cutler kernels, with measured samples preserved. Reflect padding never wraps the opposite image edge. Negative coefficients can create overshoot.
6. **Color correction.** Let `C` map XYZ to camera space and `S` map linear sRGB to D65 XYZ. Normalize rows of `C @ S` to sum to one, then invert. Apply this fixed camera-to-sRGB matrix to white-balanced RGB. This is a practical fixed-illuminant approximation, not a complete dual-illuminant DNG profile with chromatic adaptation and hue tables.
7. **RGB denoise, if selected.** Apply the filter after the color transform. The bilateral range distance is the mean squared RGB difference. Its units and support differ from RAW-plane filtering; the same numeric sigma does not imply an equivalent filter.
8. **Exposure.** Multiply linear RGB by `2 ** EV`. Values above 1 and below 0 remain signed until the display stage.
9. **Tone curve.** `x / (1 + strength * max(x, 0))`. Zero strength is identity. It is a per-channel compression and can change hue; it is not an HDR reconstruction.
10. **Unsharp mask.** Add `amount * (image - Gaussian(image))`, with spatial sigma 1. This can sharpen edges, amplify noise, and create halos.
11. **Display.** Clip to `[0,1]` and apply piecewise sRGB: `12.92*x` below 0.0031308, otherwise `1.055*x**(1/2.4)-0.055`. Quantize only the exported/displayed image to uint8. Metrics use floating output before this quantization.

## Crops, orientation and context

All public crops contain 544×544 original sensor samples. The displayed and evaluated interior is the central 512×512; the 16-pixel halo covers the composite maximum filter radius. Whole-frame CLI tiles use the same halo, and a test compares tiled and whole-image outputs. True image boundaries reflect; internal tile boundaries use real adjacent pixels.

Crops preserve and, for odd origins, update CFA phase and per-site black/white levels. Arrays and displays retain **native sensor orientation**; camera rotation metadata is recorded but no automatic display rotation is applied. Current curated camera samples have zero rotation. Only standard four-pattern Bayer layouts are accepted. X-Trans, Foveon, quad Bayer, sRAW/mRAW, lens shading, defect-pixel correction, geometric distortion, dual-gain HDR, and temporal algorithms are outside this release.

## Stage views and readouts

The sensor and other mosaic views are false-color displays, not RGB photographs. The raw view uses normalized values for visibility, while the pixel inspector reports the actual original DN or signed research-array value. Linear RGB stages are encoded for display, but their pixel readout remains linear. Final-output pixel values are encoded sRGB in `[0,1]`.

The live clipping percentages count individual channels in the displayed 512×512 region before the final display clip. The output histogram has 64 bins per channel, with square-root count scaling to reveal smaller peaks. The timing sums numerical stages on the full 544×544 crop; first-time runtime loading, downloads, serialization and canvas painting are excluded. Worker wall time is retained during QA. These are CPU browser measurements, not sensor throughput or an embedded latency guarantee.

## Paired measurements

SIDD-CC noisy/reference arrays are registered pairs from the same upstream instance and capture identity. A manifest freezes the physical-scene split before tuning. All camera, ISO and crop variants from one physical scene remain in the same split. Two scenes tune the eight-entry grid; two other scenes evaluate the frozen settings.

- **RAW PSNR:** compare filtered same-site mosaic values to the signed reference mosaic. Nominal data range is exactly 1; no premetric clipping. RGB-placement candidates do not receive a RAW denoising score.
- **Rendered PSNR:** render the reference with default MHC, metadata gains/matrix, zero exposure compensation, no tone compression, no denoising and no sharpening. Hold this reference constant across candidates. Compare encoded floating sRGB over the identical valid region and range 1.
- **SSIM:** 11×11 Gaussian window, sigma 1.5, constants K1=0.01 and K2=0.03, population covariance; average valid-window positions and channels. Exclude five additional border pixels for window centers.
- **Aggregation:** average instances within each physical scene, then average scene means. There are only two held-out scenes, so no broad generalization or significance claim is justified.
- **Perfect agreement:** PSNR is represented as JSON `null`, meaning positive infinity, rather than emitting invalid JSON `Infinity`. It is not a missing measurement. RAW scores for RGB placement are also null but explicitly not applicable by variant.

Unpaired camera captures have no calibrated ground truth. Inter-method RMS differences are disagreement, not reconstruction accuracy. The printed target has no supplied measured patch reference; the project makes no Delta E claim.

## Reproducibility and limitations

Each bundle includes source revision or checksum, crop origin, input domain, CFA, color metadata and exact payload checksum. The full originals are ignored. Run directories include settings and provenance. Published studies include every held-out instance and the chosen settings, not only a favorable crop.

Results are an initial reproducible analysis written with coding assistance. Personal conclusions and interview claims should follow your own runs and reflection. Future engineering steps include signal-dependent noise estimation, color calibration, edge-aware demosaicing, matched-support ordering experiments, fixed-point/SIMD implementations, and hardware profiling.

Primary sources: [MHC paper](https://www.microsoft.com/en-us/research/publication/high-quality-linear-interpolation-for-demosaicing-of-bayer-patterned-color-images/), [SSIM authors](https://ece.uwaterloo.ca/~z70wang/research/ssim/), [SIDD camera pipeline](https://github.com/AbdoKamel/simple-camera-pipeline), [SIDD-CC](https://mhdmohammadi.github.io/SIDD-CC/), [Pyodide worker documentation](https://pyodide.org/en/stable/usage/webworker.html).
