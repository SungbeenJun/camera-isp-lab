# Walk through an ISP tuning review

You are the imaging engineer reviewing a proposed **single-frame RAW denoiser for indoor smartphone photographs**. Your job is to recommend a configuration, explain its trade-offs, and decide whether the available evidence supports release. Budget 45–60 minutes, with the workbench in a second tab.

This is a **simulated engineering assignment using real measurements**. The captures, pipeline, tuning sweep and evaluation scores already exist in this repository. The product brief and acceptance thresholds below were invented afterward for teaching. They are not industry standards, a pre-registered study, or evidence of work on a commercial camera. The checkpoints let you rehearse the decisions before revealing the recorded outcome.

<p class="walkthrough-actions"><a class="button primary" href="#brief">Start the assignment</a> <a class="button" href="../reports/tuning-record-template.txt" download>Download the tuning record</a></p>

Follow the sequence: [brief](#brief) → [evidence](#evidence) → [calibration](#calibration) → [controlled trial](#trial) → [selection](#selection) → [validation](#validation) → [release review](#review).

## What makes this an engineering process?

The endpoint is a defensible decision with known limits. Different parameters need different evidence. A sensor offset can be measured; a denoiser can be optimized against an imperfect reference; a preferred rendering needs an explicit viewing task and human judgment. There is no universal setting called “optimal.”

For public examples of the underlying practice, Raspberry Pi describes the noise/detail trade-off and subjective image tuning in its [camera engineering account](https://www.raspberrypi.com/news/creating-the-camera-board-part-two/). [EMVA 1288 Linear](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf) formalizes sensor measurements, including temporal noise and signal response. Our assignment borrows the distinction between measurement and preference; it does not reproduce a vendor's complete tuning process or claim EMVA compliance.

<a id="brief"></a>
## 1. Accept a brief before touching a slider

**Product request:** reduce noise in indoor photographs while preserving structure. For this component review, select by agreement with a paired RAW reference. Keep the rest of the renderer fixed so that changing the look cannot conceal a denoising regression.

Your simulated lead gives you three numerical gates:

| Gate | Illustrative requirement | Why it is in this brief |
|---|---|---|
| Average RAW improvement | Mean of scene-mean PSNR changes ≥ **+2 dB** versus filter off | The component must deliver a measurable improvement |
| Individual RAW regression | Every evaluation instance changes by at least **−1 dB** | A good average must not conceal a large regression |
| Rendered-image guardrail | Every evaluation instance reaches **25 dB sRGB PSNR** | Improving RAW does not guarantee an adequate final rendering |

These particular numbers are teaching choices, selected after the source study. In a new project, establish requirements before evaluation, relate them to product use and acceptable artifacts, and record their rationale. A PSNR threshold alone does not certify pleasing or usable photographs.

Three additional gates remain open: documented visual review, latency/memory/power on a target device, and camera-specific calibration. This browser prototype supplies none of those release sign-offs. Its displayed compute time is a crop computation on your computer, not a phone's full-frame latency.

**Write down:** what is being optimized, what must not regress, and what “release” would require beyond the three scores. Do this before opening the validation disclosure.

<a id="evidence"></a>
## 2. Audit the evidence you actually have

| Available evidence | What you may conclude | What it cannot establish |
|---|---|---|
| Twelve real SIDD-CC instances, four physical scenes, three phone models | Compare these filters on paired noisy/estimated-reference crops | General performance across phones, lighting, motion or skin tones |
| Scenes **001/002**: six tuning instances | Choose the tested parameters | An unbiased estimate of performance after that selection |
| Scenes **003/004**: six evaluation instances | Check the frozen choice on different physical scenes | Strong statistical generalization from only two independent scenes |
| Six additional camera RAW crops | Explore offset, reconstruction and rendering artifacts | Ground-truth color or denoising accuracy; these are unpaired |
| Metadata and fixed color transforms | Establish a reproducible baseline | Prove correct black level, neutral white balance or calibrated color |

A different ISO or phone view of the same scene stays in the same split. Otherwise almost identical scene structure could appear on both sides of the experiment. This is a custom subset of the upstream training pool, **not an official benchmark test**.

The paired target is an estimate from captures, not a noiseless oracle. The [SIDD-CC authors](https://mhdmohammadi.github.io/SIDD-CC/) show how clipping before averaging can bias an estimated reference and how inaccurate black metadata can produce color errors. Keep signed values through the linear pipeline; leave **Clip below black** unchecked for this assignment. See [data provenance](data.md) for the exact release and bundled files.

**Your checkpoint:** would a single attractive JPEG, or the spatial standard deviation of a textured patch, establish that noise was reduced without losing detail?

<details>
<summary>Reveal the evidence check</summary>
<p>No. A JPEG includes rendering decisions. Spatial variation in a textured patch mixes real structure with noise; smoothing both can lower its standard deviation. Here paired-reference error supports a limited reconstruction claim. Controlled repeated captures are needed to separate temporal noise from stable scene structure, and human inspection answers a different question about visible artifacts.</p>
</details>

<a id="calibration"></a>
## 3. Decide which parameters you can justify

Treat this as your first design review. Your lead asks, “Why not tune every slider until this crop looks best?” Answer with the missing measurements, not only your taste.

| Parameter | Measurement you would request | Decision for this assignment |
|---|---|---|
| Black level | Dark or optically masked samples at relevant gain, exposure and temperature; inspect channel and row/column offsets | Keep **Extra black subtraction = 0**, a metadata-relative baseline, not a claim of zero calibration error |
| White balance | Neutral target under known illumination, after offset and spatial shading checks; test other scenes and lights | Keep relative **R/G/B gains = 1**. These multiply existing as-shot gains; they do not mean the physical channel gains are equal |
| Color correction | Measured color patches, known reference values and illumination; validate on separate colors/lights | Retain the approximate existing transform. The printed target crop has no supplied reference values; do not report calibrated color error or ΔE |
| Noise model / denoising | Repeated dark and uniform-field captures across signal levels and gains; paired-reference performance | Compare the two available filters. A constant bilateral range sigma is a filter control, not a calibrated sensor noise estimate |
| Demosaicing | Fine edges, repeated patterns, false-color/zipper artifacts and suitable reconstruction references | Lock **MHC** for the denoiser trial. A visually sharper interpolation is not proof of more accurate reconstruction |
| Sharpening | Edge profiles, halos, residual noise and output-size inspection after denoising | Keep **0** until the later ablation |
| Exposure / tone | Output brightness and highlight/shadow goals under a specified viewing condition | Lock **0 EV / tone 0** for the numerical comparison; explore the look afterward |

For a linear sensor model, temporal noise variance versus mean light-derived signal can separate a signal-dependent contribution from an offset contribution. EMVA's measurement conditions and scope matter; fitting that model to one arbitrary scene's spatial variation is not equivalent. Our bundle has no complete dark/flat-field capture series, so this exercise cannot perform that calibration.

**Do a short fault diagnosis:** read the [worked black-offset case](learning.md#black-level). Predict what adding a fixed subtraction does to weak versus strong signals. An exposure multiplier can match one intensity, but cannot undo the same additive error everywhere. Do not compensate for a black-level fault by adjusting the tone curve.

This is an important deliverable: a list of settings you have evidence to estimate, settings you are holding fixed, and measurements needed to close the gap. Full sensor/lens bring-up would also include matters such as defect and shading correction that this reference ISP does not implement.

<a id="trial"></a>
## 4. Run a controlled tuning trial

Use **Scene 001 · GP · ISO 800**, a tuning instance (`siddcc-0019`). The button opens this sample with the entire baseline configuration. Every launch link resets the workbench; keep A/B comparisons within one workbench tab.

Use the sliders, or type an exact numeric value and press **Tab** to apply it. Wait for Ready after each change before recording an observation.

<p><a class="button primary" href="https://sungbeen-camera-isp-lab.junsb090.chatgpt.site/?sample=siddcc-0019&config=%7B%22exposure_ev%22%3A0.0%2C%22black_offset%22%3A0.0%2C%22wb_r%22%3A1.0%2C%22wb_g%22%3A1.0%2C%22wb_b%22%3A1.0%2C%22demosaic%22%3A%22mhc%22%2C%22denoise%22%3A%22none%22%2C%22denoise_position%22%3A%22raw%22%2C%22noise_spatial%22%3A1.0%2C%22noise_sigma%22%3A0.025%2C%22tone_strength%22%3A0.0%2C%22sharpen%22%3A0.0%2C%22clip_negative%22%3Afalse%7D" target="_blank" rel="noopener">Open the tuning baseline</a></p>

1. Wait for **Ready · computed from RAW**. Select **Final sRGB**, then **Zoom 100%**. Record the sample and baseline; click **Hold A / compare**.
2. Predict what a neighborhood average will do to a uniform region, a thin edge, and fine texture. Set **Filter = Gaussian**, **Placement = RAW planes**, **Spatial sigma = 1**. Keep everything else fixed. Wait for Ready and move the comparison divider.
3. Set **Filter = Bilateral**, **Range sigma = 0.01**, then **0.025**, then **0.05**. Spatial sigma stays **1**. Predict which neighbors receive more weight as the range sigma grows. Record one visible observation and one uncertainty for each setting.
4. Clear A/B to inspect **RAW denoise** in the View selector. Stage previews use display mappings; use signed pixel readouts to reason about values. Return to Final sRGB for output comparisons. The A/B wipe compares final output only.
5. **Save settings** and export a PNG for the candidate you want to discuss. Record a region or feature so somebody else can locate your observation. “Looks cleaner” alone is insufficient.

<details>
<summary>Reveal the expected mechanism, then compare it with your observation</summary>
<p>Gaussian averaging uses spatial distance, so it can blend across a real edge. Bilateral averaging also penalizes signal differences. A larger range sigma admits more dissimilar samples; it can suppress more noise but also mix structures. A very small sigma may treat noisy fluctuations as edges and leave them intact. Edge preservation is conditional, not guaranteed.</p>
<p>Spatial sigma here is in same-color CFA-plane pixels: one plane pixel spans two sensor pixels. Moving the filter to RGB changes both support and range-distance meaning. That is a separate experiment, not a clean test of placement with equivalent numerical settings.</p>
</details>

**Do not read a live PSNR into the workbench.** It displays clipping, timing, histograms and pixels, not paired-reference PSNR. The next tables are precomputed measurements for the exact recorded configurations. If you move a slider, those table values do not update and no longer describe your new configuration.

<a id="selection"></a>
## 5. Select on tuning data, then freeze

The source experiment tried the following grid on scenes 001/002. Each score averages instance PSNRs within a physical scene, then averages the two scene means. It is not PSNR computed from a pooled mean-squared error.

| Filter | Spatial sigma | Range sigma | Tuning RAW PSNR, dB |
|---|---:|---:|---:|
| Gaussian | 0.5 | — | 43.648 |
| Gaussian | 1.0 | — | 44.861 |
| Bilateral | 0.5 | 0.010 | 41.114 |
| Bilateral | 0.5 | 0.025 | 42.245 |
| Bilateral | 0.5 | 0.050 | 42.861 |
| Bilateral | 1.0 | 0.010 | 42.886 |
| Bilateral | 1.0 | 0.025 | 45.556 |
| Bilateral | 1.0 | 0.050 | 46.355 |

The primary selection objective is RAW PSNR: `10 log10(1 / MSE)` with nominal range 1, using signed normalized RAW and the 512 × 512 evaluation interior. The surrounding 16-pixel halo supplies context and is excluded from scoring. Higher means closer to this particular reference under squared error, not universally better image quality.

**Make your selection now:** nominate one candidate per method, explain why, and say whether the table establishes a global optimum. Keep the second method as a comparison, not a setting you will choose after seeing evaluation data.

<details>
<summary>Reveal the frozen selections and the search limitation</summary>
<p>Gaussian spatial sigma 1.0 and bilateral spatial sigma 1.0 / range sigma 0.05 win their respective tested grids. Bilateral is the primary nominee under the declared RAW objective. Both winners are on search boundaries. The table establishes the best tested configurations, not a global optimum. In a fresh development cycle you could extend or refine the tuning search, constrained by visual quality and compute cost, before freezing a new candidate.</p>
</details>

Download exact presets: <a href="../reports/tuning-identity.json" download>baseline</a> · <a href="../reports/tuning-gaussian.json" download>Gaussian</a> · <a href="../reports/tuning-bilateral.json" download>bilateral</a>. Use **Load settings** in the workbench; this changes configuration without switching the current sample. In your tuning record, freeze the configuration, scene split, metrics, renderer, code revision and thresholds before proceeding.

These are retrospective checkpoints around an already public experiment, not access controls or a claim that the results are unknown to the builder. Once you inspect scenes 003/004, you cannot use them to retune and still call them untouched test data.

<a id="validation"></a>
## 6. Review held-out evidence, including failures

Before opening the results, predict: can the RAW winner lose on rendered PSNR? Can a positive average coexist with a substantial regression? Will passing the average gate guarantee the worst rendered crop passes?

<details>
<summary>Reveal the recorded validation scores</summary>
<p>These are actual frozen-study measurements on scenes 003/004. Decisions use unrounded numbers. ΔRAW compares the same instance against filter off.</p>
<table>
<thead><tr><th>Instance / scene</th><th>Gaussian ΔRAW, dB</th><th>Bilateral ΔRAW, dB</th><th>Gaussian sRGB PSNR, dB</th><th>Bilateral sRGB PSNR, dB</th></tr></thead>
<tbody>
<tr><td>0055 / 003</td><td>+5.769</td><td>+3.610</td><td>32.425</td><td>31.340</td></tr>
<tr><td>0064 / 003</td><td>+7.660</td><td>+3.651</td><td>34.262</td><td>32.936</td></tr>
<tr><td>0070 / 003</td><td>+9.728</td><td>+9.645</td><td>36.417</td><td>36.378</td></tr>
<tr><td>0076 / 004</td><td>+6.938</td><td>+2.859</td><td>22.901</td><td>19.917</td></tr>
<tr><td>0087 / 004</td><td>−3.496</td><td>+1.926</td><td>29.766</td><td>30.313</td></tr>
<tr><td>0090 / 004</td><td>−4.456</td><td>+1.338</td><td>32.736</td><td>34.015</td></tr>
</tbody></table>
<p>The scene-weighted mean ΔRAW is <strong>+3.691 dB Gaussian</strong> and <strong>+3.838 dB bilateral</strong>. Mean rendered PSNR reverses that ranking: <strong>31.418 dB Gaussian</strong> versus <strong>30.816 dB bilateral</strong>. The fixed reference renderer has denoising and sharpening disabled. Color transforms, clipping and the sRGB transfer function change how errors are weighted, so the rankings need not agree.</p>
<img src="../reports/tuning-walkthrough.png" alt="Tuning grid and six held-out RAW PSNR changes. Gaussian regresses on instances 0087 and 0090; bilateral improves each instance.">
<p>Scores are derived from the existing study. The dashed regression threshold is an illustrative requirement chosen afterward.</p>
</details>

Now reproduce two review cases. Open a baseline, hold A, then load a frozen preset or change only its specified controls. Use the exact same sample for both sides.

<p class="walkthrough-actions"><a class="button" href="https://sungbeen-camera-isp-lab.junsb090.chatgpt.site/?sample=siddcc-0076&config=%7B%22exposure_ev%22%3A0.0%2C%22black_offset%22%3A0.0%2C%22wb_r%22%3A1.0%2C%22wb_g%22%3A1.0%2C%22wb_b%22%3A1.0%2C%22demosaic%22%3A%22mhc%22%2C%22denoise%22%3A%22none%22%2C%22denoise_position%22%3A%22raw%22%2C%22noise_spatial%22%3A1.0%2C%22noise_sigma%22%3A0.025%2C%22tone_strength%22%3A0.0%2C%22sharpen%22%3A0.0%2C%22clip_negative%22%3Afalse%7D" target="_blank" rel="noopener">Inspect case 0076</a> <a class="button" href="https://sungbeen-camera-isp-lab.junsb090.chatgpt.site/?sample=siddcc-0090&config=%7B%22exposure_ev%22%3A0.0%2C%22black_offset%22%3A0.0%2C%22wb_r%22%3A1.0%2C%22wb_g%22%3A1.0%2C%22wb_b%22%3A1.0%2C%22demosaic%22%3A%22mhc%22%2C%22denoise%22%3A%22none%22%2C%22denoise_position%22%3A%22raw%22%2C%22noise_spatial%22%3A1.0%2C%22noise_sigma%22%3A0.025%2C%22tone_strength%22%3A0.0%2C%22sharpen%22%3A0.0%2C%22clip_negative%22%3Afalse%7D" target="_blank" rel="noopener">Inspect case 0090</a></p>

- **0076, N6 ISO 3200:** compare both filters on the worst rendered case. Pair your output observation with the recorded reference comparison in [Study 03](experiments/03-denoise.md). Do not infer the cause from a score alone. Identify whether your concern is residual noise, lost structure, color bias or another artifact, and say what further measurement would distinguish them.
- **0090, IP ISO 1600:** compare Gaussian with baseline, then bilateral. Explain how the Gaussian output can score better after rendering while its RAW score regresses. A measurement-domain change is sufficient for a rank change; “the metric is broken” is not a diagnosis.

For a visual review, record at least a uniform-looking region, fine structure and an edge at fixed zoom. Keep the candidate identity hidden when practicable, keep the display/viewing conditions consistent, and separately record preference and detected artifacts. Your observations remain **pending until you write them**; the preset tables are not a completed human evaluation.

### A late request: “Can we make it crisper?”

<p><a class="button" href="https://sungbeen-camera-isp-lab.junsb090.chatgpt.site/?sample=siddcc-0076&config=%7B%22exposure_ev%22%3A0.0%2C%22black_offset%22%3A0.0%2C%22wb_r%22%3A1.0%2C%22wb_g%22%3A1.0%2C%22wb_b%22%3A1.0%2C%22demosaic%22%3A%22mhc%22%2C%22denoise%22%3A%22bilateral%22%2C%22denoise_position%22%3A%22raw%22%2C%22noise_spatial%22%3A1.0%2C%22noise_sigma%22%3A0.05%2C%22tone_strength%22%3A0.0%2C%22sharpen%22%3A0.0%2C%22clip_negative%22%3Afalse%7D" target="_blank" rel="noopener">Open the frozen bilateral candidate</a></p>

Hold A, then set **Sharpening = 1.5**. Predict what happens to both edges and remaining noise. You can also <a href="../reports/tuning-sharpened.json" download>download the sharpening ablation</a>. Across the recorded evaluation scenes, this changes mean rendered PSNR from **30.816 to 26.997 dB**, a **−3.819 dB** change. [Study 04](experiments/04-order.md) includes the profiles and individual results. This establishes a fixed-reference penalty, not that every viewer dislikes sharpening. A crisper appearance does not by itself demonstrate recovered scene detail.

<a id="review"></a>
## 7. Make a release decision

Complete your tuning record before revealing the suggested review. Address all three numerical gates, pending evidence, one failure case, and the next experiment you would fund. You may challenge the simulated requirements, but changing a requirement after a failure must be recorded as a new decision, not a retroactive pass.

<details>
<summary>Reveal the model engineering review</summary>
<table><thead><tr><th>Gate</th><th>Gaussian</th><th>Bilateral</th></tr></thead><tbody>
<tr><td>Mean ΔRAW ≥ +2 dB</td><td>Pass: +3.691</td><td>Pass: +3.838</td></tr>
<tr><td>Every ΔRAW ≥ −1 dB</td><td>Fail: worst −4.456</td><td>Pass: worst +1.338</td></tr>
<tr><td>Every rendered PSNR ≥ 25 dB</td><td>Fail: worst 22.901</td><td>Fail: worst 19.917</td></tr>
<tr><td>Visual review / target performance / calibration</td><td>Unverified</td><td>Unverified</td></tr>
</tbody></table>
<p><strong>Decision: hold/rework both candidates under this brief.</strong> Bilateral is the stronger RAW-component candidate under the declared criteria, but fails the rendered minimum on 0076. Gaussian's positive average conceals two RAW regressions. Neither is a production-calibrated setting.</p>
<p>Recommended next work: investigate 0076 against the paired reference and residuals, obtain controlled noise/calibration evidence, and test whether a signal-dependent filter improves the failure without harming the cleaner cases. Expand tuning on development data and reserve new physical scenes for the next final evaluation. Measure full-frame runtime and memory on a specified target. Do not keep adjusting 003/004 and reporting the same split as unseen validation.</p>
<p>A responsible report distinguishes “the algorithm improved this average” from “this configuration meets the product requirements.” A documented hold is an engineering result.</p>
</details>

## 8. Turn the exercise into your own portfolio evidence

Keep the supplied measurements attributed to this repository. Add your own saved settings, annotated observations, prediction that was wrong, and a new experiment. Describe the simulated brief honestly in an interview; do not present it as commercial camera tuning experience.

One useful next experiment is to extend the bilateral grid on scenes 001/002, then obtain new real paired scenes for a fresh evaluation. Another is to compare RAW/RGB placement with matched physical support and separately tuned range scales. State the hypothesis, fixed controls, split and stopping rule before running it. The existing six evaluation instances become known diagnostic examples once inspected.

A strong interview explanation sounds like: “I selected a RAW reconstruction objective, froze a small tuning search by physical scene, checked individual regressions and a fixed renderer, and separated missing calibration from subjective rendering decisions. Here is my actual observation, the failure it exposed, and the next measurement I proposed.” Fill in the observation yourself.

### Reproduce and inspect the evidence

The [assignment data](../reports/tuning-walkthrough.json) includes full-precision scores, configurations, thresholds, original experiment revision and hashes. The [source study](../reports/results.json) remains unchanged. Derive the assignment report and figure locally with:

```powershell
python scripts/build_tuning_walkthrough.py
```

This command derives the teaching artifacts; it does not re-run the ISP measurements. To repeat the original processing use `python scripts/run_studies.py` as described in the [methods](methods.md). Numerical results refer to the recorded source revision and dataset, not to arbitrary future edits.

Continue with the [interview preparation prompts](interview.md) and keep your completed tuning record alongside your own experiments in GitHub.
