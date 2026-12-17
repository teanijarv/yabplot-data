# Changelog

Each yabplot version downloads from the release its registry points to. Data given as a list
or array follows the region order, so order and count changes are under **Breaking**.

## v2 (2026-12-17, for yabplot 0.7.0)

### Breaking
- `aal3`, `aal3_nocer`: `Thal_Re_L` and `Thal_Re_R` added after `Thal_IL_R` (80 and 54
  regions, v1: 78 and 52).
- `tian2020_s1`: in Tian's own order (NAc before GP), so positions 5/6 and 13/14 swap. Arrays
  of the old order don't raise an error; use names.
- `xtract_tiny`, `_small`, `_medium`: all 42 tracts (v1: 37, 40, 40).

### New
- Cortical: `glasser`, `destrieux`, `dkt`.
- Subcortical: `tian2020_s2`, `_s3`, `_s4`, `cit168`, `diedrichsen2009`, `aan`.
- Tracts: `bundleseg_tiny`, `_small`, `_medium`, `_large` (70 bundles, TractSeg names such as
  `AF_left` and `CC_1`).
- Brain meshes: `*_cb` versions (`pial_cb`, `midthickness_cb`, ...) with the cerebellum and
  brainstem.

### Changed
- Subcortical atlases are meshed anew: smooth, keeping their volume, and the parts of one
  structure (e.g. thalamic nuclei, cerebellar lobules) share their walls.
- `aseg`, `aal3`, `aal3_nocer`, `brainnetome_sc`: smoothed more; `brainnetome_sc` is meshed
  from a cleaned label volume.
- `musus100`, `musus100_dbn`: 19 stray `R-VP` voxels in the pons removed.
- Tracts are in MNI152NLin6Asym (v1: ICBM 2009a).
- `hcp1065_*`: every 2nd point kept (a point about every 1 mm).
- `xtract_*`: tracked anew on the Lv 2022 template, 100/250/500/1000 streamlines per tract.
  Licence: FSL non-commercial (v1: CC BY-SA 4.0).

## v1 (2026-12-13)
- The files of yabplot 0.6, copied from OSF unchanged.
