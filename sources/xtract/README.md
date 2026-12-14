# XTRACT tract atlas (masks for tracts-xtract_*)

- `xtract-tract-atlases-maxprob5-1mm.nii.gz`, `XTRACT.xml`: XTRACT HCP probabilistic tract
  atlases (Warrington 2020), max-probability labels (1-42 = `XTRACT.xml` index + 1),
  MNI152NLin6Asym (FSL MNI152) 1 mm. Copied from FSL 6.0.7.2
  (`$FSLDIR/data/atlases/`, conda package fsl-data_atlases_xtract 1.1.0). Byte-identical to
  https://github.com/SPMIC-UoN/XTRACT_atlases/tree/master/fsleyes_atlases (commit 2b6dd67).
  Licence: none of its own; distributed with FSL (non-commercial FSL licence), see
  `licenses/tracts/xtract.md`.

  ```
  9f6c7f1bd65a2d21889efac1822281b86d4680e286d4213da94b2e6d6448a9c2  xtract-tract-atlases-maxprob5-1mm.nii.gz
  f9f0115eca5d939d29417b670802d9396cc62f83f8cdf3cfd5b96ecd574a65f4  XTRACT.xml
  ```

- Not stored here (205 MB): the TemplateFlow transform used to move the labels into
  MNI152NLin2009cAsym, the space of HCP1065. Put it in `files/` (git-ignored), or point
  `scripts/build_tracts.py` at it with `--xfm FILE` or `XTRACT_XFM=FILE`. Reading it needs
  `h5py`.

  - File: `tpl-MNI152NLin2009cAsym_from-MNI152NLin6Asym_mode-image_xfm.h5`, 204,735,104 bytes
  - URL: https://templateflow.s3.amazonaws.com/tpl-MNI152NLin2009cAsym/tpl-MNI152NLin2009cAsym_from-MNI152NLin6Asym_mode-image_xfm.h5
  - sha256: `2e3869a07b96aec406e0419ca2e434afc54882d37cc212b933b139d1b63a4dfe`
    (md5 `1f9b29f2d5cb898cc97243fe92ee9304`, the S3 ETag on 2026-12-14)

v1 used `xtract_warped.nii.gz`, a warp of the same labels made by hand; that file and the
record of how it was made are lost. Its masks were on a 1 mm RAS grid like the TemplateFlow
2009c grid, and agree with this warp for about 94% of the voxels the v1 tracts pass through,
so a rebuild gives similar but not identical xtract tracts.
