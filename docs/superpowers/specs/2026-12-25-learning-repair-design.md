# Repair the learning experience

The owner reports that the workbench shows visual effects but does not produce fundamental, useful takeaways. This repairs the originally requested learning material, using the existing pipeline and real RAW data. It does not add another processing feature.

## Approach

Longer control tooltips would explain individual settings but would still leave the learner without a method. A new interactive course would add substantial interface work before establishing that the teaching is useful. Use a complete worked lesson first, with reproducible evidence, predictions, explanations, and a diagnostic exercise. This is the implementation choice, not an additional user-approved feature specification.

## Scope

- Teach the simple sensor signal model and distinguish additive offset, multiplicative digital gain, and white balance.
- Use three existing real camera crops to measure a deliberately injected residual black error of +0.002 after metadata normalization. Freeze green-sample intensity groups before the perturbation; distinguish their relative change from an absolute change.
- Check the predicted linear RGB error vector against the actual core, with filtering, tone compression, and sharpening off and clipping deferred. Do not claim the baseline metadata is calibrated ground truth.
- Explain why digital gain leaves pre-clipping SNR unchanged, why early clipping biases signed estimates, and why RAW and rendered metrics can rank denoisers differently.
- Give the learner a concrete diagnosis and follow-up measurement, not unexplained questions or preset recommendations.
- Make the lesson easy to find beside the workbench and clarify the black-offset label.

## Evidence and limits

All measured figures come from the bundled captures. Illustrative scalar examples are explicitly mathematics, not new image data. Intensity bands contain scene structure and are not noise-estimation regions. Absolute black-level calibration requires suitable dark/calibration captures, which these ordinary scenes do not provide. No new benchmark or sensor-characterization claim is introduced.

## Verification

Replay the case script, verify offset and gain identities against actual pipeline output, inspect the figure, check generated document anchors and assets, and preview the lesson at desktop and mobile widths. Preserve the existing numerical implementation and study results.
