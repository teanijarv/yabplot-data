# Changelog

What changes for users between releases of this repository. A release never changes the
files of an earlier one (the one exception is in v1), and each yabplot version downloads
from the release its registry points to.

Data keyed by name (dict, Series, DataFrame) keeps working unless a name changes. Data given
as a list or array follows the region order, so changes to the order or the number of regions
are listed under **Breaking**.

## v2 (2026-12-16, for yabplot 0.7.0)

### Breaking
- `aal3`, `aal3_nocer`: `Thal_Re_L` and `Thal_Re_R` are added in their place in the source
  (after `Thal_IL_R`), giving 80 and 54 regions (v1: 78 and 52). Arrays of the old length
  raise an error.
- `tian2020_s1`: now in Tian's own region order (NAc before GP, as in S2-S4), so positions
  5/6 and 13/14 swap compared with v1. **Arrays of the right length don't raise an error**:
  in v1 order, the values of these four regions land on the wrong regions. Use names.
- `xtract_tiny`, `xtract_small`, `xtract_medium`: now have all 42 tracts (v1: 37, 40, 40).
  Arrays of the old length raise an error. Per-point values made for v1's streamlines don't
  fit the new ones.

### New
- Cortical: `glasser`, `destrieux`, `dkt` (FreeSurfer's `aparc.DKTatlas`, 31 regions per
  hemisphere, names as in `aparc`).
- Subcortical: `tian2020_s2`, `tian2020_s3`, `tian2020_s4`, `cit168`, `diedrichsen2009`,
  `aan`.
- Tracts: `bundleseg_tiny`, `_small`, `_medium`, `_large`: 70 bundles of the BundleSeg atlas
  with TractSeg's bundle definitions (CC BY 4.0). Names follow TractSeg (`AF_left`, `CG_left`,
  `CC_1`), not the `_L`/`_R` of xtract and hcp1065. The source has no `CA` and no whole `CC`
  (for one CC value, give it to `CC_1`-`CC_7`).
- Brain meshes: `inflated_cb`, `midthickness_cb`, `pial_cb`, `swm_cb`, `very_inflated_cb`,
  `white_cb`: the same cortex plus the cerebellum and brainstem, in the same space
  (MNI152NLin6Asym), for display. The cerebellum is FreeSurfer's aseg cerebellum together
  with the `diedrichsen2009` lobules; the brainstem is aseg's with the midbrain added. `pial`,
  `midthickness`, `white` and `swm` share one version, whose top reaches halfway towards the
  cortex and which has grooves between the lobules. The inflated ones are rounder and moved
  down to clear the inflated cortex. The meshes without `_cb` are unchanged.

### Changed
- Every subcortical atlas is meshed anew (each region's mask blurred and meshed at the level
  that keeps its volume), so regions are smooth, don't shrink, and voxels touching only
  diagonally no longer become separate dots.
- Regions that are parts of one structure are meshed together, so neighbours share their walls
  exactly instead of overlapping or leaving gaps: the thalamic nuclei (`musus100*`, `aal3*`,
  `brainnetome_sc`, Tian), the parts of the globus pallidus and substantia nigra (`musus100*`,
  `cit168`, `aal3*`), the cerebellar lobules (`diedrichsen2009`, `aal3`), and the parts of each
  Tian and Brainnetome structure. With yabplot 0.7.0 these get one outline around the
  structure and a line between its regions. Volumes stay within a few percent of the voxels;
  a region's mesh is open where three regions meet. Zips are up to 2.5 times larger than in v1.
- `aseg`, `aal3`, `aal3_nocer`, `brainnetome_sc`: smoothed more (blur of 2 voxels instead of
  1), because these labels come from a single brain or a maximum-probability map and their
  regions carried lumps and ridges of a few mm. The wider blur is used only where a region is
  thick, so thin tails and ends (e.g. the caudate tail) keep their length. Regions cover a
  few percent fewer of their own voxels at the edges.
- `musus100`, `musus100_dbn`: 19 stray `R-VP` voxels in the pons are removed (a labelling
  error in the source).
- `brainnetome_sc`: meshed from a cleaned copy of its label volume (a majority filter, then
  pieces under 5% of a region removed), which removes thin wisps and specks. Most regions
  change by 0-5% in volume. `rTtha_L` also loses a film one voxel thick behind its body,
  which showed as a loose dot.
- All tracts are now in MNI152NLin6Asym, the space of the brain meshes (v1: ICBM 2009a).
- `hcp1065_*`: the same streamlines and names, moved from ICBM 2009a (by about 2 mm), with
  every 2nd point kept (a point about every 1 mm instead of 0.5 mm, like `xtract_*`). Plots
  draw about twice as fast with less memory and look the same; the lines move by 0.1 mm
  typically, at most about 1 mm. Values projected onto the tracts are sampled at half as
  many points.
- `xtract_*`: tracked anew from the XTRACT protocols on the Lv 2022 population FOD template
  (v1: HCP1065 streamlines cut to the XTRACT atlas), with a fixed number of streamlines per
  tract: 100, 250, 500, 1000 for tiny to large. Licence: CC0 template + FSL non-commercial
  (v1: CC BY-SA 4.0 from HCP1065).

## v1 (2026-12-13, files replaced 2026-12-16)
- All 30 files of yabplot 0.6, copied from OSF unchanged (same sha256 as yabplot 0.6's
  registry). yabplot 0.6 and earlier still download from OSF.
- The one exception to "never change a published file": until 2026-12-16, v1 held 8
  subcortical atlases rebuilt with volume-keeping smoothing (`aal3`, `aal3_nocer`, `aseg`,
  `brainnetome_sc`, `musus100`, `musus100_dbn`, `musus100_tha`, `tian2020_s1`). They were
  replaced with the OSF originals so that v1 is an exact copy of OSF and every re-meshed atlas
  first appears in v2. No released yabplot version downloaded from v1, and region names and
  order are the same in both.
