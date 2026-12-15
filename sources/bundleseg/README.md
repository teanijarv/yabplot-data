# BundleSeg population-average atlas, TractSeg definitions (source of tracts-bundleseg_*)

Not stored here: `atlas.zip` is 187 MB. Download the files below from Zenodo into `files/`
(git-ignored) and unzip `atlas.zip` into `files/extracted/`.

- Record: "Population average atlas for RecobundlesX (BundleSeg) - TractSeg Definitions",
  version 1.0, 2024-07-24, Francois Rheault. https://zenodo.org/records/12806268
  (doi:10.5281/zenodo.12806268)
- Licence: CC BY 4.0 (Zenodo record licence).
- Content: `atlas/pop_average/*.trk`, 70 bundles, 613,712 streamlines in total (FX_left/right
  have 92 each, MCP 49,996). Streamlines are compressed (about 28 points each).
- Space: MNI152NLin2009cSym. `mni_masked.nii.gz` is the TemplateFlow
  `tpl-MNI152NLin2009cSym_res-1_T1w` (correlation 1.000, same 193 x 229 x 193 grid). Every
  right-hemisphere bundle is the exact mirror (x -> -x) of its left counterpart.
- Also in the zip: `centroids*/` (not used), `config.zip` (bundle thresholds for scilpy).
- TractSeg defines 72 bundles. The atlas has no `CA` (anterior commissure) and no whole `CC`,
  although its README table lists them. We don't make `CC` from CC_1-7 on purpose: yabplot
  draws tracts without a value in grey, so a value for CC alone would disappear under grey
  CC_1-7. A whole-CC value is plotted by giving it to CC_1-7.
- Cite: St-Onge, E., Schilling, K., Rheault, F. BundleSeg: A versatile, reliable and
  reproducible approach to white matter bundle segmentation. arXiv:2308.10958 (2023).
  Bundle definitions: Wasserthal, J., Neher, P., Maier-Hein, K.H. TractSeg - Fast and accurate
  white matter tract segmentation. NeuroImage 183, 239-253 (2018).

sha256 (files as downloaded from Zenodo; md5s match the record):

```
1d57e33328f2e3de233d101afcf75535b3d5ca29ab28f971b422f2270b7e51c7  atlas.zip
50d106d712df86c06993b302f59e5d99b1506812d4bbc5caea3bc5509c819b22  config.zip
68852fa7d12ed53d32f9fe349aecbca4849f591330dabc5d22c4deabcb5def99  README.md
```

Transform to MNI152NLin6Asym (FSL MNI152), made from `extracted/mni_masked.nii.gz` with
`python scripts/build_tracts.py --register bundleseg` (ANTs 2.5.4 `antsRegistrationSyN.sh -t s`,
fixed: FSL's `MNI152_T1_1mm_brain`). It lands in `files/reg/`. A rerun gives a slightly different
transform, so the release's bundleseg tracts were built from these:

```
7c16402285ee50e27bfca32e0c1971e879ba8723371a88194b498e63cfb66f0c  reg/sym2mni_0GenericAffine.mat
42c7aa7b90c58537bd771735a923f1e4155adcb532dab8f8b63a18ff85f697c8  reg/sym2mni_1InverseWarp.nii.gz
7e5f574eb5d680e55f6d9973436e52abe68fe720a5d8f7a4d903b1071dc88d47  reg/sym2mni_1Warp.nii.gz
```
