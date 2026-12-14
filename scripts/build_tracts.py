"""
Build the tract atlases into build/.

hcp1065_<size>: for each of the 87 tracts of the HCP1065 population tractography atlas
(Yeh 2022), a random subset of its streamlines: int(n * ratio), but at least 10 (or all, if
fewer). The seed is fixed, so a rebuild gives the same subset.

xtract_<size>: the hcp1065 subset of the same ratio, cut to the FSL XTRACT tract masks
(Warrington 2020). The XTRACT max-probability map (MNI152NLin6Asym) is first warped to
MNI152NLin2009cAsym, the space of HCP1065, with TemplateFlow's transform. Each streamline
is split into its runs of points inside the mask; runs whose end points are more than
MIN_LEN_MM apart are kept. Tracts with no streamlines left get no file.

Each resource becomes build/tracts-<name>/<name>/<tract>.trk plus LICENSE.md.

Run with an environment that has yabplot installed (xtract also needs h5py):
    python scripts/build_tracts.py                      # all
    python scripts/build_tracts.py hcp1065_tiny xtract_tiny
    python scripts/build_tracts.py --out preview xtract_large
    python scripts/build_tracts.py --hcp1065 ~/hcp1065_avg_tracts_trk hcp1065_small

Sources too large for the repo are read from folders given by an option or an environment
variable (see sources/*/README.md):
    --hcp1065 DIR or HCP1065_DIR   the *.trk.gz of hcp1065_avg_tracts_trk.zip, flat or in
                                   the zip's subfolders (default sources/hcp1065/files)
    --xfm FILE or XTRACT_XFM       tpl-MNI152NLin2009cAsym_from-MNI152NLin6Asym_mode-image_xfm.h5
                                   (default sources/xtract/files/)
"""
import os
import sys
import gzip
import shutil
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import nibabel as nib
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"
HCP1065_DIR = Path(os.environ.get("HCP1065_DIR", SRC / "hcp1065/files"))
XTRACT_XFM = Path(os.environ.get("XTRACT_XFM", SRC / "xtract/files/tpl-MNI152NLin2009cAsym_from-MNI152NLin6Asym_mode-image_xfm.h5"))
XTRACT_ATLAS = SRC / "xtract/xtract-tract-atlases-maxprob5-1mm.nii.gz"
SEED = 0
MIN_LEN_MM = 30

# name: (group, share of each tract's streamlines kept)
RESOURCES = {
    "hcp1065_tiny": ("hcp1065", 0.05),
    "hcp1065_small": ("hcp1065", 0.10),
    "hcp1065_medium": ("hcp1065", 0.25),
    "xtract_tiny": ("xtract", 0.05),
    "xtract_small": ("xtract", 0.10),
    "xtract_medium": ("xtract", 0.25),
    "xtract_large": ("xtract", 0.50),
}

