# XTRACT tracts from HCP1065 streamlines

The streamlines are a fixed random subset of the HCP1065 population-averaged tractography
atlas (Yeh 2022), cut by yabplot-data to the tract masks of the XTRACT HCP probabilistic tract
atlases (Warrington 2020): `xtract-tract-atlases-maxprob5-1mm.nii.gz`, as distributed with FSL
6 (package fsl-data_atlases_xtract 1.1.0) and at https://github.com/SPMIC-UoN/XTRACT_atlases.
The masks were moved from MNI152NLin6Asym to MNI152NLin2009cAsym with the TemplateFlow
transform `tpl-MNI152NLin2009cAsym_from-MNI152NLin6Asym_mode-image_xfm.h5`. Tract names follow
XTRACT; which HCP1065 tracts feed each one is listed in yabplot-data's `scripts/build_tracts.py`.
No XTRACT image is included.

The streamline coordinates are HCP1065 data, licensed under the Creative Commons
Attribution-ShareAlike 4.0 International License, https://creativecommons.org/licenses/by-sa/4.0/.
Changed versions must be shared under the same licence.

The XTRACT atlas has no licence of its own; it ships with FSL, whose licence allows
non-commercial use only (https://fsl.fmrib.ox.ac.uk/fsl/docs/license.html). Contact the XTRACT
authors before using these tracts commercially.

Both atlases are derived from Human Connectome Project data, under the WU-Minn HCP Open Access
Data Use Terms,
https://www.humanconnectome.org/study/hcp-young-adult/document/wu-minn-hcp-consortium-open-access-data-use-terms

Acknowledgment: "Data were provided [in part] by the Human Connectome Project, WU-Minn
Consortium (Principal Investigators: David Van Essen and Kamil Ugurbil; 1U54MH091657) funded by
the 16 NIH Institutes and Centers that support the NIH Blueprint for Neuroscience Research; and
by the McDonnell Center for Systems Neuroscience at Washington University."

Cite:
- Yeh, F.-C. Population-based tract-to-region connectome of the human brain and its
  hierarchical topology. Nature Communications 13, 4933 (2022).
  https://doi.org/10.1038/s41467-022-32595-4
- Warrington, S., Bryant, K.L., Khrapitchev, A.A., et al. XTRACT - Standardised protocols for
  automated tractography in the human and macaque brain. NeuroImage 217, 116923 (2020).
  https://doi.org/10.1016/j.neuroimage.2020.116923
- Ciric, R., Thompson, W.H., Lorenz, R., et al. TemplateFlow: FAIR-sharing of multi-scale,
  multi-species brain models. Nature Methods 19, 1568-1571 (2022).
  https://doi.org/10.1038/s41592-022-01681-2
