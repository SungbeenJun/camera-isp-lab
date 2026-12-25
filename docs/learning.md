# Learn to diagnose an ISP problem

The useful outcome of this project is being able to say **what went wrong, why it produces the observed artifact, what measurement would distinguish it from another fault, and how you would verify a correction**.

Want to practice the whole decision process? Take the [guided ISP tuning assignment](tuning-walkthrough.md): accept a simulated brief, decide what can be calibrated, compare real RAW candidates, freeze a configuration, then reveal validation results and make a release recommendation.

Start with the worked case below. It uses the same real RAW files and Python pipeline as the workbench. You will learn three distinctions: offset versus gain, brighter versus better signal, and a higher score versus a better choice for your objective.

## A RAW number is a measurement, not a display brightness {#sensor}

A simple working model for a linear RAW sample is:

```text
recorded value D = black pedestal B + light-derived signal S + noise N
```

`D` and `B` are measured in digital numbers (DN). The expected noise contribution is zero in this simplified model; individual samples fluctuate above and below it. A nonzero black pedestal means that zero light need not be encoded as zero DN. Actual camera files can also contain camera-side processing, so this is a model to check, not a promise about every RAW format.

The pipeline uses the file metadata to form a normalized estimate:

```text
X = (D - B) / (W - B)
```

Here `W` is the metadata white level. Subtraction establishes the origin; division establishes the scale. A white level describes the usable signal range, not the color of a white object. The camera's color filters also mean a red-site measurement and a green-site measurement are not interchangeable measurements of brightness.

Two important consequences follow immediately:

- A fixed subtraction changes the **origin**. The same numerical error is a much larger fraction of a weak signal than of a strong signal.
- Multiplication changes the **scale**. Before clipping and nonlinear processing, every nonzero value changes by the same percentage.

That distinction gives you a diagnostic test. It is more useful than memorizing which direction a slider brightens the picture.

## Worked case: why a tiny black error damages shadows {#black-level}

### 1. Understand what this control actually does

The workbench first applies the metadata black and white levels. Its **Extra black subtraction** control then deliberately perturbs the normalized result:

```text
Q = X - delta
```

The saved configuration calls this control `black_offset`. Positive values subtract more; negative values add a pedestal. The default is zero. This is a controlled processing error relative to the metadata baseline. It does not estimate the camera's true black level or change its sensor electronics.

The normalization scale stays fixed here to isolate an additive error. Changing metadata `B` in the full formula would also change the denominator `W - B`, introducing a scale change as well.

In the Panasonic capture, the metadata range `W - B` is 16,304 DN. An extra subtraction of `0.002` is therefore equivalent to about **32.6 DN** for this file. The same normalized setting can correspond to a different DN error on another camera.

### 2. Predict before looking

Select **Printed color target**, reset the controls, set Exposure to **+2 EV**, and hold A. Then set Extra black subtraction to **0.002**. Keep filtering, tone compression and sharpening off; leave early clipping unchecked.

Before moving the control, predict:

1. Will weak and strong signals change by the same amount or the same percentage?
2. Could an exposure adjustment undo this change at every intensity?
3. Will the eventual error necessarily be equal in red, green and blue?

<details>
<summary>Reveal the model's predictions</summary>
<p>Each normalized RAW sample decreases by 0.002. Its percentage change is therefore larger when its original value is small. A single exposure multiplier cannot restore all intensities after that subtraction. White-balance gains and the color matrix can turn a common RAW offset into unequal RGB errors.</p>
</details>

### 3. Measure a quantity that answers the question

We measured the actual green CFA sites before white balance and interpolation. Their baseline normalized values were sorted into fixed groups: the lowest fifth, middle fifth, and highest fifth. The same samples were used after the perturbation. These are signal groups across the scene, not spatial noise-estimation patches.

For the Panasonic DMC-GF1 crop:

| Fixed signal group | Effect of extra subtraction 0.002 |
|---|---:|
| Lowest fifth | Mean signal decreases **50.6%** |
| Middle fifth | Mean signal decreases **10.1%** |
| Highest fifth | Mean signal decreases **3.0%** |

The absolute normalized change is `-0.002` in every group. These percentages describe linear RAW signal, not perceived brightness or encoded JPEG values. The +2 EV display setting does not affect these pre-gain RAW measurements.

