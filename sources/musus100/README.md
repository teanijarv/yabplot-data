# MuSus-100 (source of subcortical-musus100, -musus100_dbn, -musus100_tha)

Not stored here: the atlas has no licence ("research use only"), so we link to it.
Download the files into `files/` (git-ignored):

```
cd sources/musus100/files
for f in mixed DBN thalamus; do for e in nii.gz txt; do
  curl -LO https://raw.githubusercontent.com/SMILE-Lab-ShanghaiTech/MuSus-100_Atlas/e564cdb9a61df41ee08086d77c1049588eaa8b6d/label/$f.$e
done; done
shasum -a 256 -c ../SHA256SUMS
```

- Atlas: MuSus-100 (He et al. 2023, Brain Struct Funct 228:1045-1067,
  https://doi.org/10.1007/s00429-022-02547-1), MNI152NLin2009cAsym grid
- Repository: https://github.com/SMILE-Lab-ShanghaiTech/MuSus-100_Atlas, commit e564cdb
  (2023-11-24), folder `label/`
- Used for: `mixed` → musus100, `DBN` → musus100_dbn, `thalamus` → musus100_tha
- Terms (README): "Resources within this repo, including the atlas, label image files and
  label description files, is authorized for research use only. No resources in this repo
  shall be used for commercial or business activity."