# XTRACT tract: (label in the maxprob map = index in XTRACT.xml + 1, HCP1065 tracts cut to it)
XTRACT = {
    "AC": (1, ["AC"]),
    "AF_L": (2, ["AF_L"]),
    "AF_R": (3, ["AF_R"]),
    "AR_L": (4, ["TR_P_L", "OR_L", "IFOF_L", "MdLF_L"]),
    "AR_R": (5, ["TR_P_R", "OR_R", "IFOF_R", "MdLF_R"]),
    "ATR_L": (6, ["TR_A_L", "TR_S_L", "CPT_F_L"]),
    "ATR_R": (7, ["TR_A_R", "TR_S_R", "CPT_F_R"]),
    "Cing_Dorsal_L": (8, ["C_FP_L", "CB_L"]),
    "Cing_Dorsal_R": (9, ["C_FP_R", "CB_R"]),
    "Cing_PeriGen_L": (10, ["C_FP_L", "CB_L"]),
    "Cing_PeriGen_R": (11, ["C_FP_R", "CB_R"]),
    "Cing_Temp_L": (12, ["C_PH_L", "CB_L"]),
    "Cing_Temp_R": (13, ["C_PH_R", "CB_R"]),
    "CST_L": (14, ["CST_L"]),
    "CST_R": (15, ["CST_R"]),
    "FAT_L": (16, ["FAT_L"]),
    "FAT_R": (17, ["FAT_R"]),
    "FMaj": (18, ["CC"]),
    "FMin": (19, ["CC"]),
    "Fornix_L": (20, ["F_L"]),
    "Fornix_R": (21, ["F_R"]),
    "IFOF_L": (22, ["IFOF_L"]),
    "IFOF_R": (23, ["IFOF_R"]),
    "ILF_L": (24, ["ILF_L"]),
    "ILF_R": (25, ["ILF_R"]),
    "MCP": (26, ["MCP"]),
    "MdLF_L": (27, ["MdLF_L"]),
    "MdLF_R": (28, ["MdLF_R"]),
    "OR_L": (29, ["OR_L"]),
    "OR_R": (30, ["OR_R"]),
    "SLF1_L": (31, ["SLF1_L", "SLF2_L"]),
    "SLF1_R": (32, ["SLF1_R", "SLF2_R"]),
    "SLF2_L": (33, ["SLF2_L"]),
    "SLF2_R": (34, ["SLF2_R"]),
    "SLF3_L": (35, ["SLF3_L"]),
    "SLF3_R": (36, ["SLF3_R"]),
    "STR_L": (37, ["TR_S_L", "CST_L"]),
    "STR_R": (38, ["TR_S_R", "CST_R"]),
    "UF_L": (39, ["UF_L"]),
    "UF_R": (40, ["UF_R"]),
    "VOF_L": (41, ["VOF_L"]),
    "VOF_R": (42, ["VOF_R"]),
}


def hcp1065_files():
    """HCP1065 tract name -> .trk.gz path."""
    files = {p.name.split(".")[0]: p for p in sorted(HCP1065_DIR.rglob("*.trk.gz"))}
    if len(files) != 87:
        sys.exit(f"expected the 87 HCP1065 .trk.gz files in {HCP1065_DIR}, found {len(files)} "
                 "(see sources/hcp1065/README.md)")
    return files


def load_trk(path):
    with gzip.open(path, "rb") as f:
        return nib.streamlines.TrkFile.load(f)


@lru_cache(maxsize=None)
def subsample(tract, ratio):
    """A fixed random subset of an HCP1065 tract's streamlines (kept in source order), and its header."""
    trk = load_trk(hcp1065_files()[tract])
    n = len(trk.streamlines)
    k = int(n * ratio)
    if k < 10:
        k = min(10, n)
    rng = np.random.default_rng([SEED, zlib.crc32(tract.encode())])
    keep = np.sort(rng.choice(n, k, replace=False))
    return trk.streamlines[keep], trk.header


def save_trk(streamlines, header, path):
    nib.streamlines.save(nib.streamlines.Tractogram(streamlines, affine_to_rasmm=np.eye(4)),
                         str(path), header=header)


@lru_cache(maxsize=None)
def xtract_labels():
    """XTRACT maxprob5 labels warped from MNI152NLin6Asym to the MNI152NLin2009cAsym 1 mm grid.

    Uses TemplateFlow's ANTs composite transform (2009c points -> NLin6 points: displacement
    field, then affine; ITK works in LPS) and nearest-neighbour sampling.
    """
    import h5py
    if not XTRACT_XFM.exists():
        sys.exit(f"missing {XTRACT_XFM} (see sources/xtract/README.md)")
    with h5py.File(XTRACT_XFM, "r") as f:
        params = f["TransformGroup/1/TranformParameters"][()]
        center = f["TransformGroup/1/TranformFixedParameters"][()]
        fixed = f["TransformGroup/2/TranformFixedParameters"][()]
        field = f["TransformGroup/2/TranformParameters"][()]
    size, origin, spacing = fixed[:3].astype(int), fixed[3:6], fixed[6:9]
    direction = fixed[9:].reshape(3, 3)
    field = field.reshape(size[2], size[1], size[0], 3)  # z, y, x, vector

    # output grid: tpl-MNI152NLin2009cAsym res-01
    shape = (193, 229, 193)
    affine = np.array([[1, 0, 0, -96], [0, 1, 0, -132], [0, 0, 1, -78], [0, 0, 0, 1.]])
    ijk = np.indices(shape).reshape(3, -1).T
    lps = (ijk + affine[:3, 3]) * [-1, -1, 1]
    idx = ((lps - origin) @ np.linalg.inv(direction).T / spacing)[:, ::-1].T
    disp = np.stack([map_coordinates(field[..., c], idx, order=1, mode="nearest") for c in range(3)], 1)
    moved = (lps + disp - center) @ params[:9].reshape(3, 3).T + center + params[9:]

    atlas = nib.load(XTRACT_ATLAS)
    data = np.asarray(atlas.dataobj)
    inv = np.linalg.inv(atlas.affine)
    vox = np.rint((moved * [-1, -1, 1]) @ inv[:3, :3].T + inv[:3, 3]).astype(int)
    ok = np.all((vox >= 0) & (vox < data.shape), 1)
    labels = np.zeros(len(vox), np.int16)
    labels[ok] = data[tuple(vox[ok].T)]
    return labels.reshape(shape), affine


