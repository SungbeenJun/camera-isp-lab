# Camera ISP Lab: real RAW tuning and evaluation lab

Status: approved by the project owner on 2026-12-25 ("yes. implement").

Date: 2026-12-25

Revision: updated for real Internet-sourced RAW data, an interactive tuning website, and stronger interview evidence. A fresh independent builder review of this revision reported no important unanswered questions. This is a design review, not implementation or numerical validation.

## Purpose

Build a personal camera image signal processing (ISP) laboratory that supports three outcomes together:

1. Learn how raw sensor measurements become a useful image, including the assumptions and failure modes of each stage.
2. Run repeatable experiments, test implementations, and measure quality and performance trade-offs.
3. Publish source code and evidence-backed technical reports on GitHub and a public portfolio site suitable for job applications.

The owner explicitly requested GitHub commits, public analysis and findings, thorough learning, and a job application portfolio. They then requested Internet-sourced camera RAW data instead of generated demonstration scenes, personal control over tuning parameters with visible results, and a website or demo substantial enough to explain at a job interview. These are now core requirements. The architecture below is the builder's recommendation; the revised design has not yet been approved. The default supports camera/ISP software roles with both image quality and implementation evidence.

## Existing environment and constraints

- The selected workspace currently contains this design document and is not yet a Git repository. No existing project instructions were found in the workspace or its checked parent directories.
- Windows development environment: Python 3.12.4, GCC 13.2.0, and CMake are available.
- NumPy, SciPy, Matplotlib, Pillow, pytest, and PyYAML are discoverable. Their import compatibility and versions have not yet been tested. rawpy and a browser Python runtime have not yet been installed or tested.
- GitHub is connected as `SungbeenJun`. A destination repository does not yet exist in this workspace. The connected tools inspected so far do not offer repository creation; an authorized browser workflow or an available CLI will be needed if no suitable destination already exists.
- No Git author name or email was returned by the configuration checks. Use an owner-approved identity or the connected account's GitHub noreply identity when committing; never invent a personal email.
- Camera hardware, personal RAW photographs, prior ISP experience, and a deadline have not been supplied. Initial work will use a small, documented collection of real public RAW captures. Tiny analytical arrays remain appropriate for unit tests, but are not the demonstration or experimental dataset.
- The official raw.pixls.us catalog was accessed successfully and includes per-file license labels, download links, and checksums. Its full-RAW Canon EOS 7D entry 131 is marked CC0 and about 24 MB; this is a verified catalog candidate, not a decoded or visually accepted project sample. Entries 129/130 are sRAW/mRAW and must not be assumed to be Bayer RAW.
- Official SIDD, its camera-pipeline repository, and the SIDD-CC follow-up were inspected. Actual paired-array downloads, shape/metadata checks, and sample selection are still pending. Do not call the dataset prepared or claim results from it.
- No actual algorithm, experiment, benchmark, publication, or finding exists yet. This document describes intended work.

## Approaches and recommendation

| Approach | What it provides | Trade-off |
| --- | --- | --- |
| Local Python dashboard | Fastest route to arbitrary local RAW files and full-resolution controls | Recruiters must install it, or a Python server must be hosted separately |
| Separate JavaScript browser ISP and Python reference | Small browser runtime and flexible UI | Two numerical implementations must stay in sync; extra work before conclusions are trustworthy |
| Shared Python numerical core running locally and in a browser worker | One inspectable implementation supports both reproducible experiments and an accessible public demo | Browser runtime has an initial download/startup cost; interactive work must use bounded real RAW crops |

Recommended by the builder: the shared Python core, with Pyodide in a module Web Worker for the public demo. Pyodide documents worker execution and loading NumPy; this establishes a supported implementation route, not measured performance for this application. Benchmark a representative crop early. Keep a native Python CLI for full-resolution processing, dataset preparation, quantitative sweeps, and publication. Add selected C++ ports after the reference and measurements are trustworthy.

Use a NumPy-only core for the shared ISP; isolate rawpy, MATLAB/HDF5 decoding, plotting, report generation, and file-format dependencies in native adapters. Use plain HTML/CSS/JavaScript for the interactive presentation, canvas views, and worker messages. Use pytest for numerical checks and browser interaction tests for the tuning workflow. Notebook examples call the package and never contain the only copy of an algorithm.