![Measured relative RAW signal loss on three real cameras and the unequal downstream RGB offset](../reports/black-level-case.png)

[Open the figure at full size](../reports/black-level-case.png).

For intuition, a signal near `0.004` becomes `0.002`, losing half its value. A signal near `0.067` becomes `0.065`, losing about three percent. Those rounded numbers are arithmetic explanations of the measured groups, not additional image data.

**Takeaway:** a correction that seems tiny relative to full scale can be huge relative to shadow signal. Acceptable-looking highlights do not establish that black correction is correct.

### 4. Separate an offset fault from a gain fault {#linear}

For an unclipped linear signal, compare a changed image with a known baseline:

| Change | Relationship | Signature to measure |
|---|---|---|
| Extra black subtraction | `Q = X - delta` | Constant difference; percentage error grows as signal decreases |
| Digital exposure gain | `Q = k * X` | Constant ratio away from zero; difference grows with signal |
| Channel gain / white balance | `Q_c = k_c * X_c` | Different slopes by camera channel |

Think of a plot with baseline signal on the horizontal axis and changed signal on the vertical axis. An offset changes the intercept. Gain changes the slope. Perform this comparison in the stated linear domain; clipping, the display transfer curve and tone processing distort those signatures.

Suppose you try to repair the example's weak signal with a gain of two: `0.002` returns to `0.004`, but the stronger `0.065` becomes `0.130`, far above its original `0.067`. This is why tuning exposure to compensate for a black error cannot be a general correction.

**Engineering action:** when a fault is concentrated in shadows, investigate additive errors before compensating with global gain. Use controlled comparisons; scene content, flare and other processing can also affect shadows.

### 5. Understand why black correction can look like a color problem

The extra subtraction is common to all RAW sites, but the next stages apply unequal as-shot white-balance gains and a camera-to-sRGB matrix. For this unfiltered linear configuration:

```text
RGB error = -delta * 2^EV * C * g
```

`g` is the three-component as-shot gain vector and `C` is the color matrix. Bilinear and MHC reconstruction preserve the constant per-color change in the interior used here. Clipping and nonlinear tone curves generally break this relationship. Additional processing must be checked: for example, this implementation's bilateral filter preserves constant shifts because its weights depend on differences between samples.

For this Panasonic crop at +2 EV, the measured linear sRGB shift is approximately:

| Channel | Measured change |
|---|---:|
| Red | -0.021840 |
| Green | -0.006916 |
| Blue | -0.012704 |

The script compares the model with **every interior RGB value**, not just these means. The maximum difference across the three tested cameras is below `4e-15`, consistent with floating-point rounding in this implementation.

**Takeaway:** a shadow color problem can originate before the white-balance stage. Changing white balance may conceal it in one region and damage another. The symptom is a clue about where to measure, not proof of a unique cause.

### 6. Know what this experiment cannot tell you

The metadata baseline is a reference for this perturbation experiment, not independently calibrated truth. An ordinary dark object is not necessarily a zero-light measurement. Choosing the darkest pixel or the most attractive rendering cannot establish the correct sensor black level.

Actual calibration needs suitable evidence, such as dark captures or sensor-provided masked pixels, with the relevant gain, exposure and temperature conditions accounted for. The Raspberry Pi tuning guide treats black level as a sensor-related calibration value. The [EMVA 1288 linear standard](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf) describes controlled measurements of dark signal, sensitivity and noise. This project has not performed that characterization.

### 7. Try a diagnosis

You are given two changed versions of a known baseline. In the linear domain, version A differs by nearly the same amount across intensities. Version B differs by nearly the same percentage. Which should you investigate as an offset problem? What would you inspect next if its shadow colors also changed?

<details>
<summary>Reveal a defensible answer</summary>
<p>Version A has the offset signature; version B has the gain signature. For A, compare signed normalized CFA values first, then the white-balanced and color-corrected values. Test whether one additive model explains the differences before altering white balance. To determine an absolute calibration value, obtain appropriate dark or masked-pixel evidence; this baseline comparison alone cannot provide it.</p>
</details>

## Brighter does not mean a better captured signal {#noise}

The workbench's Exposure control is **digital gain after capture**. If useful signal is `S` and noise standard deviation is `sigma`, multiplication by `k` gives:

