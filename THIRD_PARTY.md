# Third-party data and methods

The MIT license for this repository's code does not relabel third-party data.

## Camera RAW crops

The six raw.pixls.us entries 131, 830, 880, 1035, 1325 and 2249 were individually marked CC0 in the [source catalog](https://raw.pixls.us/) on 2026-12-25. The original catalog SHA-256 values and direct URLs are in [the manifest](data/manifest.json). Each bundle records its source and checksum. Full camera files are not committed. The anonymous catalog contributor is credited when an author name is unavailable.

License: [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). Crops are unchanged numerical sensor samples. Preview images are derived renderings. Overviews use LibRaw only for context and include a crop rectangle.

## SIDD-CC paired crops

Source: [MhdMohammadi/SIDD-CC](https://huggingface.co/datasets/MhdMohammadi/SIDD-CC), pinned revision `5eb2ab6375d7f99f36b59bb5aacb46af18409412`.

The publisher specifies SIDD terms of use and requests citation of both works below. The [original SIDD page](https://abdokamel.github.io/sidd/index.html#license) states MIT licensing for the dataset and associated repositories. The upstream [MIT notice](third_party/SIDD-LICENSE.txt) is preserved from the [original camera-pipeline repository](https://github.com/AbdoKamel/simple-camera-pipeline/blob/master/LICENSE). This repository redistributes small lossless crops with attribution, not full original archives.

- Abdelrahman Abdelhamed, Stephen Lin, Michael S. Brown. *A High-Quality Denoising Dataset for Smartphone Cameras.* CVPR, 2018.
- Mohammad Mohammadi, Sina Honari, Stavros Tsogkas, Tristan Aumentado-Armstrong, Michael S. Brown, Iqbal Mohomed, Konstantinos G. Derpanis, Alex Levinshtein, Igor Gilitschenski. *Why Low-Light Cameras Go Color Blind: Removing Color Bias in Raw Denoising.* arXiv:2607.11090, 2026. [Project](https://mhdmohammadi.github.io/SIDD-CC/).

The signed, already normalized arrays and corrected reference estimates are **SIDD-CC**, not the original clipped SIDD arrays. All twelve instances come from the upstream training pool and are separated here by physical scene into our own tuning and evaluation groups. This is not an official benchmark submission. The findings about original SIDD reference color bias belong to the cited authors, not this project.

## Algorithms and runtime

- Henrique S. Malvar, Li-wei He, Ross Cutler. *High-quality linear interpolation for demosaicing of Bayer-patterned color images.* ICASSP, 2004. [Microsoft Research](https://www.microsoft.com/en-us/research/publication/high-quality-linear-interpolation-for-demosaicing-of-bayer-patterned-color-images/). The NumPy implementation is written here from the published kernels.
- Zhou Wang et al. *Image quality assessment: from error visibility to structural similarity.* IEEE TIP, 2004. [Author's SSIM page](https://ece.uwaterloo.ca/~z70wang/research/ssim/). Explicit 11×11 Gaussian implementation with documented constants and population covariance.
- [rawpy](https://github.com/letmaik/rawpy) (MIT) and [LibRaw](https://www.libraw.org/) (LGPL/CDDL) decode camera files locally. LibRaw is not the pipeline implementation. Color matrices provided by the decoder are used with a documented fixed-illuminant approximation.
- [NumPy](https://numpy.org/) (BSD) and [Pyodide](https://pyodide.org/) (MPL-2.0): the public site loads Pyodide **314.0.8** and its NumPy package from jsDelivr. Native and browser arithmetic are checked on actual bundled camera data.
- Python dependencies are separately licensed by their maintainers. No third-party program source is copied into the repository beyond the required license notice. Web fonts are DM Sans and IBM Plex Mono, served by Google Fonts under the SIL Open Font License; system fallbacks work without them.
