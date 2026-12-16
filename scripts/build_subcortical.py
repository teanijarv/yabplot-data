"""
Rebuild the subcortical atlases from their source volumes into build/.

Region names and the line order of each atlas_LUT.txt come from luts/subcortical/.
yabplot matches array data to regions in that line order, so never reorder the
lines of an existing atlas. IDs must match the labels in the source volume.

Run with an environment that has yabplot installed:
    python scripts/build_subcortical.py              # all atlases
    python scripts/build_subcortical.py aseg tian2020_s1
    python scripts/build_subcortical.py --out preview aan   # build somewhere other than build/
"""
import os
import sys
import shutil
import tempfile
import contextlib
import io
import re
from pathlib import Path

import yabplot as yab

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"

# atlas name: (source volume, folder name inside the zip)
SOURCES = {
    "aal3": (SRC / "aal3/AAL3v1_1mm.nii.gz", "AAL3"),
    "aal3_nocer": (SRC / "aal3/AAL3v1_1mm.nii.gz", "AAL3_nocer"),
    "aseg": (SRC / "aseg/aseg.nii.gz", "aseg"),
    # files/ folders are not in git: download them as their README says
    "brainnetome_sc": (SRC / "brainnetome/files/BN_Atlas_246_1mm.nii.gz", "brainnetome_sc"),
    "musus100": (SRC / "musus100/files/mixed.nii.gz", "musus100"),
    "musus100_dbn": (SRC / "musus100/files/DBN.nii.gz", "musus100_dbn"),
    "musus100_tha": (SRC / "musus100/files/thalamus.nii.gz", "musus100_tha"),
    "tian2020_s1": (SRC / "tian2020/Tian_Subcortex_S1_3T_1mm.nii.gz", "tian2020_s1"),
    "tian2020_s2": (SRC / "tian2020/Tian_Subcortex_S2_3T_1mm.nii.gz", "tian2020_s2"),
    "tian2020_s3": (SRC / "tian2020/Tian_Subcortex_S3_3T_1mm.nii.gz", "tian2020_s3"),
    "tian2020_s4": (SRC / "tian2020/Tian_Subcortex_S4_3T_1mm.nii.gz", "tian2020_s4"),
    "cit168": (SRC / "cit168/CIT168toMNI152-FSL_det.nii.gz", "cit168"),
    "diedrichsen2009": (SRC / "diedrichsen2009/atl-Anatom_space-MNI_dseg.nii.gz", "diedrichsen2009"),
    "aan": (SRC / "aan/AAN_Brainstem_MNI152_1mm_v2p0.nii.gz", "aan"),
}


def split_hemispheres(nii, out_path):
    """Give each label a left (x < 0) and right (x > 0) ID: 2*label - 1 and 2*label.

    For atlases whose labels span both hemispheres; voxels on the midline are dropped.
    """
    import numpy as np
    import nibabel as nib
    img = nib.load(nii)
    data = np.asarray(img.dataobj).astype(int)
    i, j, k = np.indices(data.shape)
    x = nib.affines.apply_affine(img.affine, np.stack([i, j, k], -1))[..., 0]
    out = np.where(data > 0, 2 * data - (x < 0), 0)
    out[(data > 0) & (x == 0)] = 0
    nib.save(nib.Nifti1Image(out.astype(np.int16), img.affine), out_path)
    return out_path


def drop_stray_voxels(label, nii, out_path):
    """Keep only the largest connected piece of one label (26-connectivity)."""
    import numpy as np
    import nibabel as nib
    from scipy import ndimage
    img = nib.load(nii)
    data = np.asarray(img.dataobj).round().astype(np.int16)
    pieces, n = ndimage.label(data == label, np.ones((3, 3, 3)))
    sizes = np.bincount(pieces.ravel())[1:]
    data[(pieces > 0) & (pieces != sizes.argmax() + 1)] = 0
    nib.save(nib.Nifti1Image(data, img.affine), out_path)
    return out_path


# MuSus-100 labels 19 voxels in the pons, 45 mm from the rest of the region, as R-VP
# (ventral pallidum, label 167); the left side has no such piece, so it is a labelling error
def musus_vp(nii, out_path):
    return drop_stray_voxels(167, nii, out_path)


