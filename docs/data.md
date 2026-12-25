# Data provenance and input domains

The lab uses real camera captures. Synthetic arrays appear only in numerical tests.

## Curated camera files

| Source ID | Camera | Subject | Use |
|---|---|---|---|
| raw.pixls.us 131 | Canon EOS 7D | Warm indoor still life | Black offset and color sensitivity |
| 830 | Pentax K-x | Woven fabric | High-ISO texture |
| 880 | Panasonic DMC-GF1 | Printed color target | Reconstruction and saturated edges |
| 1035 | Canon EOS 550D | Butterfly and petals | Fine natural detail |
| 1325 | Nikon D90 | Spring branches | Fine edges and bright sky |
| 2249 | Nikon D700 | Board game shelf | Lettering, dark regions and color |

Each source was individually labeled CC0 in the [raw.pixls.us catalog](https://raw.pixls.us/). The manifest pins original-file SHA-256 values. Native rawpy decoding extracts the visible mosaic, actual CFA phase, as-shot white balance, per-site black/white levels, and a color matrix. The public crop has 544×544 native sensor samples: 512×512 visible evaluation pixels plus a 16-pixel halo. Bayer samples are never resized or demosaiced and remosaiced. Metadata omits GPS, serial numbers, and other unnecessary identifiers.

The overview is a separately labeled LibRaw rendering with a crop rectangle. The interactive experiment image is recomputed from the original numerical mosaic by this project's own NumPy code.

## Paired reference data

The original SIDD download server timed out during acquisition. The maintained [SIDD-CC release](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC) provides signed normalized Bayer arrays and corrected burst reference estimates. Our pinned revision is `5eb2ab6375d7f99f36b59bb5aacb46af18409412`.

Twelve instances span physical scenes 001–004 and Google Pixel, iPhone 7, and Nexus 6 cameras. Scenes 001/002 are for tuning; scenes 003/004 are reserved for evaluation. All variants of a physical scene stay together. Every pair is an unchanged central crop of the corresponding source matrices. Exact byte-range checks and checksums avoid downloading the entire 23 GB modality. Crop bytes and metadata are committed, so reproducing studies requires no dataset download.

The reference is estimated from a burst, not perfectly known radiance. This project does not reproduce the authors' full burst-estimation procedure or claim their color-bias discovery. It also does not claim a full SIDD/SIDD-CC benchmark score.

## Never mix these domains

| Domain | Stored values | First stage |
|---|---|---|
| `sensor_dn` | Decoded camera digital numbers | Subtract each CFA site's black level and divide by white minus black |
| `normalized_bayer` | Preprocessed normalized mosaic | Bypass camera DN normalization |
| `normalized_unclipped_bayer` | Preprocessed signed normalized mosaic | Bypass normalization and retain negative values |

SIDD-CC metadata still reports the original DN black/white levels. We store them as `source_black_level` and `source_white_level`, so they cannot accidentally be applied to the normalized values again.

## Reacquire originals

```powershell
python scripts/acquire_data.py
python scripts/prepare_camera_samples.py
python scripts/acquire_sidd.py
```

Already prepared bundles are left intact. To independently compare regenerated bundles, work in a separate checkout. The camera downloads total approximately 105 MB; the bounded SIDD-CC strips total approximately 160 MB. Each bundle has SHA-256 checks on its exact little-endian payload.

Dataset credits: Abdelhamed, Lin & Brown (SIDD, CVPR 2018); Mohammadi et al. (SIDD-CC, 2026). SIDD-CC uses SIDD terms of use; the original project states MIT licensing. The upstream notice is retained in the repository. See [full third-party notices on GitHub](https://github.com/SungbeenJun/camera-isp-lab/blob/main/THIRD_PARTY.md).
