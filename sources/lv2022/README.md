# Lv 2022 tissue-unbiased FOD template (source of tracts-xtract_*)

Not stored here: `FOD.mif` is 1.28 GB. Download the files below from OSF into `files/`
(git-ignored).

- Template: Lv, J., Zeng, R., Ho, M.P., D'Souza, A., Calamante, F. Building a tissue-unbiased
  brain template of fiber orientation distribution and tractography with multimodal
  registration. Magn Reson Med (2022). https://doi.org/10.1002/mrm.29496
- Data: 50 HCP young adults (WU-Minn HCP, minimally preprocessed), multi-shell multi-tissue
  CSD, white-matter FODs, lmax 8 (45 SH coefficients), 1 mm, 181 x 217 x 181.
- Space: the template's own unbiased space (built with antsMultivariateTemplateConstruction from
  the subjects' native ACPC data), not MNI. Code:
  https://github.com/Jinglei-Lv/Tissue_Unbiased_FOD_Tractogram_Template
- Project: https://osf.io/n4kgf/ (folder `1mm iso template/`), downloaded 2026-12-14
- Licence: CC0 1.0 Universal (OSF project licence). Built from HCP data, so the WU-Minn HCP
  Open Access Data Use Terms and acknowledgment apply.

sha256 (files as downloaded from OSF):

```
fdbb57ea724cffcc66d6e5f675cf32a3fc0ecf5297bfbd37bbdb80ef132d5fcc  FOD.mif
d3e682f655aed4c40b5f3066d04437649ea617827345dddc49fd3567fa73acf8  T1w.nii.gz
c53a19d488c43e26f65359696744096be51f824b002c70b404a44dc37a7b42bb  T2w.nii.gz
cf52af9020a4e6b742181b0065117233dac07141abd594ee0b8819a14b3d72e4  FA.nii.gz
ae7a5169dd7028b08115db9919f28a31e93eae3810e7489210ea751f72fd9fa0  MD.nii.gz
```

Not used: `Tracks_90k.tck` (175 MB, iFOD2 + ACT whole-brain tractogram) and the wiki image.

Transform to MNI152NLin6Asym (FSL MNI152), made from `T1w.nii.gz` and `FA.nii.gz` with
`python scripts/build_tracts.py --register lv2022` (ANTs 2.5.4 `antsRegistrationSyN.sh -t s`,
fixed: FSL's `MNI152_T1_1mm_brain` and `FMRIB58_FA_1mm`). It lands in `files/reg/`. A rerun gives
a slightly different transform, so the release's xtract tracts were built from these:

```
33bde1deeaa128cd9686dce33424a992da7dcbb2f946f7dc21442eff2c41cb48  reg/lv2mni_0GenericAffine.mat
7b492376aa4d26ca311173270cee6e63898f7d9e9f26a1ad86f34dfdc7fd58c1  reg/lv2mni_1InverseWarp.nii.gz
817c63b29005288d3fed9c677bf3bc979c257e57bbc9310ca82b5dd52ea714b8  reg/lv2mni_1Warp.nii.gz
```