def brainnetome_cleanup(nii, out_path, min_piece=0.05):
    """Clean the Brainnetome subcortical labels before meshing.

    BN_Atlas_246_1mm.nii.gz is a maximum-probability map, so region borders carry
    one-voxel-thin wisps and specks that mesh as beads and dots. Each voxel takes the most
    common label (or background) among itself and its 26 neighbours, once; then pieces
    under 5% of a region are removed. This changes most regions' volume by 0-5% and keeps
    the larger separate pieces (NAC_R 13%, rTtha_L 12%). Safe here because every region is
    over 600 voxels: it would erase small nuclei in other atlases.
    """
    import numpy as np
    import nibabel as nib
    from scipy import ndimage
    img = nib.load(nii)
    data = np.asarray(img.dataobj).round().astype(int)
    ids = list(read_lut(ROOT / "luts/subcortical/brainnetome_sc.txt"))
    labels = np.array([0] + ids)
    sub = np.where(np.isin(data, ids), data, 0)
    counts = np.stack([ndimage.uniform_filter((sub == k).astype(np.float32), 3) for k in labels])
    sub = labels[counts.argmax(0)]
    cube = np.ones((3, 3, 3))
    for rid in ids:
        pieces, _ = ndimage.label(sub == rid, cube)
        sizes = np.bincount(pieces.ravel())[1:]
        small = np.flatnonzero(sizes < min_piece * sizes.sum()) + 1
        sub[np.isin(pieces, small)] = 0
    # rTtha_L (237) continues behind its body as a film one voxel thick between mPFtha_L,
    # cTtha_L and the midline; the mesh cannot show it, so only a lump at its end appeared,
    # as a dot. Drop the film and that lump: the parts a 3x3x3 opening cuts off from the
    # body (271 voxels). Done for this region only: across the atlas the same step cuts
    # real necks and tails (Otha_L, PPtha_R, rHipp_L).
    largest = lambda pieces: pieces == np.bincount(pieces.ravel())[1:].argmax() + 1
    body = largest(ndimage.label(sub == 237, cube)[0])
    core = largest(ndimage.label(ndimage.binary_opening(body, cube), cube)[0])
    sub[body & ~ndimage.binary_dilation(core, cube)] = 0
    nib.save(nib.Nifti1Image(sub.astype(np.int16), img.affine), out_path)
    return out_path


# atlases whose source volume needs a step before building
PREP = {"cit168": split_hemispheres, "musus100": musus_vp, "musus100_dbn": musus_vp,
        "brainnetome_sc": brainnetome_cleanup}

# regions left out because they are scattered voxels rather than a structure; they stay in
# the LUT, so they would keep their place if a better source is used later
TOO_SMALL = {"diedrichsen2009": ["Left_Fastigial", "Right_Fastigial"]}


# wider blur (sigma in voxels; default 1) for atlases drawn on one brain rather than averaged
# over many: their regions carry lumps and ridges of a few mm that a 1-voxel blur keeps.
# yabplot uses it only where a region is thick, so tails and thin ends keep their length
BLUR = {"aseg": 2, "aal3": 2, "aal3_nocer": 2, "brainnetome_sc": 2}


# regions that are parts of one structure, meshed together by yabplot (`groups`): they share
# their walls exactly, instead of each being rounded off on its own, which leaves gaps and
# overlaps between them. per atlas: region name -> group name, None for a region on its own
MUSUS_THALAMUS = re.compile(r"^[LR]-(pf|pc|Ce|Pu\.|V\.|Li|Lpo|Fa|T\.mth|mc_in|La\.|S\.pv|F\.M|D\.|M$|A\.pr|CL|LMM)")


def musus_group(name):
    """thalamic nuclei, the two parts of the globus pallidus and of the substantia nigra"""
    if MUSUS_THALAMUS.match(name):
        return "thalamus_" + name[0]
    if name[2:] in ("GPe", "GPi"):
        return "GP_" + name[0]
    if name[2:] in ("SNc", "SNr"):
        return "SN_" + name[0]
    return None


def aal3_group(name):
    """thalamic nuclei, the substantia nigra, and the cerebellar lobules with the vermis"""
    side = name[-1] if name[-2:] in ("_L", "_R") else None
    if name.startswith("Thal_"):
        return "thalamus_" + side
    if name.startswith("SN_"):
        return "SN_" + side
    if name.startswith(("Cerebellum_", "Vermis_")):
        return "cerebellum"
    return None


