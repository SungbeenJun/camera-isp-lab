# Interview walkthrough

Treat this as a preparation checklist. Use only claims you can reproduce and explain yourself.

## A five-minute demonstration

1. **Problem, 30 seconds.** Explain that a RAW sensor mosaic is not a finished RGB image. Your goal is to make ISP trade-offs inspectable and reproducible on real captures.
2. **Architecture, 45 seconds.** Show the native adapter, the shared NumPy core, the browser worker, and the experiment runner. Explain why the public demo uses native-resolution crops while the CLI tiles full frames.
3. **One diagnosis, 60 seconds.** Use the [worked black-level lesson](learning.md#black-level). Predict why an additive error has a larger relative effect on weak signals, distinguish it from gain, and explain why unequal RGB errors can originate before white balance. State what dark/calibration data you would need before estimating an absolute black level.
4. **One controlled experiment, 90 seconds.** Show the frozen scene split and paired denoising table. Explain why Gaussian and bilateral reverse rank between RAW PSNR and rendered PSNR, without claiming this table isolates the cause or establishes visual preference. Describe the tuning objective, fixed clean renderer and small evaluation scope.
5. **Engineering decision, 45 seconds.** Explain stale worker result rejection, payload verification, or tile halos. Point to the test that would catch a failure.
6. **Next step, 30 seconds.** Name a limitation you can address next: noise calibration, calibrated color, matched-support ordering, C++ optimization, or hardware profiling.

## Questions you should be able to answer

- What would happen if black level were subtracted twice from SIDD-CC?
- Why preserve values below zero and above one in intermediate stages?
- How does Bayer phase change when a crop starts at an odd coordinate?
- Which quantities are DN, normalized linear values, camera RGB, linear sRGB, and encoded sRGB?
- Why can a bilateral filter hurt a low-noise or textured example?
- Why is a Gaussian-blurred reference an invalid way to make a candidate look better?
- Why are six instances from two scenes not six independent scene observations?
- Which parts run on the CPU, and what does the reported timing exclude?
- What additional information is required before claiming Delta E, MTF, or calibrated image quality?

## An honest résumé draft

After you have reproduced and extended the project, adapt this to your actual contribution:

> Built and evaluated a Bayer image-processing reference pipeline using real camera RAW data, with interactive stage tuning, reproducible configurations, analytical tests, and scene-separated paired denoising experiments. Implemented and explained normalization, demosaicing, color transforms, denoising, tone mapping and sharpening; documented quality and performance trade-offs.

Add measured numbers only with the image dimensions, metric domain, baseline, and evaluation scope. Do not imply embedded deployment, real-time throughput, novel research, or calibrated color accuracy that this project has not demonstrated. Be transparent about coding assistance and show the changes, reasoning, and experiments you personally own.
