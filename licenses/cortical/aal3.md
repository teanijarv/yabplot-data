# Automated Anatomical Labelling atlas 3 (AAL3), cortical regions

Source: AAL3 (package AAL 3v2, atlas file `AAL3v1_1mm.nii.gz`, MNI 1 mm),
https://www.gin.cnrs.fr/en/tools/aal/. Projected to the 32k fs_LR surface by yabplot-data
(wb_command -volume-label-to-surface-mapping, ribbon-constrained, then hole filling and
majority-vote smoothing, as in yabplot.build_cortical_atlas); subcortical, cerebellar and
brainstem regions were left out and the medial wall was set to 0. Colours are random.

Licence: AAL3 is "available to the scientific community as copyright freeware under the terms
of the GNU General Public License" (AAL3 user guide, April 2024),
https://www.gnu.org/licenses/gpl-3.0.html. Cite:

Rolls, E.T., Huang, C.C., Lin, C.P., Feng, J., Joliot, M. Automated anatomical labelling atlas 3.
NeuroImage 206, 116189 (2020). https://doi.org/10.1016/j.neuroimage.2019.116189

Tzourio-Mazoyer, N., Landeau, B., Papathanassiou, D., et al. Automated anatomical labeling of
activations in SPM using a macroscopic anatomical parcellation of the MNI MRI single-subject
brain. NeuroImage 15, 273-289 (2002). https://doi.org/10.1006/nimg.2001.0978