def brainnetome_group(name):
    """the parts of the amygdala, hippocampus, caudate, putamen and thalamus (not NAC or GP)"""
    base, side = name[:-2], name[-1]
    for key, group in {"Amyg": "amygdala", "Hipp": "hippocampus", "Ca": "caudate",
                       "Pu": "putamen", "tha": "thalamus"}.items():
        if base.endswith(key) and base not in ("NAC", "GP"):
            return group + "_" + side
    return None


def cit168_group(name):
    """the two parts of the globus pallidus and of the substantia nigra"""
    group = {"GPe": "GP", "GPi": "GP", "SNc": "SN", "SNr": "SN"}.get(name[:-2])
    return group and group + "_" + name[-1]


def tian_group(name):
    """the parts of each structure: aHIP-rh, pHIP-rh -> HIP_rh (THA-DP-rh -> THA_rh)"""
    return re.match(r"^[a-z]?([A-Z][A-Za-z]+)", name).group(1) + "_" + name[-2:]


GROUPS = {
    "musus100": musus_group, "musus100_dbn": musus_group, "musus100_tha": musus_group,
    "aal3": aal3_group, "aal3_nocer": aal3_group,
    "brainnetome_sc": brainnetome_group,
    "cit168": cit168_group,
    "tian2020_s1": lambda n: "THA_" + n[-2:] if n[1:4] == "THA" else None,
    "tian2020_s2": tian_group, "tian2020_s3": tian_group, "tian2020_s4": tian_group,
    # the lobules, not the deep nuclei
    "diedrichsen2009": lambda n: None if re.search("Dentate|Interposed|Fastigial", n) else "cerebellum",
}


def read_lut(path):
    """Read 'id name' lines, keeping their order."""
    labels = {}
    for line in open(path):
        parts = line.split()
        if len(parts) >= 2:
            labels[int(parts[0])] = parts[1]
    return labels


def build(name, out_root=ROOT / "build"):
    nii, folder = SOURCES[name]
    if not nii.exists():
        sys.exit(f"{nii} is missing: see the README in {nii.parent.parent}")
    lut_path = ROOT / "luts/subcortical" / f"{name}.txt"
    labels = read_lut(lut_path)
    build_labels = {i: n for i, n in labels.items() if n not in TOO_SMALL.get(name, [])}
    out_dir = Path(out_root) / f"subcortical-{name}" / folder
    if out_dir.parent.exists():
        shutil.rmtree(out_dir.parent)

    log = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(log):
        if name in PREP:
            nii = PREP[name](nii, os.path.join(tmp, "prepped.nii.gz"))
        groups = {}
        for n in build_labels.values():
            group = GROUPS[name](n) if name in GROUPS else None
            if group is not None:
                groups.setdefault(group, []).append(n)
        yab.build_subcortical_atlas(str(nii), build_labels, str(out_dir), groups=groups or None,
                                    blur=BLUR.get(name, 1.0))
    for line in log.getvalue().splitlines():
        if "WARNING" in line:
            print(f"  {line.strip()}")

    # keep every LUT line, including left-out regions, and add the licence if there is one
    with open(out_dir / "atlas_LUT.txt", "w") as f:
        f.writelines(f"{i} {n}\n" for i, n in labels.items())
    if (ROOT / "licenses/subcortical" / f"{name}.md").exists():
        shutil.copy(ROOT / "licenses/subcortical" / f"{name}.md", out_dir / "LICENSE.md")

    meshes = sorted(p.stem for p in out_dir.glob("*.vtk"))
    print(f"{name}: {len(meshes)} meshes from {len(labels)} labels")
    return meshes


def parse_args(argv, default_names):
    """Atlas names, and the output folder given with --out (default build/)."""
    out = ROOT / "build"
    if "--out" in argv:
        i = argv.index("--out")
        out = Path(argv[i + 1]).resolve()
        argv = argv[:i] + argv[i + 2:]
    return argv or list(default_names), out


if __name__ == "__main__":
    names, out = parse_args(sys.argv[1:], SOURCES)
    for name in names:
        build(name, out)
