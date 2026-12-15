# BundleSeg population-average atlas, TractSeg definitions (Rheault 2024)

Source: `atlas.zip` of "Population average atlas for RecobundlesX (BundleSeg) - TractSeg
Definitions", version 1.0, https://zenodo.org/records/12806268
(doi:10.5281/zenodo.12806268): 70 bundles in MNI152NLin2009cSym space. yabplot-data keeps a
fixed random subset of each bundle's streamlines and moves the points to MNI152NLin6Asym
(FSL's MNI152) with an ANTs SyN registration of the atlas's template (`mni_masked.nii.gz`) to
FSL's `MNI152_T1_1mm_brain`.

TractSeg defines 72 bundles; the source atlas has 70 of them. It has no `CA` (anterior
commissure) and no whole corpus callosum `CC`, which is `CC_1` to `CC_7` together (to plot
one value for the whole CC, give it to `CC_1` to `CC_7`). In the source, every
right-hemisphere bundle is the exact mirror of its left one, so left-right differences in
their shape carry no meaning.

These files are licensed under the Creative Commons Attribution 4.0 International License,
https://creativecommons.org/licenses/by/4.0/, the licence of the source record. Changes made:
streamlines subsampled, points moved to MNI152NLin6Asym.

Cite:
- St-Onge, E., Schilling, K., Rheault, F. BundleSeg: A versatile, reliable and reproducible
  approach to white matter bundle segmentation. arXiv:2308.10958 (2023).
  https://arxiv.org/abs/2308.10958
- Rheault, F. Population average atlas for RecobundlesX (BundleSeg) - TractSeg Definitions,
  version 1.0. Zenodo (2024). https://doi.org/10.5281/zenodo.12806268
- Wasserthal, J., Neher, P., Maier-Hein, K.H. TractSeg - Fast and accurate white matter tract
  segmentation. NeuroImage 183, 239-253 (2018). https://doi.org/10.1016/j.neuroimage.2018.07.070
