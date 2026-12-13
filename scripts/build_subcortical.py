"""
Rebuild the subcortical atlases from their source volumes into build/.

Region names and the line order of each atlas_LUT.txt come from luts/subcortical/.
yabplot matches array data to regions in that line order, so never reorder the
lines of an existing atlas. IDs must match the labels in the source volume.

Run with an environment that has yabplot installed:
    python scripts/build_subcortical.py              # all atlases
    python scripts/build_subcortical.py aseg tian2020_s1
"""
import os
import sys
import shutil
import contextlib
import io
from pathlib import Path

import yabplot as yab

ROOT = Path(__file__).resolve().parent.parent
MISC = Path.home() / "Developer/yabplot_miscfiles"
RAW = MISC / "dev/atlases_RAW/atlas/surfs"
TIAN = MISC / "dev/Tian2020MSA/3T/Subcortex-Only"

# atlas name: (source volume, folder name inside the zip)
SOURCES = {
    "aal3": (MISC / "AAL3/AAL3v1_1mm.nii.gz", "AAL3"),
    "aal3_nocer": (MISC / "AAL3/AAL3v1_1mm.nii.gz", "AAL3_nocer"),
    "aseg": (RAW / "aseg/in/aseg.nii.gz", "aseg"),
    "brainnetome_sc": (RAW / "brainnetome_sc/in/BN_Atlas_246_1mm.nii.gz", "brainnetome_sc"),
    "musus100": (RAW / "musus100/in/musus100_mixed.nii.gz", "musus100"),
    "musus100_dbn": (RAW / "musus100_dbn/in/musus100_DBN.nii.gz", "musus100_dbn"),
    "musus100_tha": (RAW / "musus100_tha/in/musus100_thalamus.nii.gz", "musus100_tha"),
    "tian2020_s1": (TIAN / "Tian_Subcortex_S1_3T.nii.gz", "tian2020_s1"),
}


# regions left out to keep each atlas's region list (and so array input) unchanged;
# the nucleus reuniens (8 voxels) used to be dropped as too small after smoothing
DROP = {
    "aal3": ["Thal_Re_L", "Thal_Re_R"],
    "aal3_nocer": ["Thal_Re_L", "Thal_Re_R"],
}


def read_lut(path):
    """Read 'id name' lines, keeping their order."""
    labels = {}
    for line in open(path):
        parts = line.split()
        if len(parts) >= 2:
            labels[int(parts[0])] = parts[1]
    return labels


def build(name):
    nii, folder = SOURCES[name]
    labels = read_lut(ROOT / "luts/subcortical" / f"{name}.txt")
    labels = {i: n for i, n in labels.items() if n not in DROP.get(name, [])}
    out_dir = ROOT / "build" / f"subcortical-{name}" / folder
    if out_dir.parent.exists():
        shutil.rmtree(out_dir.parent)

    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        yab.build_subcortical_atlas(str(nii), labels, str(out_dir))
    for line in log.getvalue().splitlines():
        if "WARNING" in line:
            print(f"  {line.strip()}")

    meshes = sorted(p.stem for p in out_dir.glob("*.vtk"))
    print(f"{name}: {len(meshes)} meshes from {len(labels)} labels")
    return meshes


if __name__ == "__main__":
    names = sys.argv[1:] or list(SOURCES)
    for name in names:
        build(name)
