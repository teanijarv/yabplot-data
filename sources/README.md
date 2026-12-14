# Sources

The original files every published resource is built from, by category, so each zip can be
traced and rebuilt. Licences are in `../licenses/<category>/<resource>.md`, which the build
scripts copy into each zip as `LICENSE.md`. `SHA256SUMS` lists every file here.

| Folder | Files | Original download |
|---|---|---|
| `aparc` | `aparc_conte69.csv` (LUT: `luts/cortical/aparc.txt`, hand-made) | https://github.com/MICA-MNI/ENIGMA (enigmatoolbox/datasets/parcellations), commit b08974b |
| `schaefer` | `schaefer_{100,200,300,400,1000}_conte69.csv`, `Schaefer2018_*Parcels_7Networks_order.txt` | https://github.com/MICA-MNI/BrainSpace (brainspace/datasets/parcellations, 0.1.16); https://github.com/ThomasYeoLab/CBIG (Schaefer2018_LocalGlobal/Parcellations/MNI/freeview_lut), commit 634f676 |
| `glasser` | `mmp_1.0.npz`, `fMRI_vertex_info_32k.npz` | https://github.com/rmldj/hcp-utils (HCP-MMP1.0, HCP Data Use Terms) |
| `destrieux` | `?h.aparc.a2009s.annot`, `?h.sphere` (FreeSurfer 7.4.1 fsaverage), `tpl-fsLR_space-fsaverage_den-32k_hemi-?_sphere.surf.gii` | FreeSurfer; TemplateFlow tpl-fsLR |
| `aal3` | `AAL3v1_1mm.nii.gz`, `AAL3v1_1mm.nii.txt` (also used for `cortical-aal3`) | https://www.gin.cnrs.fr/en/tools/aal/ (AAL 3v2 package, GPL) |
| `aseg` | `aseg.nii.gz`, `FreeSurferColorLUT_asegOnly.txt` | FreeSurfer |
| `tian2020` | `Tian_Subcortex_S{1-4}_3T_1mm.nii.gz`, `*_label.txt` | https://github.com/yetianmed/subcortex (Group-Parcellation/3T/Subcortex-Only) |
| `cit168` | `CIT168toMNI152-FSL_det.nii.gz`, `labels.txt` | https://osf.io/jkzwp/ (CIT168_Reinf_Learn_v1.1.0) |
| `diedrichsen2009` | `atl-Anatom_space-MNI_dseg.nii.gz` (gzipped), `atl-Anatom.tsv` | https://github.com/DiedrichsenLab/cerebellar_atlases, commit 6857dfa |
| `aan` | `AAN_Brainstem_MNI152_1mm_v2p0.nii.gz` (gzipped), colour table | https://doi.org/10.5061/dryad.zw3r228d2 |
| `hcp1065` | not stored (590 MB): `hcp1065_avg_tracts_trk.zip`, unzip into `hcp1065/files/`; sha256s in `hcp1065/README.md` | https://github.com/data-others/atlas/releases/tag/hcp1065 (Yeh 2022; CC BY-SA 4.0 + HCP terms) |
| `xtract` | `xtract-tract-atlases-maxprob5-1mm.nii.gz`, `XTRACT.xml`; TemplateFlow `tpl-MNI152NLin2009cAsym_from-MNI152NLin6Asym_mode-image_xfm.h5` not stored (205 MB), put in `xtract/files/` | FSL 6.0.7.2 = https://github.com/SPMIC-UoN/XTRACT_atlases (FSL licence); https://templateflow.s3.amazonaws.com/tpl-MNI152NLin2009cAsym/ |
| `fs_lr_32` | `fs_LR.32k.{L,R}.{inflated,midthickness,pial,very_inflated,white}.surf.gii` (swm is made from white and pial) | https://github.com/DiedrichsenLab/fs_LR_32, commit 8ad85c2 (HCP group average, HCP Data Use Terms) |
| `nomedialwall` | `tpl-fsLR_den-32k_hemi-{L,R}_desc-nomedialwall_dparc.label.gii` | neuromaps fsLR 32k atlas, https://osf.io/4mw3a (file 60b684b53a6df1021bd4df2d, from TemplateFlow tpl-fsLR / HCPpipelines) |

Linked rather than stored: their `README.md` gives the URL, and their `files/` folder
(git-ignored) holds the download, checked against the hashes kept next to the README.

| Folder | Why | Used for |
|---|---|---|
| `brainnetome` | terms don't allow redistribution (non-commercial, share-alike) | `subcortical-brainnetome_sc`, `cortical-brainnetome` |
| `musus100` | no licence, "research use only" | `subcortical-musus100`, `-musus100_dbn`, `-musus100_tha` |
| `hcp1065` | 590 MB | `tracts-hcp1065_*`, `tracts-xtract_*` |
| `xtract` (transform only) | 205 MB | `tracts-xtract_*` |
