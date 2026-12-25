# Camera ISP Lab Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Deliver a real-RAW interactive ISP laboratory, reproducible studies, GitHub source, and a public demo.

**Architecture:** A NumPy numerical core runs natively and in a Pyodide module worker. Native adapters prepare licensed Bayer bundles; the browser provides tuning and comparisons; CLI studies generate published evidence from the same code.

**Tech Stack:** Python 3.12+, NumPy, rawpy, h5py/SciPy, Pillow, Matplotlib, pytest; HTML/CSS/JavaScript, Pyodide; GitHub and Sites static hosting.

**Spec:** [Approved design](../specs/2026-12-25-camera-isp-lab-design.md).

## Global Constraints

- Real public RAW captures drive the demo and studies; synthetic arrays are test fixtures only.
- Individually checked CC0 camera samples; SIDD notices and preprocessing state retained.
- Four Bayer layouts, explicit data domains, signed linear intermediates, no double normalization.
- Shared NumPy core; native/browser agreement tolerance 1e-6, at most one output code after quantization.
- Scene-level tuning/evaluation split; no ground-truth claims for camera JPEG or another renderer.
- Public source and demo requested and approved; do not request another conversational publication gate.
- Work in the new repository on `feature/isp-lab`; there is no existing checkout to isolate.

## Review Focus

- Unsupported RAW layouts and shifted CFA phase: reject or explicitly preserve/update phase (Task 2).
- Normalized research arrays: never subtract camera DN black levels twice (Task 1/2).
- Slider races and sample changes: an old worker result cannot overwrite current state (Task 3).
- Invalid imported parameters or bundles: reject nonfinite/out-of-range values and unexpected shapes (Task 1/3).
- Paired comparisons: freeze reference rendering, preserve scene split, and disclose all metric domains (Task 4).

### Task 1: Validated numerical core

**Files:** `pyproject.toml`, `src/isp_lab/core.py`, `src/isp_lab/metrics.py`, `tests/test_core.py`, `tests/test_metrics.py`.
**Interfaces:** `default_config() -> dict`; `process(raw, metadata, config=None) -> dict` with `stages`, `rgb`, `stats`, `timings`; `demosaic(raw, pattern, method)`; `psnr(candidate, reference, data_range=1.0)`.
- [x] Write analytical tests: all CFA patterns, sampled values preserved, constant reconstruction, signed black subtraction, normalized bypass, identity CCM, transfer endpoints, filter invariants, bad configuration, identical PSNR represented without JSON infinity.
- [x] Run `python -m pytest tests/test_core.py tests/test_metrics.py -q`; confirm missing module failure.
- [x] Implement Bayer indexing, bilinear/MHC, same-site RAW denoise and RGB placement, white balance, CCM, rendering, sharpening, validated configuration, metrics.
- [x] Run the same tests; require all pass and no unexplained warnings.
- [x] Commit numerical core and its tests.

### Task 2: Real data and reproducible native interface

**Files:** `src/isp_lab/data.py`, `src/isp_lab/cli.py`, `scripts/acquire_data.py`, `data/manifest.json`, `tests/test_data.py`, `tests/test_cli.py`.
**Interfaces:** `read_bundle(path) -> (array, metadata)`; `write_bundle(path, array, metadata)`; native `prepare`, `run`, `data fetch` commands; JSON metadata plus little-endian raw array payload.
- [x] Write tests for lossless round-trip, dtype/domain validation, crop-phase handling, missing metadata, output collision and CLI artifacts; confirm failure before implementation.
- [x] Acquire rawpy in a local environment and bounded licensed real camera samples; inspect decoded dimensions, CFA and color metadata. Fetch a bounded paired SIDD subset with actual notices.
- [x] Prepare representative 512-pixel crops with filtering context and source attribution; retain originals outside Git. Derive documented camera-to-output matrices and inspect actual rendered previews.
- [x] Implement native adapters, manifest-driven downloads/checksums, bundle I/O, CLI validation and output artifacts.
- [x] Run data/CLI tests and a full real-data CLI run; commit code/manifests/permitted small bundles.

### Task 3: Interactive public tuning workbench

**Files:** `web/index.html`, `web/styles.css`, `web/app.js`, `web/worker.js`, `web/state.js`, `tests/web-state.test.mjs`, `scripts/build_site.py`.
**Interfaces:** worker messages `{id, sample, config}` return stage displays, final RGB bytes, statistics and timings; monotonically increasing request IDs. State logic imports/exports the same config schema.
- [x] Test latest-request handling, A/B snapshots and configuration round-trip in Node before implementing state logic.
- [x] Build a responsive scientific workbench with source/sample metadata, slider/numeric controls, stage selection, A/B wipe and linked zoom, histograms, pixel readout, saved settings, PNG export and accessible errors/loading states.
- [x] Use the exact Python core in a pinned Pyodide worker; recompute actual Bayer crops and cache sample loading. Bound pending work to the newest request.
- [x] Build static output, serve it, and verify sliders alter the rendered pixels; verify reset, A/B, sample change, configuration import/export, stale-result behavior and native/browser parity.
- [x] Commit UI, worker, build tool and verification evidence.

### Task 4: Studies, learning material and portfolio reports

**Files:** `src/isp_lab/experiments.py`, `experiments/*.json`, `scripts/run_studies.py`, `docs/experiments/*.md`, `docs/learning.md`, `docs/methods.md`, `README.md`, `tests/test_experiments.py`.
**Interfaces:** versioned experiment configurations and `results.json` with per-scene values, fixed evaluation settings, provenance, timing context and source revision.
- [x] Write tests preventing overlapping physical scenes, candidate-dependent reference rendering, and mismatched metric domains; confirm failure.
- [x] Implement and run shadow/color sensitivity, demosaicing comparison, paired denoising and stage-order/sharpening studies. Keep tuning decisions separate from held-out evaluation.
- [x] Generate actual figures/crops and publish measured values, including regressions. Explain missing evidence without inventing it.
- [x] Write learning exercises, equations/assumptions, algorithm sources, interpretation prompts and interview walkthrough; link from the live lab.
- [x] Run tests and reproducibility checks; commit reports and compact evidence.

### Task 5: Validation, review and publication

**Files:** `.github/workflows/test.yml`, `.github/workflows/pages.yml`, `LICENSE`, `THIRD_PARTY.md`, `.openai/site.json`.
- [x] Run full tests and build; scan tracked files for unintended dataset/cache/credential content; check internal links and representative browser layouts.
- [x] Obtain one independent whole-project code review and fix material findings with regression tests.
- [x] Commit verified work locally; reviewed implementation is d9b4ba6, final reports are fff575f.
- [ ] Create/push the public GitHub repository: blocked by missing GitHub write authentication. The connected account can be identified, but Git Credential Manager has no signed-in account and the browser is at the sign-in page.
- [x] Publish the static demo with Sites, enable public access as requested, and verify the returned deployment plus user-facing URL. Published version 1 at https://sungbeen-camera-isp-lab.junsb090.chatgpt.site on 2026-12-25.
- [ ] Report tested capabilities, actual URLs, remaining limitations and any blocked external step accurately.

## Execution notes

User explicitly approved implementation. Continue through the tasks without another planning-choice or publishing confirmation. Native inline execution is chosen because all layers share a numerical contract; the final reviewer provides the independent check. Detailed progress and deviations live in the ignored execution ledger and material deviations are summarized in the final handoff.
