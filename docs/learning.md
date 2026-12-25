# Learning camera ISP through experiments

Use the live workbench and native CLI together. Keep predictions separate from observations. These exercises are for you to complete; the generated reports are a starting point, not evidence that you already understand the subject.

## Sensor {#sensor}

**Learn:** photon counts, quantum efficiency, shot noise versus read noise, ADC bit depth, black offset, saturation and the color filter array.

**Do:** select the board-game shelf, switch to Sensor mosaic and zoom to 400%. Trace a 2×2 CFA tile. Record the original pixel values from the inspector. Explain why a 12-bit file can have a white level below 4095 and why two green sites can have different black levels.

**Check yourself:** a pixel at DN 100 with black 64 and white 1088 normalizes to 0.03515625. A DN 32 sample becomes negative. Is it meaningful to discard that sample before averaging? Distinguish a negative noisy estimate from negative photons.

## Linear light and color {#linear}

**Learn:** additive calibration, multiplicative white balance, linear transformations, out-of-gamut values, display encoding.

**Do:** hold a baseline A, add +2 EV, then add black offset 0.002. Observe dark regions. Export the settings and reproduce locally. Reset and change red gain alone. Inspect White balance, Demosaic, Color correction and Final sRGB in sequence.

**Explain:** why do matrix coefficients include negative values? Why can white balance amplify noise? Why is exposure gain applied before the sRGB curve? Why does doubling a displayed 8-bit value not mean doubling light?

**Write:** one paragraph about the limitations of the fixed-illuminant matrix. Avoid claiming calibrated color accuracy from an attractive image.

## Reconstruction

Read the MHC kernels in the code beside the paper. Draw the neighborhood used to reconstruct green at a red location. Use the analytical impulse and constant-field tests to explain each coefficient.

Switch between bilinear and MHC on the printed target and branches. Save matched crops. Find a location where sharper structure comes with false color or overshoot. Explain why sample preservation is necessary but insufficient for accurate interpolation.

## Noise and detail

Use a paired SIDD-CC example, start with Filter off, hold A, then try Gaussian and bilateral. Increase spatial sigma and range sigma separately. Predict which parameter crosses edges and which grows neighborhood support.

Read the [denoising study](experiments/03-denoise.md). Reproduce it before changing the grid. Identify one per-instance result that differs from the average. Explain the scene split and why a different ISO of the same scene must not cross it.

## Stage order

Compare RAW-plane and linear RGB filtering. Explain how demosaicing correlates noise, white balance scales it by channel, and the color matrix mixes channels. Explain why equal numeric sigma is not equal physical support in the two domains.

Add sharpening after denoising. Find a halo or noise amplification example. Use the actual signal profile in [study 04](experiments/04-order.md), then choose your own row and justify it.

## Your experiment entry

Create a new Markdown entry from this structure:

```text
Question:
Prediction before running:
Scene and source ID:
Baseline settings:
One changed factor:
Reference and metric domain:
Measured result and run directory:
Matched screenshots:
What contradicted my prediction:
Limitations:
Next experiment:
```

## Extend toward an embedded-camera role

1. Add a Poisson-Gaussian noise model fitted from real paired residuals. Validate on held-out scenes.
2. Match the physical support of RAW and RGB denoising before comparing stage order.
3. Port one stage to C++ and check against the NumPy reference with the existing fixtures.
4. Define fixed-point scales, rounding and saturation; bound error and measure speed on your actual target hardware.
5. Profile memory bandwidth and tile halos. Explain frame-time and line-buffer constraints before claiming real-time support.

These are future milestones, not capabilities of the current release.
