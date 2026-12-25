# Camera ISP Lab

An interactive, reproducible camera image signal processing laboratory by Sungbeen Jun. Real Bayer RAW captures drive the demo and studies; small analytical arrays are used only for tests.

**[Live workbench](https://sungbeen-camera-isp-lab.junsb090.chatgpt.site)** · [Methods](docs/methods.md) · [Learning path](docs/learning.md) · [Data provenance](docs/data.md) · [Interview walkthrough](docs/interview.md)

**Practice an engineering review:** the [guided tuning assignment](https://sungbeen-camera-isp-lab.junsb090.chatgpt.site/docs/tuning-walkthrough) takes you from a simulated product brief through calibration decisions, real RAW trials, parameter selection, validation failures and a release decision. It includes exact workbench presets, revealable results and a [blank tuning record](reports/tuning-record-template.txt). Read the [walkthrough source](docs/tuning-walkthrough.md) in this repository. The measurements are real; the acceptance gates are explicitly retrospective teaching examples.

**Start with a diagnosis:** the [worked black-level lesson](docs/learning.md#black-level) explains why a 0.002 residual error changes weak and strong signals by very different percentages, how it can become a color problem, and what distinguishes it from exposure or white-balance gain. Reproduce its measured figure with `python scripts/black_level_case.py`.

![Denoising a real smartphone RAW crop](reports/03-denoise.png)

## What you can do

- Tune black residual, white balance, exposure, demosaicing, denoising, stage order, tone compression and sharpening on actual RAW samples.
- Inspect intermediate stages, signed pixel values, histograms, clipping and timings; compare held A versus current B with linked zoom.
- Export PNGs and JSON settings, import them again, and use the same settings in Python.
- Reproduce four studies using six camera captures and twelve paired SIDD-CC instances across four physical scenes and three phone models.
- Decode a local Bayer camera file and process a full frame using bounded-memory tiles with context.

The **same NumPy implementation** runs natively and in a Pyodide module worker. The browser does not substitute CSS filters or pre-rendered slider states. It needs an initial network download of Python/NumPy; processing then stays in the browser.

## Quick start

Python 3.12+; tested on Windows with Python 3.12.4. PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e '.[test]'
python -m pytest -q
python -m isp_lab.cli run data/samples/pixls-2249 --output runs/first
```

The run writes `output.png`, `config.json`, `metrics.json` and `provenance.json`. Existing output directories are refused. On macOS/Linux activate with `source .venv/bin/activate`.

```powershell
# Use settings saved from the web workbench.
python -m isp_lab.cli run data/samples/siddcc-0019 --config my-settings.json --output runs/tuned

# Process your own supported Bayer RAW file, in native sensor orientation.
python -m isp_lab.cli run photo.NEF --output runs/full-frame

# Decode a specific lossless crop: y, x, height, width.
python -m isp_lab.cli prepare photo.DNG --crop 100 200 544 544 --output data/local-example

# Reproduce studies and build the website.
python scripts/run_studies.py
python scripts/build_tuning_walkthrough.py  # Derive the assignment from the recorded study.
python scripts/build_site.py
python -m http.server 8765 --directory dist
```

Open `http://localhost:8765`. JavaScript state tests require Node 20+: `node --test tests/web-state.test.mjs`. No Node dependencies or frontend build framework are required.

## Four experiments

| Study | Evidence |
|---|---|
| [01 · Shadow and color sensitivity](docs/experiments/01-shadow.md) | Fixed shadow masks, black offset and WB perturbations on six cameras |
| [02 · Demosaicing trade-offs](docs/experiments/02-demosaic.md) | Bilinear/MHC crops, differences and timings; no fake ground truth |
| [03 · Noise versus detail](docs/experiments/03-denoise.md) | Frozen tuning grid, two held-out scenes, RAW PSNR and rendered PSNR/SSIM |
| [04 · Order and sharpening](docs/experiments/04-order.md) | Fixed-reference ablations and linear signal profiles |

Results are initial builder-generated measurements, with reflection prompts for the owner. They are not a claim that the owner has completed the learning exercises. Full per-instance evidence is in [results.json](reports/results.json).

## Design decisions

`sensor_dn` and already normalized research arrays are explicit different domains. The core retains signed linear values until display. Crop origins update CFA phase. Every curated payload has a checksum and explicit white-balance gains. Evaluation regions must fit the actual array and preserve Bayer phase. Worker request IDs prevent old settings from overwriting a newer request; independent selection IDs keep sample metadata current during slider changes. Full-frame tiles and public crops include a 16-pixel halo.

The original SIDD server was unavailable during acquisition; the project uses the authors' maintained **SIDD-CC** release with corrected estimated references and signed normalized values. It is explicitly versioned and uses a custom scene split of the upstream training pool. This is not an official benchmark score.

## Limits

This is a learning and analysis reference, not a production ISP or a calibrated camera profile. It supports four standard Bayer patterns, uses an approximate fixed-illuminant color transform, and preserves native sensor orientation. It does not implement X-Trans, quad Bayer, defect correction, lens shading, HDR, temporal processing, or embedded fixed-point/SIMD execution. The tiny held-out set cannot support broad generalization. See [methods](docs/methods.md) for filter units, metric domains, boundary behavior and missing evidence.

Code: [MIT](LICENSE). Camera crops: individually verified CC0. SIDD-CC: SIDD terms of use with upstream MIT notice and required attribution. See [THIRD_PARTY.md](THIRD_PARTY.md). Full originals, environments and run directories are ignored; bundled crops make the experiments self-contained.
