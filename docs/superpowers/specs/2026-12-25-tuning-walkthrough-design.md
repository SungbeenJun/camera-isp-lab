# Guided ISP tuning review

## Intent

Add a hands-on walkthrough showing how an imaging engineer turns a product requirement into a measured parameter choice and a defensible release decision. The user wants to understand the process beyond subjective slider adjustments.

## Approach

Use a guided assignment in the existing documentation and workbench. A general essay would not let the learner rehearse the decision. A separate course application would duplicate the existing pipeline. The implementation choice is a sequence of engineering checkpoints, exact workbench launch links, real recorded measurements, answer disclosures, and a reusable tuning record.

## Scope and constraints

- Simulate an indoor smartphone RAW-denoising component review. Product thresholds are illustrative teaching requirements chosen after the existing study; never imply pre-registration, a universal industry standard, or an actual customer's specification.
- Reuse the existing SIDD-CC tuning/evaluation split and all eight candidate scores. Do not generate RAW data or rerun the published study merely to change its presentation.
- Distinguish sensor calibration, algorithm trade-offs, and rendering preferences. Explain which evidence is missing for black-level, color and noise calibration.
- Show candidate selection on tuning scenes before the held-out reveal. Explain that browsing published evaluation results makes this a retrospective simulation; future tuning needs fresh held-out data.
- Three illustrative numerical gates: scene-averaged RAW PSNR improvement at least 2 dB; no individual RAW PSNR regression worse than 1 dB; every held-out rendered PSNR at least 25 dB. Visual review and target-device performance remain separate unverified gates.
- Show why bilateral passes the RAW gates but fails the rendered guardrail, and why Gaussian's mean hides individual regressions. End with a hold/rework decision, not a claim of calibrated production readiness.
- Explain realistic tuning of other controls through controlled comparisons, measurement needs, and explicit preservation of defaults when evidence is unavailable.
- Add URL launch support accepting a known sample ID plus validated partial JSON config. Apply the configuration before metadata loading; preserve edits made during loading. Reject invalid launches visibly, without fetching arbitrary sample paths.
- Keep the NumPy ISP unchanged. Use existing packages, buildless web assets, accessible native disclosures, and responsive document styles.
- Continue in the current feature branch and established checkout. Commit and publish the requested addition to the existing GitHub repository and public Site under the user's existing authorization.

## Evidence and outputs

A report script derives the walkthrough table, gate decisions, configuration downloads and a two-panel figure from the existing results, with the source report SHA-256 and original experiment revision. The guide links exact presets to the workbench and offers a blank text tuning record. Local/CI tests cover URL/config validation and real-data gate decisions; browser QA verifies that launch links actually affect rendered settings and that the guide is readable on mobile.
