# Brainnetome atlas (source of subcortical-brainnetome_sc and cortical-brainnetome)

Not stored here: its terms don't allow redistribution, so we link to it. From
https://atlas.brainnetome.org/download.html, download these two files into `files/`
(git-ignored) and check them:

- `BN_Atlas_246_1mm.nii.gz`: used for subcortical-brainnetome_sc (labels 211-246)
- `BN_Atlas_for_FSL.zip`: its `Brainnetome/BNA-maxprob-thr0-1mm.nii.gz` is used for
  cortical-brainnetome (labels 1-210, projected to fs_LR 32k); the builder reads it from
  the zip

```
cd sources/brainnetome/files
shasum -a 256 -c ../SHA256SUMS
```

The two volumes are not the same: they differ at region borders (thousands of voxels).
Each is the one its v1 zip was made from, and both zips rebuild identically.
`BN_Atlas_freesurfer.zip` from the same page has the authors' own fs_LR 32k labels,
which are not used yet.

- Atlas: Brainnetome Atlas, 246 regions (Fan et al. 2016, Cereb Cortex 26:3508-3526,
  https://doi.org/10.1093/cercor/bhw157), 1 mm MNI152
- Terms (download page): "Our center is willing to make this information available to
  researchers, scientists and others at colleges, universities, not-for-profit foundations
  and other similar institutions free of charge, subject to proper attribution and an
  agreement to share alike, for use for non-commercial purposes."
