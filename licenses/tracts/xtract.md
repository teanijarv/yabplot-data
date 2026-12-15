# XTRACT tracts, tracked with the XTRACT protocols on the Lv 2022 FOD template

yabplot-data made these streamlines by tracking each of the 42 tracts of the XTRACT HCP
protocols (Warrington 2020) on the population-average white-matter fibre orientation
distribution (FOD) template of Lv et al. (2022), with MRtrix3 `tckgen` (iFOD2). Each tract's
protocol masks (seed, targets, exclusion, stop, invert), as distributed with FSL 6 (package
fsl-xtract_data 2.0.1), were moved to the template's space with ANTs. Tracking was kept within
2 mm of the tract's XTRACT HCP probability map (`xtract-tract-atlases-prob-1mm.nii.gz`, voxels
>= 1 %). The points were then moved to MNI152NLin6Asym (FSL's MNI152). The settings for each
tract are in yabplot-data's `scripts/build_tracts.py`. No XTRACT image and no FOD data are
included.

The FOD template is dedicated to the public domain under CC0 1.0 Universal,
https://osf.io/n4kgf/.

The XTRACT protocols and atlases have no licence of their own. They ship with FSL, whose
licence allows non-commercial use only (https://fsl.fmrib.ox.ac.uk/fsl/docs/license.html).
Contact the XTRACT authors before using these tracts commercially.

The template and the XTRACT atlases are both derived from Human Connectome Project data, under
the WU-Minn HCP Open Access Data Use Terms,
https://www.humanconnectome.org/study/hcp-young-adult/document/wu-minn-hcp-consortium-open-access-data-use-terms

Acknowledgment: "Data were provided [in part] by the Human Connectome Project, WU-Minn
Consortium (Principal Investigators: David Van Essen and Kamil Ugurbil; 1U54MH091657) funded by
the 16 NIH Institutes and Centers that support the NIH Blueprint for Neuroscience Research; and
by the McDonnell Center for Systems Neuroscience at Washington University."

Cite:
- Warrington, S., Bryant, K.L., Khrapitchev, A.A., et al. XTRACT - Standardised protocols for
  automated tractography in the human and macaque brain. NeuroImage 217, 116923 (2020).
  https://doi.org/10.1016/j.neuroimage.2020.116923
- Lv, J., Zeng, R., Ho, M.P., D'Souza, A., Calamante, F. Building a tissue-unbiased brain
  template of fiber orientation distribution and tractography with multimodal registration.
  Magnetic Resonance in Medicine (2022). https://doi.org/10.1002/mrm.29496
- Tournier, J.-D., Smith, R., Raffelt, D., et al. MRtrix3: A fast, flexible and open software
  framework for medical image processing and visualisation. NeuroImage 202, 116137 (2019).
  https://doi.org/10.1016/j.neuroimage.2019.116137
