# XTRACT protocols and atlas (source of tracts-xtract_*)

Copied from FSL 6.0.7.2 (`$FSLDIR/data/`). Licence: none of their own; distributed with FSL
(non-commercial FSL licence), see `licenses/tracts/xtract.md`.

- `protocols/`: the XTRACT HCP tractography protocols (Warrington 2020), one folder per tract
  (`seed`, `target` or `target1`/`target2`, `exclude`, and for some `stop`, `invert`,
  `wayorder`), plus `structureList`. MNI152NLin6Asym, 1 mm. From
  `$FSLDIR/data/xtract_data/Human/` (conda package fsl-xtract_data 2.0.1). Hashes in
  `../SHA256SUMS`. `build_tracts.py` tracks each tract with them on the Lv 2022 FOD template
  (`../lv2022`). MRtrix3 3.0.4 has no ordered inclusion regions, so `wayorder` (AF_L/R: reach
  target1 before target2) is not applied.
- `xtract-tract-atlases-prob-1mm.nii.gz`: the XTRACT HCP probability atlases (42 volumes, in
  `XTRACT.xml` order), used to keep tracking near each tract. From `$FSLDIR/data/atlases/XTRACT/`
  (fsl-data_atlases_xtract 1.1.0), byte-identical to
  https://github.com/SPMIC-UoN/XTRACT_atlases/tree/master/fsleyes_atlases (commit 2b6dd67).
- `XTRACT.xml`: the atlas labels from the same place, giving the tract of each volume of the
  probability atlas (the order of `XTRACT` in `build_tracts.py`).

v1's xtract tracts were HCP1065 streamlines cut to `xtract-tract-atlases-maxprob5-1mm.nii.gz`
(from the same place) after warping it to MNI152NLin2009cAsym by hand; that file is kept at the
`v1` tag.

```
f9f0115eca5d939d29417b670802d9396cc62f83f8cdf3cfd5b96ecd574a65f4  XTRACT.xml
```
