# Tuning walkthrough implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Let the user rehearse an evidence-based ISP parameter selection and release review.

**Architecture:** Extend the existing Markdown guide system with a retrospective assignment, derive evidence from the frozen study, and add validated workbench URL launches. Numerical pipeline behavior stays unchanged.

**Tech Stack:** Existing Python/NumPy/Matplotlib, Markdown, vanilla JavaScript and Node tests.

**Spec:** [Guided tuning review](../specs/2026-12-25-tuning-walkthrough-design.md).

## Global constraints

Real bundled data only. Product gates are explicitly illustrative, selected after existing results. Preserve physical-scene splits and metric domains. No claim of complete sensor calibration or industry certification. Continue inline in the established feature branch; no new dependencies.

## Review focus

- Invalid or oversized URL configuration must fail visibly and cannot select arbitrary paths.
- Launch settings survive metadata loading; later sample changes reset normally.
- Acceptance decisions use full-precision individual and scene-weighted values, not rounded table entries or only a favorable average.
- A learner understands which numbers are actual measurements and which requirements are simulated; validation scenes cannot become fresh test data after inspection.
- Workbench links, downloadable presets, disclosures, and the worksheet work on the published Site and remain readable at narrow widths.

## Task 1: Reproducible assignment evidence

**Files:** create `scripts/build_tuning_walkthrough.py`, `tests/test_tuning_walkthrough.py`, generated `reports/tuning-walkthrough.json`, `reports/tuning-walkthrough.png`, `reports/tuning-*.json` presets.

**Interfaces:** `summarize(results: dict) -> dict` emits source candidate scores, frozen configs and evaluation gates per method. `main()` adds source-report hash/revision and writes artifacts.

- [x] Add tests using existing results: bilateral passes both RAW gates but fails rendered minimum; Gaussian fails individual regression gate; both identify instance siddcc-0076 as worst rendered result. Reject incomplete baseline pairing.
- [x] Run targeted tests and observe failure before adding the implementation.
- [x] Implement the derivation without re-running the ISP study; produce figure and validated standalone presets including identity and sharpening ablation.
- [x] Run tests, generate artifacts, inspect figure and exact numeric values, then commit.

## Task 2: Launch exact workbench cases

**Files:** modify `web/state.js`, `web/app.js`, `tests/web-state.test.mjs`.

**Interfaces:** `parseLaunch(search, sampleIds)` returns `{sample, config}` with defaults merged, using pixls-2249 when no sample is specified. Reject unknown samples, config over 20000 characters, invalid config and inherited-property names. `selectSample(id, initialConfig=defaults)` initializes settings before asynchronous metadata work.

- [x] Add failing tests for default launch, configured launch, invalid sample/config/size, and inherited-property keys.
- [x] Implement validation and bootstrap integration; preserve existing sample-switch behavior.
- [x] Run Node tests and verify actual browser result config for a walkthrough link, a subsequent sample switch, and a malformed launch.
- [x] Commit the tested launch support.

## Task 3: Teach, connect and publish

**Files:** create `docs/tuning-walkthrough.md`, `reports/tuning-record-template.txt`; modify `README.md`, `docs/learning.md`, `web/index.html`, and document styles if required.

- [x] Write the brief, evidence audit, calibration decisions, controlled trials, tuning sweep, freeze, held-out reveal, release review, and further experiment instructions with source attribution.
- [x] Include exact launch/config links, prediction and review disclosures, actual per-instance failures, and the reusable tuning record. Mark unperformed visual/performance gates pending.
- [x] Build/check site, verify actual launch links, desktop/mobile rendering and source/data links; run the complete relevant suites once after integration.
- [x] Obtain one independent review of this change, resolve material findings once, and commit.
- [x] Push to the existing GitHub repository, verify CI, publish the existing public Site, verify the live guide, and stop the owned preview server.

Completion: implementation commit ca5a12f passed GitHub Actions run 51775551009. Public Site version 3 deployed successfully. Live guide, figure, five downloadable files and actual bilateral workbench computation verified; owned preview server stopped. This closing update changes the execution checklist only.
