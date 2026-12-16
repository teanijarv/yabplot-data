# Sources

The original files every published resource is built from, one folder per source, so each
zip can be traced and rebuilt. Licences are in `../licenses/<category>/<resource>.md`, which
the build scripts copy into each zip as `LICENSE.md`. `SHA256SUMS` lists every file here.

| Folder | Files | Original download |
|---|---|---|
| `aparc` | `aparc_conte69.csv` (LUT: `luts/cortical/aparc.txt`, hand-made) | https://github.com/MICA-MNI/ENIGMA (enigmatoolbox/datasets/parcellations), commit b08974b |
| `schaefer` | `schaefer_{100,200,300,400,1000}_conte69.csv`, `Schaefer2018_*Parcels_7Networks_order.txt` | https://github.com/MICA-MNI/BrainSpace (brainspace/datasets/parcellations, 0.1.16); https://github.com/ThomasYeoLab/CBIG (Schaefer2018_LocalGlobal/Parcellations/MNI/freeview_lut), commit 634f676 |
| `glasser` | `mmp_1.0.npz`, `fMRI_vertex_info_32k.npz` | https://github.com/rmldj/hcp-utils (HCP-MMP1.0, HCP Data Use Terms) |
| `destrieux` | `?h.aparc.a2009s.annot`, `?h.sphere` (FreeSurfer 7.4.1 fsaverage), `tpl-fsLR_space-fsaverage_den-32k_hemi-?_sphere.surf.gii` | FreeSurfer; TemplateFlow tpl-fsLR |
| `dkt` | `?h.aparc.DKTatlas.annot`, made on FreeSurfer 7.4.1's fsaverage as recon-all does: `mris_ca_label -l $SUBJECTS_DIR/fsaverage/label/?h.cortex.label -aseg $SUBJECTS_DIR/fsaverage/mri/aseg.mgz -seed 1234 fsaverage ?h $SUBJECTS_DIR/fsaverage/surf/?h.sphere.reg $FREESURFER_HOME/average/?h.DKTaparc.atlas.acfb40.noaparc.i12.2016-08-02.gcs ?h.aparc.DKTatlas.annot` (the same bytes on every run). Resampled with the spheres in `destrieux` | FreeSurfer 7.4.1 |
| `aal3` | `AAL3v1_1mm.nii.gz`, `AAL3v1_1mm.nii.txt` (also used for `cortical-aal3`) | https://www.gin.cnrs.fr/en/tools/aal/ (AAL 3v2 package, GPL) |
| `aseg` | `aseg.nii.gz`, `FreeSurferColorLUT_asegOnly.txt` (also used for the cerebellum and brainstem of `bmesh-*_cb`) | FreeSurfer 7.4.1 `subjects/cvs_avg35_inMNI152/mri/aseg.mgz` (voxel-identical; converted to NIfTI, hence the "FreeSurfer Jun 14 2023" header) |
| `tian2020` | `Tian_Subcortex_S{1-4}_3T_1mm.nii.gz`, `*_label.txt` | https://github.com/yetianmed/subcortex (Group-Parcellation/3T/Subcortex-Only) |
| `cit168` | `CIT168toMNI152-FSL_det.nii.gz`, `labels.txt` (the mammillary nucleus gave the midbrain landmark `MB` in `build_surfaces.py`; volume value = `labels.txt` index + 1) | https://osf.io/jkzwp/ (CIT168_Reinf_Learn_v1.1.0) |
| `diedrichsen2009` | `atl-Anatom_space-MNI_dseg.nii.gz` (gzipped), `atl-Anatom.tsv` (the lobules are also used for the cerebellum of `bmesh-*_cb`) | https://github.com/DiedrichsenLab/cerebellar_atlases, commit 6857dfa |
| `aan` | `AAN_Brainstem_MNI152_1mm_v2p0.nii.gz` (gzipped), colour table | https://doi.org/10.5061/dryad.zw3r228d2 |
| `xtract` | `protocols/` (XTRACT HCP protocols, 42 tracts), `xtract-tract-atlases-prob-1mm.nii.gz`, `XTRACT.xml` | FSL 6.0.7.2 `data/xtract_data/Human`, `data/atlases/XTRACT` = https://github.com/SPMIC-UoN/XTRACT_atlases (FSL licence) |
| `fs_lr_32` | `fs_LR.32k.{L,R}.{inflated,midthickness,pial,very_inflated,white}.surf.gii` (swm is made from white and pial; also the cortex of `bmesh-*_cb`) | https://github.com/DiedrichsenLab/fs_LR_32, commit 8ad85c2 (HCP group average, HCP Data Use Terms) |
| `nomedialwall` | `tpl-fsLR_den-32k_hemi-{L,R}_desc-nomedialwall_dparc.label.gii` | neuromaps fsLR 32k atlas, https://osf.io/4mw3a (file 60b684b53a6df1021bd4df2d, from TemplateFlow tpl-fsLR / HCPpipelines) |

Linked rather than stored: their `README.md` gives the URL and the hashes, and their
`files/` folder (git-ignored) holds the download.

| Folder | Why | Original download | Used for |
|---|---|---|---|
| `brainnetome` | terms don't allow redistribution (non-commercial, share-alike) | https://atlas.brainnetome.org/download.html | `subcortical-brainnetome_sc`, `cortical-brainnetome` |
| `musus100` | no licence, "research use only" | https://github.com/SMILE-Lab-ShanghaiTech/MuSus-100_Atlas | `subcortical-musus100`, `-musus100_dbn`, `-musus100_tha` |
| `hcp1065` | 590 MB | https://github.com/data-others/atlas/releases/tag/hcp1065 (Yeh 2022; CC BY-SA 4.0 + HCP terms) | `tracts-hcp1065_*` |
| `lv2022` | 1.3 GB | https://osf.io/n4kgf/ (Lv 2022 FOD template; CC0 + HCP terms) | `tracts-xtract_*` |
| `bundleseg` | 187 MB | https://zenodo.org/records/12806268 (CC BY 4.0) | `tracts-bundleseg_*` |

The three tract sources also have transforms to MNI152NLin6Asym made from them (about 270 MB
each, in `files/reg/`, hashes in the README). `hcp1065` also needs TemplateFlow's
MNI152NLin2009aAsym T1w and brain mask, which its README lists.