def clip(streamlines, mask, affine, min_len=MIN_LEN_MM):
    """Runs of consecutive points inside mask whose end points are more than min_len mm apart."""
    pts = streamlines.get_data()
    if not len(pts):
        return nib.streamlines.ArraySequence()
    lengths = np.fromiter(map(len, streamlines), int, len(streamlines))
    first = np.zeros(len(pts), bool)
    first[np.cumsum(lengths)[:-1]] = True
    first[0] = True
    last = np.roll(first, -1)

    inv = np.linalg.inv(affine)
    vox = np.floor(pts @ inv[:3, :3].T + inv[:3, 3]).astype(int)
    ok = np.all((vox >= 0) & (vox < mask.shape), 1)
    inside = np.zeros(len(pts), bool)
    inside[ok] = mask[tuple(vox[ok].T)]

    prev_in = np.concatenate(([False], inside[:-1])) & ~first
    next_in = np.concatenate((inside[1:], [False])) & ~last
    starts = np.flatnonzero(inside & ~prev_in)
    ends = np.flatnonzero(inside & ~next_in) + 1
    keep = (ends - starts >= 2) & (np.linalg.norm(pts[ends - 1] - pts[starts], axis=1) > min_len)
    return nib.streamlines.ArraySequence([pts[a:b] for a, b in zip(starts[keep], ends[keep])])


def build(name, out_root=ROOT / "build"):
    group, ratio = RESOURCES[name]
    out_dir = Path(out_root) / f"tracts-{name}" / name
    if out_dir.parent.exists():
        shutil.rmtree(out_dir.parent)
    out_dir.mkdir(parents=True)

    counts = {}
    if group == "hcp1065":
        for tract in hcp1065_files():
            sl, header = subsample(tract, ratio)
            save_trk(sl, header, out_dir / f"{tract}.trk")
            counts[tract] = len(sl)
    else:
        labels, affine = xtract_labels()
        for tract, (label, sources) in XTRACT.items():
            parts = [subsample(s, ratio) for s in sources]
            sl = nib.streamlines.ArraySequence()
            for p, _ in parts:
                sl.extend(clip(p, labels == label, affine))
            counts[tract] = len(sl)
            if len(sl):
                save_trk(sl, parts[0][1], out_dir / f"{tract}.trk")
    shutil.copy(ROOT / "licenses/tracts" / f"{group}.md", out_dir / "LICENSE.md")

    empty = [t for t, n in counts.items() if n == 0]
    print(f"{name}: {len(counts) - len(empty)} tracts, {sum(counts.values())} streamlines"
          + (f", no streamlines (no file): {empty}" if empty else ""))


if __name__ == "__main__":
    from build_subcortical import parse_args
    args = sys.argv[1:]
    for opt in ("--hcp1065", "--xfm"):
        if opt in args:
            i = args.index(opt)
            path = Path(args[i + 1]).expanduser().resolve()
            if opt == "--hcp1065":
                HCP1065_DIR = path
            else:
                XTRACT_XFM = path
            args = args[:i] + args[i + 2:]
    names, out = parse_args(args, RESOURCES)
    for name in names:
        build(name, out)
