# Brainnetome atlas (Fan 2016), cortical regions

Source: `Brainnetome/BNA-maxprob-thr0-1mm.nii.gz` in `BN_Atlas_for_FSL.zip` (MNI 1 mm),
https://atlas.brainnetome.org. Regions 1-210
(cortex) were projected to the 32k fs_LR surface by yabplot-data (wb_command
-volume-label-to-surface-mapping, ribbon-constrained, then hole filling and majority-vote
smoothing, as in yabplot.build_cortical_atlas) and the medial wall was set to 0. Region names
have "/" replaced by "-". Colours are random.

Licence: the Brainnetome Center's legal agreement (https://atlas.brainnetome.org/download.html)
makes the data available "free of charge, subject to proper attribution and an agreement to
share alike, for use for non-commercial purposes". Commercial use needs a licence from the
Brainnetome Center (Dr. Lingzhong Fan, lzfan@nlpr.ia.ac.cn).

Cite: Fan, L., Li, H., Zhuo, J., et al. The human Brainnetome atlas: a new brain atlas based
on connectional architecture. Cereb Cortex 26, 3508-3526 (2016).
https://doi.org/10.1093/cercor/bhw157