Publish the static demo and reports through the available Sites workflow, with the project source and experiment records in the owner's GitHub repository. Keep the static output portable to GitHub Pages. No hosted Python processing service is required. Pin the browser runtime and package assets to tested versions. Proposed repository name: `camera-isp-lab`, subject to availability. Verify the actual publication URLs before sharing them as live.

## Real RAW dataset strategy

Use the sources for different purposes rather than treating every image as interchangeable ground truth.

| Source | Role in this project | Selection and limits |
| --- | --- | --- |
| [raw.pixls.us](https://raw.pixls.us/) | Untouched camera files for ingestion, metadata, black-level handling, white balance, demosaicing, and real-scene tuning | Select only individually verified CC0 samples for public bundles. Require a supported Bayer layout. The catalog contains mixed licenses and non-Bayer or partially processed formats. No clean reference is implied. |
| [SIDD](https://abdokamel.github.io/sidd/index.html) | Real noisy/reference pairs for a quantitative denoising study | The official site states MIT licensing and provides normalized, black-subtracted RAW arrays with metadata. Preserve the actual notices. These arrays must bypass sensor-DN black subtraction and normalization. Reference images are estimates, not perfect physical truth. |
| [SIDD-CC](https://mhdmohammadi.github.io/SIDD-CC/) | A later investigation of black-level clipping bias and reference construction | The authors identify a color bias in the original reference preparation. Treat this as a published result to reproduce, not a new discovery by this project. The [data card](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC) describes unclipped normalized Bayer arrays and different splits; preserve negative values and version the two datasets separately. Check its distribution terms before bundling. |
| [MIT-Adobe FiveK](https://data.csail.mit.edu/graphics/fivek/) | Possible later tone-rendering comparisons | Expert-edited outputs represent aesthetic renditions, not a clean sensor reference. The source has separate research licenses. It is not the default public demo asset source. |

Initial selection target: 6-8 interesting CC0 Bayer captures across at least two camera models, covering dark regions, texture, neutral/colored objects, and highlights; plus a manageable paired SIDD subset of at least 12 instances across at least four scene IDs and two cameras. Visually inspect candidates and retain source IDs before deciding the exact set. Acquire files individually or through a bounded official subset; do not mirror entire archives. If an archive is the only available download, state its actual size before a large transfer.

Freeze tuning and evaluation splits by physical scene ID before tuning. Every crop, repeated capture, and camera/ISO variant of a scene stays in the same split. Reserve at least two scene IDs for evaluation. Publish the subset manifest and per-scene results; make no claim of a full SIDD benchmark or leaderboard score. A small subset is useful engineering evidence with limited generalization.

Each admitted sample records source URL/ID, author if available, license and notice, download date, checksum, original filename, camera/exposure metadata when available, visible crop, orientation, CFA, black/white levels, normalization state, white-balance gains, color transform provenance, and reference-pair identity. Missing critical metadata excludes a sample from the curated demo until explicitly resolved. Full originals stay in an ignored local cache; public assets are small, licensed, lossless crops with provenance. Remove unnecessary location/device-identity metadata from hosted bundles.

Dataset preparation is an implementation acceptance gate: the project must actually decode selected camera files and paired arrays. Catalog availability alone does not satisfy it. If one source fails, use another verified real source and report any reduction in evaluable claims; do not quietly substitute generated scenes.

## Goals, non-goals, and failure conditions

### Goals

- Expose and explain individual stages with inspectable intermediate images and numerical arrays from real camera captures.
- Let the owner tune numeric controls, compare saved configurations, and reproduce the same result from a downloaded configuration.
- Separate image formation, ISP processing, evaluation, and publication so experiments can change one factor at a time.
- Make one documented command reproduce each included experiment from a clean installation.
- Test image-processing invariants and numerical conventions rather than only whether the program runs.
- Record real measurements with explicit color space, reference, crop, data range, and limitations.
- Support original technical writing: the owner can add hypotheses, observations, conclusions, and discussion of failed approaches.
- Publish small, understandable milestones rather than a single opaque final code dump.

### Non-goals for the first release

- Production firmware, a camera driver, real-time guarantees, FPGA/RTL, or complete sensor spectral simulation.
- A learned ISP, neural denoiser, video pipeline, HDR merge, or a fully calibrated commercial camera model.
- A multi-user service, cloud inference, paid infrastructure, or a general-purpose photo editor.
- Arbitrary proprietary RAW decoding inside the browser in the first release; rawpy runs in the native preparation tool. The public demo accepts curated bundles, and users can prepare their own supported RAW locally.
- A claim of physical calibration, noise-free ground truth, or state-of-the-art image quality from a small study.

### Failure conditions to avoid

- A polished gallery without reproducible code, measurements, or explanations.
- Implicit black-box RAW rendering hiding the algorithms this project is meant to teach.
- Comparing different image domains or crops and presenting the metric as an algorithm improvement.
- Calling generated prose the owner's personal finding before they have evaluated and understood it.
- Making the public demo depend on purchasing hardware, creating an account, or downloading a large research archive.
- Displaying JPEG-only filters or prerecorded parameter combinations as though a RAW pipeline is being recomputed.

## First release: a usable experiment loop

A visitor can open the public website, choose a real capture, and change ISP controls. The worker recomputes the pipeline from actual Bayer samples and updates the image, selected stage, histogram, and clipping statistics. A learner can export the parameters and reproduce the result locally, run a controlled sweep, and add a report explaining the trade-off.

Proposed command interface (not implemented yet):

```text
isp-lab data fetch --collection starter
isp-lab prepare --input data/raw/photo.dng --output data/prepared/photo
isp-lab run --config experiments/baseline.yaml --output runs/baseline
isp-lab sweep --config experiments/noise-detail.yaml --output runs/noise-detail
isp-lab report --run runs/noise-detail --output docs/generated/noise-detail
```

The deployed demo includes small real-RAW bundles and a pinned Python runtime loading path. Native experiments download documented originals or use the included small crops. Configuration validation rejects incompatible input domains, unsupported CFA layouts, inconsistent levels, and invalid metric comparisons. The native full-resolution path and the interactive crop path are labeled explicitly.

A run writes a configuration snapshot, input metadata, intermediate arrays, PNG previews, metrics, and an environment manifest. Reusing a nonempty output directory must require an explicit overwrite option or a new run name. The generated report links to the experiment configuration and source revision and shows whether the working tree was dirty.

## Interactive tuning workspace

The default experience is a desktop-friendly scientific workbench, with a compact layout on small screens. The owner is deciding the behavior; the builder may choose the visual styling.

```text
Camera ISP Lab             [Sample] [Experiment] [Source & method]
Camera / ISO / exposure / RAW domain / active crop

[ISP controls]             [Baseline A | Current B: linked pan/zoom]
Exposure                  [Before/after divider; 100% detail view]
Black-level offset        [RAW | normalized | WB | demosaic | output]
R/G/B white balance
Demosaic method            [Histogram] [Clipping] [Processing time]
Denoise method/strength    [Selected pixel / region statistics]
Tone / sharpen

[Reset] [Save A] [Save B] [Export settings] [Export PNG]
Hypothesis -> observations -> comparison -> reproduce this run
```

Required interactions:

- Sample selector, camera metadata, a source/attribution link, and a scene overview showing the active native-resolution crop.
- Sliders with numeric inputs for exposure compensation, black-level offset, white-balance gains, denoise strength, tone, and sharpening. Each exposes units, range, default, and a short explanation. White-balance gains are not mislabeled as calibrated color temperature. Exposure compensation is a digital multiplier on a fixed capture, not a new sensor exposure.
- Bilinear/Malvar-He-Cutler demosaicing selection; identity/Gaussian/bilateral denoising selection; stage bypass and baseline reset. Advanced controls may expose the color matrix with its provenance.
- Stage selector, linked A/B zoom and pan, wipe comparison, pixel readout, fixed-region statistics, per-channel histogram, and saturation/negative-value diagnostics in their labeled domains.
- A/B snapshots preserve the entire configuration, sample, crop, and pipeline version. Sampling a different scene clears or clearly separates incompatible comparisons.
- JSON import/export shared by UI and CLI; a compact shareable URL may encode public sample/configuration IDs. Do not put binary imagery or personal file paths in the URL. PNG export represents the displayed crop and includes a companion configuration.
- Dataset-paired metrics appear only when a valid reference exists. Changes to color/tone controls cannot silently make denoising metric values incomparable; show which fixed evaluation pipeline produced a score.

Keep the image viewer responsive using a module Web Worker, debounced changes, monotonically ordered request IDs, and only the newest pending request. Stale results never overwrite a newer parameter state. Cache deterministic upstream stages using input identity and relevant parameters. Show initialization/loading/error states; after failure the last valid preview stays identified as stale until a successful recomputation.

Target a 512 by 512 native-sensor-pixel crop with context pixels, expanding to larger views only after measurement. Do not resize or demosaic/re-mosaic the Bayer data as a shortcut. The overview thumbnail may be pre-rendered, but the experiment view must be computed from RAW. Use source pixels around the evaluated region as a halo for filter neighborhoods; record a common valid interior across compared methods. Any remaining boundary behavior is explicit.

Aim for sub-second warm updates on the measured desktop at the default crop size, but treat this as a usability target, not an achieved benchmark. Expensive modes can use an Apply control and accurate progress state. Report initial runtime loading separately from warm compute time. Pyodide/NumPy assets may be cached; do not promise fully offline first use.

The numerical core is shared, not translated into another algorithm for the website. Test native/worker stage outputs on the same bundles and configurations, using explicit tolerances. A public bundle stores a lossless integer or floating Bayer array, validated metadata, crop context, configuration schema version, and optional paired reference. It contains no executable user code. Parse imported configuration as data and validate shapes and finite numeric ranges before computation.

## Architecture and numerical contracts

### Input adapters and provenance

Provide two input routes:

1. **Camera files and prepared bundles.** A required native rawpy adapter decodes selected camera files and copies the visible mosaic plus metadata. Its purpose is unpacking, not implementing the ISP through a finished-image postprocessing call. The website consumes a losslessly prepared crop of that mosaic; full originals are processed natively. Accept only metadata-validated Bayer layouts in the first release.
2. **Paired research arrays.** A separate SIDD adapter reads the actual MAT/HDF5 representation, validates array shape and orientation, links noisy/reference pairs, loads the supplied camera metadata, and marks the data as already normalized and black-corrected. Never infer the input state from its filename extension. If SIDD-CC is added, it has its own dataset/version/domain identifier and split manifest.

Known-value arrays, constant fields, tiny Bayer neighborhoods, and injected defects remain numerical test fixtures. They are not substitute photographs and must not appear as evidence about real sensor quality. Data decoding and color-transform preparation are tested against upstream definitions and inspected actual metadata, not guessed field names or a universal Bayer pattern.

### Frame contract

- Bayer inputs are two-dimensional arrays with at least 2 by 2 pixels and even height and width in the first implementation.
- Accepted mosaics: RGGB, BGGR, GRBG, and GBRG. A pattern describes the top-left 2 by 2 tile of the supplied visible array. Cropping must update its phase or be constrained to an even offset.
- RGB arrays use shape `(height, width, 3)` with explicit R, G, B channel order.
- Inputs describe visible crop, orientation, source dtype, bit depth when meaningful, white level, black levels, Bayer pattern, normalization/clipping history, and, where known, exposure, analog/digital gain, and illuminant information.
- Black levels and gains can distinguish R, the two green sites, and B. Conversion to any shared green parameter must be explicit.
- The reference uses float64 arithmetic to simplify numerical reasoning. Precision reduction is an explicit later experiment; raw storage keeps the original integer values where available.
- Separate raw digital numbers, normalized camera-linear data, linear output RGB, and display-encoded RGB. Functions and result metadata must identify their domain.
- For sensor-DN inputs normalize using `(raw - black) / (white - black)`, validating white exceeds black at every applicable site. Preserve signed values through the baseline linear processing; make early flooring a named experimental option. An already-normalized input bypasses this stage. Metadata distinguishes sensor DN, normalized/clipped Bayer, and normalized/unclipped Bayer. Do not attempt to recover already-clipped measurements or relabel normalized offsets as sensor DN.
- Preserve highlight headroom after white balance and matrix transforms until the configured rendering/clipping stage. Record clipping fractions rather than hiding saturation.
- Boundary policies and any evaluation crop are explicit and shared across compared methods. No wrapped opposite-edge pixels in interpolation or filters.
- Finite, shape-preserving outputs are required for valid finite inputs. Disabled stages preserve the expected domain and metadata. Internal neighborhoods may use padded/context arrays; returned stage images correspond to the same requested crop.

### Pipeline stages

The order is a documented baseline, not a claim that every commercial ISP uses the same ordering.

```text
RAW Bayer
  -> black-level correction and normalization
  -> optional same-color defective-pixel correction
  -> optional lens-shading compensation
  -> optional RAW-plane denoising
  -> white-balance gains
  -> demosaicing
  -> camera-linear to output-linear RGB matrix
  -> optional RGB denoising
  -> exposure/tone rendering
  -> optional sharpening
  -> clipping and sRGB encoding
```

- **Black level:** scalar and CFA-site offsets with clearly stated units and normalization.
- **Defective pixels:** optional conservative same-color-neighbor correction, with analytical fixtures for correctness. Avoid calling a scene edge a proven sensor defect. It may be deferred after the four core studies.
- **Lens shading:** optional supplied gain-map interface; a map needs its own calibration provenance. Measurement of real lens shading is a later milestone and is disabled without a valid map.
- **White balance:** as-shot metadata gains as the starting point, manual relative gains, and gray-world estimation for a comparison. A crop-local estimate must be labeled as such; a full-scene estimate comes from native preparation and is recorded. Do not infer a true illuminant from a colored scene.
- **Demosaicing:** implement bilinear and Malvar-He-Cutler in the first release, citing the original paper and testing all supported CFA layouts and borders. The UI lets the owner inspect false color and detail at matched zoom.
- **Color matrix:** an explicit camera-linear to output-linear 3 by 3 transform, with multiplication convention, calibration illuminant/white adaptation assumptions, and source recorded. Derive it using a documented camera-specific path and verify a curated sample against the upstream reference pipeline. Do not silently treat a DNG XYZ matrix as camera-to-sRGB or fall back to identity for a color-accurate view. If metadata is inadequate, label the view uncalibrated and exclude color-accuracy claims.
- **Denoising:** identity, Gaussian, and bilateral filtering, with explicit radii and intensity-domain units. Offer RAW-plane filtering that separates the four CFA sites, and a linear-RGB placement for a controlled stage-order comparison. Activate one placement at a time in comparison presets. Baselines are deliberately small and explainable; no claim of state-of-the-art denoising.
- **Rendering:** documented exposure and tone controls; include a neutral baseline for controlled evaluation. Encode output using the piecewise sRGB transfer function, not an unexplained generic gamma exponent.
- **Sharpening:** bounded unsharp masking with explicit domain and parameters; evaluate halos and noise amplification.

Every stage has a concise explanation, parameter units, assumptions, a known failure mode, and a testable invariant. Keep the numerical core independent of CLI, plotting, notebook, and website code.

## Experiments and scientific claims

The first release must include four executed studies on real data. No result or improvement is assumed in advance.

| Study | Question and controls | Evidence to publish |
| --- | --- | --- |
| 01: shadow and color sensitivity | How do black-level offsets, white-balance gains, and early clipping change dark regions on real camera captures? Change one factor at a time from the recorded baseline. | Per-channel shadow statistics, clipping fractions, matched crops, and a clear distinction between a metadata baseline and known physical truth |
| 02: demosaicing trade-offs | How do bilinear and Malvar-He-Cutler differ on real edges, texture, and saturated colors with all later stages fixed? | Matched native-resolution crops, false-color/zipper observations, sample-preservation tests, cross-method difference maps, and timings. A different renderer is a comparison, not ground truth. |
| 03: noise versus detail | How do identity, Gaussian, and bilateral filtering change paired real noisy/reference images? Tune a small grid on designated scenes, freeze it, then evaluate held-out scenes. | Raw-domain PSNR for RAW-plane methods, defined rendered-domain scores, error maps, residual/noise summaries, detail crops, and per-scene results including regressions |
| 04: stage order and sharpening | What changes when denoising occurs before demosaicing versus in linear RGB, and how much sharpening exposes residual noise or halos? Hold the evaluation rendering and reference fixed. | A controlled ablation table, edge profiles, noise/detail crops, final-output comparison, per-stage timing, and an explanation of which conclusions are scene-dependent |

Requirements for each study:

- State the hypothesis, independent variable, controlled variables, input source, and expected failure mode before discussing outcomes.
- Use actual scene/capture identities as evaluation units. Record any random seed used for sampling but do not replace real noise with generated noise in the headline studies. Report per-scene values and summarize at scene level so many crops from one photograph do not masquerade as independent evidence.
- PSNR requires paired, registered images in the same explicitly named domain with an explicit data range and common evaluation crop. Perfect reconstruction is represented honestly without writing non-standard JSON infinity values.
- Do not report PSNR/SSIM as accuracy without a matched reference. On SIDD, call the score agreement with the named estimated reference. On unpaired camera captures, use justified region statistics, comparison crops, timing, and limited qualitative claims. A low-ISO image, camera JPEG, or LibRaw output is not automatically clean ground truth.
- For rendered paired comparisons, render the clean reference through a frozen color/tone pipeline with denoising and sharpening disabled. Apply each candidate only to the noisy input. Compare equivalent crops and explicitly name linear-RGB or encoded-sRGB metrics. Do not smooth the reference along with the candidate or change tone mapping to inflate a score. For RAW-plane denoising, evaluate before demosaicing and rendering as a separate measurement.
- Define the spatial sample support, patch/crop mask, data range, channel treatment, and SSIM window/constants before reporting a metric. Report improvements and regressions against an identity baseline using exactly the same evaluator.
- Do not claim Delta E or measured color accuracy without a defined reference, conversion, white point, and calibration protocol. These belong to a later color-calibration study.
- Do not call an arbitrary edge profile an ISO-compliant MTF measurement. Introduce slanted-edge MTF/SFR only with an appropriate target, sampling protocol, and implementation validation.
- Separate quality measurement from timing. Warm up, measure multiple repetitions with a monotonic high-resolution clock, report median/spread, image dimensions, thread settings, software versions, and machine context. Do not set unstable CI timing thresholds.
- Record negative and inconclusive results as useful findings.

## Learning progression

Each milestone includes short theory notes, an inspectable implementation, an experiment, questions the owner should answer in their own words, and a report or measured result.

| Milestone | What the owner learns | Portfolio evidence |
| --- | --- | --- |
| A: real RAW ingestion | Bayer sampling, active area, bit depth, black/white levels, exposure metadata, linear versus encoded values | Inspectable real RAW file and verified sample manifest |
| B: reconstruction and color | CFA phase, two demosaicers, white balance, camera matrices, transfer functions | Live stage inspection and matched algorithm comparisons |
| C: tuning and measurement | Ablations, noise/detail trade-offs, clipping, train/evaluation separation, fair metrics | Exportable settings and paired real-data evaluation |
| D: scientific interpretation | Reference imperfections, cross-scene failures, stage order, explaining negative results | Four reproducible case studies and the owner's written interpretations |
| E: C++ implementation | Strides, contiguous versus strided buffers, precision, memory use, benchmarking | C++ black-level/white-balance and bilinear stages compared against the Python reference |
| F: deeper ISP topics | Better demosaicing, raw-domain denoising, color/lens calibration, and 3A concepts | One substantial extension with a justified design choice |
| G: hardware and system integration | Optional V4L2/libcamera capture, metadata, sensor modes, exposure feedback, and throughput | A real capture experiment if suitable hardware and a supported OS are available |

The initial implementation provides A-D, including measured reports and prompts for the owner's own reflection. The owner completes the personal learning exercises as they use the lab; generated output is not presented as proof they have learned it. E-G are subsequent milestones, not first-release requirements. No Linux camera integration is implied by the current Windows environment. SIDD-CC burst/reference reproduction, HDR, temporal denoising, autofocus, and fixed-point/SIMD optimization can extend the project after the core is validated.

## What makes this defensible in an interview

The contribution is an instrumented, validated tuning and evaluation system, with decisions supported by measurements. Established ISP algorithms are cited and reimplemented for learning; novelty claims are not required.

The owner should build an evidence-backed narrative around:

- One ingestion bug or assumption they can diagnose, such as a shifted CFA phase, double black subtraction, wrong channel order, or confusing linear and encoded values.
- One algorithm comparison they can explain mathematically and visually, including where the preferred method loses.
- One tuning decision selected on development scenes and tested unchanged on held-out scenes.
- One quality/performance trade-off, measured at stated image sizes and hardware, with the boundary between browser crop timing and native full-frame timing made clear.
- One reproducible failure case and a concrete next experiment.

Each report includes a prediction prompt, exact configuration, actual result, interpretation draft, limitations, and an empty owner-reflection section. Include a short demo walkthrough and interview discussion prompts. Resume bullets may describe implemented capabilities and verified numbers only; do not invent gains, novelty, or personal observations. A future C++ port can strengthen an embedded-focused application but does not replace this reasoning.

Learning material should explain how to predict an image change before running it, then compare that prediction with the result. The owner should be able to trace one Bayer neighborhood through interpolation, explain why a color cast occurs, defend a metric, and reproduce an experiment without relying on the assistant.

## Repository and publishing design

Proposed layout (to be created after design approval):

```text
camera-isp-lab/
  src/isp_lab/          NumPy core, native input adapters, metrics, CLI
  web/                 tuning UI, module worker, static assets
  experiments/         versioned configurations
  tests/               small analytical fixtures and integration tests
  docs/                learning notes, reports, methods, roadmap, references
  notebooks/           optional guided examples using the package
  cpp/                 added with the C++ milestone
  data/                sample/split manifests and small permitted bundles
  .github/workflows/   numerical tests, browser checks, portable site build
  pyproject.toml
  README.md
  LICENSE
```

- README: a concise project explanation, a real measured result, setup commands, data acquisition/provenance, experiment reproduction, current limitations, and links to the live lab and reports once published.
- Portfolio navigation: Lab, Experiments, Pipeline, Learning Notes, Methods & Data, Roadmap, and About. Make the live demo directly accessible; each experiment links to its code, settings, evidence, and limitations.
- Report outline: Question -> Hypothesis -> Method -> Results -> Interpretation -> Limitations -> Reproduce -> Owner reflection. Facts generated from measurements are distinguished from draft interpretation. Owner reflections remain clearly marked prompts until the owner writes them.
- CI: install declared dependencies; run analytical tests and a small real-data integration fixture; verify native/worker agreement and core UI flows; build the portable static site. Native CI must not require multi-gigabyte dataset downloads. Validate Windows and Linux where feasible.
- Publishing: deploy the tested static site through Sites and push the main project to GitHub. Keep a documented GitHub Pages build option. Publish the repository and site as public, as requested. Verify the actual URLs. Do not publish the entire dataset or an unreviewed local RAW folder.
- Data: commit small original numerical fixtures, selected licensed real-RAW crops, compact metrics, and report assets with their notices. Ignore full downloaded RAW files, full intermediate arrays, environments, caches, and run directories. User-imported local images are never automatically uploaded.
- Dependencies: declare compatible versions and capture the exact run environment. Pin the CI environment sufficiently to reproduce published results without promising bitwise identical output across every platform.
- License recommendation: MIT for original code; record separate terms for any third-party assets and reference implementations. Cite algorithm sources and identify adaptations.
- Attribution: use real commit history and explain assistance transparently. Do not fabricate development dates, personal experiments, benchmark numbers, or resume claims.

Example portfolio experience:

```text
Camera ISP Lab
Tune a real camera pipeline and explain the result

[Open the live lab] [Read the experiments] [Source on GitHub]

Shadow color | Demosaicing | Real noise | Stage order
Each study: question, images, measurements, limitations, reproduce command

Learning notes -> what I tested, what I learned, what remains open
```

## Validation and acceptance criteria

The first release is complete when:

1. A public visitor can choose a real RAW sample, tune parameters, inspect stages, compare A/B, reset, and export/import settings without installing Python or creating an account. A documented native install can reproduce a bundled example and process a selected full RAW file.
2. Real camera files and SIDD pairs have actually been downloaded, decoded, inspected, and admitted to frozen manifests with licenses, input-state metadata, and scene-level splits. At least one real RAW bundle drives an automated end-to-end test.
3. All four Bayer patterns have analytical tests for layout, sampled-channel preservation, both demosaicers, and border handling. There are meaningful checks for input domains, double normalization, orientation/crop handling, stage bypass, finite outputs, and sRGB encoding.
4. A UI-exported configuration produces matching native and browser stage arrays for the same bundle, initially targeting absolute tolerance 1e-6 for normalized floating outputs and at most one display-code difference after 8-bit quantization. Any revised tolerance must be justified by measured error, not loosened to hide an algorithm mismatch.
5. UI checks cover the actual slider-to-worker-to-image update, stale-result protection, A/B capture, settings round-trip, sample switch, loading/error behavior, keyboard input, and readable layout. Record representative cold-start and warm-update timings; do not claim the latency target before measuring it.
6. The four real-data studies have been executed with per-scene results, frozen configurations, identity baselines, actual crops, timings, and honest limitations. No generated scene substitutes for them. Reports distinguish measured facts, interpretation drafts, and owner reflection prompts.
7. Internal links and published assets resolve; the site and report figures have been visually checked. The repository has meaningful commits, CI definitions, documented licensing/provenance, and no accidental raw datasets, private metadata, or environments.
8. The GitHub source and public demo are reachable at verified URLs. If an external permission, data-access problem, or authentication requirement prevents completion, report the exact missing deliverable and provide the tested local work; do not call the project published or complete.

The C++ milestone later adds explicit parity tolerances, tiny analytical fixtures, realistic image sizes, matched algorithms and boundary policies, and comparable benchmark conditions. Speed improvements must be measured, not inferred from the language choice.

## Decisions left to the builder

The builder may settle module names, detailed schema, visual styling, chart colors, exact sample/crop selection within the requirements, supported dependency ranges, numerically justified tolerances, and commit grouping. These choices must follow the data, interaction, scientific, and reproducibility contracts above. No additional approval is needed for routine reversible implementation details within the approved design.

The job focus can tune later milestones without blocking the initial lab. Hardware selection is deferred; acquiring real data is not deferred. GitHub authentication, destination availability, and author identity must be verified when concrete publication is attempted.

## Sources checked on 2026-12-25

- [raw.pixls.us catalog](https://raw.pixls.us/) and its live per-file catalog: actual file modes, licenses, links, and checksums. [Maintainer introduction](https://pixls.us/blog/2017/01/new-year-new-raw-samples-website/) explains its developer-testing purpose and mixed legacy licenses.
- [SIDD official page](https://abdokamel.github.io/sidd/index.html): real noisy/reference pairs, normalization state, metadata, and the project's license statement.
- [SIDD reference camera pipeline](https://github.com/AbdoKamel/simple-camera-pipeline): upstream rendering definitions and a comparison implementation; any adapted material must retain its license/attribution.
- [SIDD-CC project](https://mhdmohammadi.github.io/SIDD-CC/) and [dataset card](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC): the authors' findings about color bias, corrected reference preparation, signed RAW representation, and distinct splits. Their reported gains are not this project's results.
- [MIT-Adobe FiveK](https://data.csail.mit.edu/graphics/fivek/): alternative camera DNGs and expert aesthetic renditions with dataset-specific research licenses.
- [rawpy API](https://letmaik.github.io/rawpy/api/rawpy.RawPy.html): access to visible RAW arrays and camera metadata. Copy array views before closing their owning decoder.
- [Malvar, He, and Cutler, 2004](https://www.microsoft.com/en-us/research/publication/high-quality-linear-interpolation-for-demosaicing-of-bayer-patterned-color-images/): algorithm source for the second demosaicer. Published performance is not a promise for this dataset.
- [Pyodide worker documentation](https://pyodide.org/en/stable/usage/webworker.html) and [package loading](https://pyodide.org/en/stable/usage/loading-packages.html): supported browser worker and NumPy loading route. Pin and test a concrete runtime version during implementation.

## Next action

Review this revised design for material gaps and obtain approval of the real-RAW interactive lab. Then write the implementation plan, prepare and inspect the real data, implement the shared pipeline and tuning workspace, run the studies, validate, commit, and publish within the owner's requested scope. Do not present this design or source research as completion of the working project.