```text
SNR before = S / sigma
SNR after  = (k * S) / (k * sigma) = S / sigma
```

It can make existing information visible, but it scales noise with the signal. It cannot recover values already lost to sensor saturation. Do not measure noise as the standard deviation of an arbitrary textured patch: that also counts real scene variation.

Collecting more photons during a real exposure is a different operation. In the shot-noise-dominated, unsaturated case, doubling collected photons doubles the mean signal while noise standard deviation grows by roughly the square root of two, improving SNR by roughly the square root of two. Motion, saturation and other noise sources limit that comparison. Analogue gain in the camera is another distinct operation; changing this web slider does not reproduce it. See the signal/noise model in [EMVA 1288](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf).

**Engineering action:** if increasing digital exposure makes noise conspicuous, decide whether the problem is insufficient captured signal or the rendering of the signal already available. The same brightness adjustment does not solve both.

## Hiding negative values can change the answer {#clipping}

After subtracting black, a noisy estimate can be negative even though photons are never negative. A signed estimate and the physical quantity it estimates are different things.

A tiny arithmetic example: estimates `-1` and `+1` average to zero. Clipping each to zero first produces `0` and `1`, whose average is `0.5`. The clipping has introduced a positive bias. Subtracting a constant alone also does not reduce noise variance; it moves the mean.

**Engineering action:** preserve signed values while performing measurements or operations that need an unbiased estimate. Choose clipping boundaries deliberately, and distinguish a cleaner-looking black floor from improved sensor noise. In the workbench, compare the Black correction and Final sRGB views with early clipping on and off. The display must eventually map to a valid range; that does not mean every intermediate stage should be clipped.

## Your objective determines which result is better {#evaluation}

The existing paired study provides a useful counterexample to “the highest RAW PSNR is always best.” These are averages of two held-out physical-scene means, with three instances per scene:

| Frozen method | RAW PSNR | Rendered sRGB PSNR | Rendered SSIM |
|---|---:|---:|---:|
| Gaussian | 39.214 dB | **31.418 dB** | **0.798** |
| Bilateral | **39.362 dB** | 30.816 dB | 0.728 |

The ranking reverses. Later color and display transformations change how errors contribute to the rendered metric. This table establishes the reversal; it does not isolate which stage causes it or establish which image a viewer prefers. Both methods were tuned using RAW PSNR; RGB-domain optimization is a separate experiment.

**Engineering action:** state the intended output and measurement domain before selecting a method. If your target is the final rendered image, evaluate that output with a fixed reference renderer and inspect relevant artifacts. Keep the scene split fixed while testing your hypothesis. Full settings and per-instance results are in the [denoising study](experiments/03-denoise.md).

For demosaicing, the same principle matters: disagreement between bilinear and MHC on an unpaired real photograph does not say which is more accurate. Each Bayer site measured one color; the missing components are inferred under assumptions about local structure. Sharper edges can coexist with false color. The [reconstruction study](experiments/02-demosaic.md) makes a qualitative comparison, not a ground-truth accuracy claim.

## Reproduce, then make a claim you own

From the project checkout, run:

```powershell
python scripts/black_level_case.py
```

The script loads three unchanged real Bayer crops, verifies the predicted offset and gain relationships against actual pipeline arrays, and writes [the measurements and provenance](../reports/black-level-case.json) plus the figure above. It records payload and implementation hashes, exact settings, group sizes and maximum model errors.

For your own experiment, choose another capture and predict the relative shadow error before running it. Explain any discrepancy using the measured baseline signal and the active stages. Then write a short note with your prediction, fixed comparison, result, alternative explanation and next measurement.

A defensible takeaway after doing that work is: “I distinguished an additive calibration error from a gain error using their different intensity dependence, verified its propagation through white balance and color correction, and identified the additional data needed for absolute calibration.” That is a stronger interview discussion than a list of implemented sliders. Use it only once you can reproduce and explain the result yourself.

Further primary reading: [Raspberry Pi camera algorithm and tuning guide](https://datasheets.raspberrypi.com/camera/raspberry-pi-camera-guide.pdf), [EMVA 1288 measurement standard](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf). Neither source makes these ordinary-scene experiments a calibrated sensor test.
