"""
Build the tract atlases into build/.

hcp1065_<size>: for each of the 87 tracts of the HCP1065 population tractography atlas
(Yeh 2022), a random subset of its streamlines: int(n * ratio), but at least 10 (or all, if
fewer), moved from ICBM 2009a (MNI152NLin2009aAsym) to MNI152NLin6Asym. The source has a
point every 0.5 mm; every 2nd point is kept (plus each end), a step of about 1 mm like
xtract's, which halves file size, plot time and memory with no visible change.

xtract_<size>: the 42 tracts of XTRACT (Warrington 2020), tracked with MRtrix3 tckgen (iFOD2)
on the Lv 2022 population FOD template with each tract's XTRACT protocol: seed, targets,
exclusion mask, stop mask (as holes in the tracking mask) and, where the protocol says
"invert", half the streamlines seeded from the target instead. Tracking is also kept within
LIMIT_MM of the tract's XTRACT probability map (>= LIMIT_PCT %), which stops streamlines that
wander off into other tracts. Each tract is tracked once to N_TRACK streamlines, and the
points are moved from the template's space to MNI152NLin6Asym (FSL's MNI152, the space of
yabplot's brain meshes).

bundleseg_<size>: the 70 bundles of the BundleSeg population-average atlas with TractSeg
definitions (Rheault 2024), moved from MNI152NLin2009cSym to MNI152NLin6Asym. Of TractSeg's
72 bundles, the source has no CA and no whole CC. The whole CC is not made from CC_1 to CC_7
on purpose: yabplot would draw the two copies over each other (a whole-CC value is plotted by
giving it to CC_1 to CC_7).

xtract and bundleseg keep the same number of streamlines per tract (RESOURCES; all, if fewer),
so every tract is equally dense in a plot. Subsets are fixed random choices (seeded), so a
rebuild gives the same files.

Each resource becomes build/tracts-<name>/<name>/<tract>.trk plus LICENSE.md.

Run with an environment that has yabplot installed:
    python scripts/build_tracts.py                      # all
    python scripts/build_tracts.py hcp1065_tiny xtract_tiny
    python scripts/build_tracts.py --out preview bundleseg_large

xtract needs MRtrix3 (tckgen) and ANTs on the PATH; bundleseg and hcp1065 need ANTs. Tracking all 42
tracts takes a few hours. It runs one tract per CPU (JOBS) and is cached in work/xtract/
(git-ignored), so building other sizes later only subsamples. Delete work/ to track again,
e.g. after making new transforms.

Sources too large for the repo are read from git-ignored files/ folders (see
sources/*/README.md); --hcp1065 DIR or HCP1065_DIR points at the HCP1065 *.trk.gz elsewhere.
The transforms between spaces are made once, with
    python scripts/build_tracts.py --register lv2022      # or bundleseg, hcp1065
which runs antsRegistrationSyN.sh and writes sources/<source>/files/reg/. A rerun gives a
slightly different transform, so the source's README has the sha256 of the transforms the
release was built with; tracts rebuild byte-identically only from those.
"""
import os
import sys
import csv
import gzip
import json
import shutil
import subprocess
import tempfile
import zlib
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import nibabel as nib
from scipy.ndimage import binary_dilation

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"
WORK = ROOT / "work"
HCP1065_DIR = Path(os.environ.get("HCP1065_DIR", SRC / "hcp1065/files"))
LV_DIR = SRC / "lv2022/files"
BUNDLESEG_DIR = SRC / "bundleseg/files"
TPL_2009A = SRC / "hcp1065/files/tpl-MNI152NLin2009aAsym"
XTRACT_DIR = SRC / "xtract"
FSL_STD = Path(os.environ.get("FSLDIR", "/usr/local/fsl")) / "data/standard"
SEED = 0
JOBS = os.cpu_count()

# name: (group, share of each tract's streamlines kept (hcp1065) or streamlines per tract)
RESOURCES = {
    "hcp1065_tiny": ("hcp1065", 0.05),
    "hcp1065_small": ("hcp1065", 0.10),
    "hcp1065_medium": ("hcp1065", 0.25),
    "xtract_tiny": ("xtract", 100),
    "xtract_small": ("xtract", 250),
    "xtract_medium": ("xtract", 500),
    "xtract_large": ("xtract", 1000),
    "bundleseg_tiny": ("bundleseg", 100),
    "bundleseg_small": ("bundleseg", 250),
    "bundleseg_medium": ("bundleseg", 500),
    "bundleseg_large": ("bundleseg", 1000),
}

# MNI152NLin6Asym 1 mm grid (FSL's MNI152_T1_1mm), written into the .trk headers
NLIN6_HEADER = {"voxel_to_rasmm": np.array([[-1., 0, 0, 90], [0, 1, 0, -126], [0, 0, 1, -72], [0, 0, 0, 1]]),
                "voxel_sizes": (1., 1., 1.), "dimensions": (182, 218, 182), "voxel_order": "LAS"}

# transforms made by --register: fixed images (MNI152NLin6Asym), moving images, output prefix
REGISTER = {
    "lv2022": ([FSL_STD / "MNI152_T1_1mm_brain.nii.gz", FSL_STD / "FMRIB58_FA_1mm.nii.gz"],
               [LV_DIR / "T1w.nii.gz", LV_DIR / "FA.nii.gz"], LV_DIR / "reg/lv2mni_"),
    "bundleseg": ([FSL_STD / "MNI152_T1_1mm_brain.nii.gz"],
                  [BUNDLESEG_DIR / "extracted/mni_masked.nii.gz"], BUNDLESEG_DIR / "reg/sym2mni_"),
    # TemplateFlow's MNI152NLin2009aAsym T1w times its brain mask, made by register()
    "hcp1065": ([FSL_STD / "MNI152_T1_1mm_brain.nii.gz"],
                [TPL_2009A / "T1w_brain.nii.gz"], SRC / "hcp1065/files/reg/2009a2mni_"),
}

# --- XTRACT -------------------------------------------------------------------------------------
# tract names in the order of XTRACT.xml (= the volumes of the probability atlas)
XTRACT = ["AC", "AF_L", "AF_R", "AR_L", "AR_R", "ATR_L", "ATR_R", "Cing_Dorsal_L", "Cing_Dorsal_R",
          "Cing_PeriGen_L", "Cing_PeriGen_R", "Cing_Temp_L", "Cing_Temp_R", "CST_L", "CST_R", "FAT_L",
          "FAT_R", "FMaj", "FMin", "Fornix_L", "Fornix_R", "IFOF_L", "IFOF_R", "ILF_L", "ILF_R", "MCP",
          "MdLF_L", "MdLF_R", "OR_L", "OR_R", "SLF1_L", "SLF1_R", "SLF2_L", "SLF2_R", "SLF3_L", "SLF3_R",
          "STR_L", "STR_R", "UF_L", "UF_R", "VOF_L", "VOF_R"]
# protocol folders not named after the lower-cased tract
PROTOCOL = {"Cing_Dorsal": "cbd", "Cing_PeriGen": "cbp", "Cing_Temp": "cbt", "FAT": "fa", "FMaj": "fma",
            "FMin": "fmi", "Fornix": "fx", "IFOF": "ifo"}
N_TRACK = 1000      # streamlines tracked per tract (= the largest size)
LIMIT_PCT = 1       # tracking stays near the XTRACT probability map: voxels >= 1 % ...
LIMIT_MM = 2        # ... grown by 2 mm, so tract ends aren't cut short
KEEP_EVERY = 2      # tckgen's step is 0.5 mm; keep every 2nd point (1 mm)
# tckgen: the most seeds tried before giving up, and the FOD amplitude cutoff. MRtrix's default
# cutoff (0.1) stops many streamlines early on this template (an average of 50 subjects, so its
# FODs are smoother and smaller); 0.05 reaches 90-98 % of the core (>= 30 %) of most XTRACT maps
# with 88-96 % of points inside the map. The acoustic radiation needs 0.02 to reach its target.
TRACK_DEFAULT = {"seeds": 2_000_000, "cutoff": 0.05}
TRACK = {
    "AR_L": {"seeds": 3_000_000, "cutoff": 0.02},
    "AR_R": {"seeds": 3_000_000, "cutoff": 0.02},
}


def tool(name):
    path = shutil.which(name) or str(Path(os.environ.get("ANTSPATH", "")) / name)
    if not Path(path).is_file():
        sys.exit(f"{name} not found: put MRtrix3 and ANTs on the PATH")
    return path


def need(path, readme):
    if not Path(path).exists():
        sys.exit(f"missing {path} (see {readme})")
    return str(path)


def register(source):
    """Make the transform from a source's space to MNI152NLin6Asym (antsRegistrationSyN.sh, SyN).
    It runs on all CPUs, so a rerun gives a slightly different transform (ANTs' reproducible
    mode, -y 1, runs on one CPU and takes many hours)."""
    fixed, moving, prefix = REGISTER[source]
    prefix.parent.mkdir(parents=True, exist_ok=True)
    if source == "hcp1065":
        t1 = nib.load(need(TPL_2009A / "tpl-MNI152NLin2009aAsym_res-1_T1w.nii.gz", "sources/hcp1065/README.md"))
        mask = nib.load(need(TPL_2009A / "tpl-MNI152NLin2009aAsym_res-1_desc-brain_mask.nii.gz",
                             "sources/hcp1065/README.md"))
        brain = np.asarray(t1.dataobj, np.float32) * (np.asarray(mask.dataobj) > 0)
        nib.Nifti1Image(brain, t1.affine).to_filename(moving[0])
    cmd = [tool("antsRegistrationSyN.sh"), "-d", "3", "-t", "s", "-o", str(prefix)]
    for f, m in zip(fixed, moving):
        cmd += ["-f", need(f, "FSLDIR"), "-m", need(m, f"sources/{source}/README.md")]
    print(" ".join(cmd), flush=True)
    with open(f"{prefix}log.txt", "w") as log:
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)


def to_nlin6_args(source):
    """antsApplyTransforms -t arguments that move points from a source's space to
    MNI152NLin6Asym, and images the other way."""
    prefix, readme = REGISTER[source][2], f"sources/{source}/README.md"
    return ["-t", f"[{need(f'{prefix}0GenericAffine.mat', readme)},1]",
            "-t", need(f"{prefix}1InverseWarp.nii.gz", readme)]


def points_to_nlin6(streamlines, source):
    """Move streamline points (RAS mm) from a source's space to MNI152NLin6Asym."""
    streamlines = list(streamlines)
    if not streamlines:
        return nib.streamlines.ArraySequence()
    pts = np.concatenate(streamlines)
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "in.csv", Path(tmp) / "out.csv"
        with open(src, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["x", "y", "z", "t"])
            w.writerows(np.c_[pts * [-1, -1, 1], np.zeros(len(pts))].round(4))  # ITK works in LPS
        subprocess.run([tool("antsApplyTransformsToPoints"), "-d", "3", "-i", str(src), "-o", str(dst),
                        *to_nlin6_args(source)], check=True, capture_output=True)
        moved = np.loadtxt(dst, delimiter=",", skiprows=1)[:, :3] * [-1, -1, 1]
    return nib.streamlines.ArraySequence(np.split(moved, np.cumsum([len(s) for s in streamlines])[:-1]))


def protocol_dir(tract):
    side = tract[-2:] in ("_L", "_R")
    base = tract[:-2] if side else tract
    return XTRACT_DIR / "protocols" / (PROTOCOL.get(base, base.lower()) + (f"_{tract[-1].lower()}" if side else ""))


def xtract_masks(tract):
    """The tract's protocol masks and probability map moved to the Lv template's space (cached),
    and the tracking mask: the template's brain, minus the stop mask, within LIMIT_MM of the map."""
    out = WORK / "xtract/masks" / tract
    ref = need(LV_DIR / "T1w.nii.gz", "sources/lv2022/README.md")
    if not (out / "prob.nii.gz").exists():
        out.mkdir(parents=True, exist_ok=True)
        env = {**os.environ, "ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS": "1"}

        def warp(src, dst, interp):
            subprocess.run([tool("antsApplyTransforms"), "-d", "3", "-i", str(src), "-r", ref, "-o", str(dst),
                            "-n", interp, *to_nlin6_args("lv2022")], check=True, capture_output=True, env=env)

        for f in sorted(protocol_dir(tract).glob("*.nii.gz")):
            warp(f, out / f.name, "NearestNeighbor")
        atlas = nib.load(XTRACT_DIR / "xtract-tract-atlases-prob-1mm.nii.gz")
        prob = out / "prob_nlin6.nii.gz"
        nib.Nifti1Image(np.asarray(atlas.dataobj[..., XTRACT.index(tract)]), atlas.affine).to_filename(prob)
        warp(prob, out / "prob.nii.gz", "Linear")
        prob.unlink()

    t1 = nib.load(ref)
    keep = np.asarray(t1.dataobj) > 0
    if (out / "stop.nii.gz").exists():
        keep &= ~(np.asarray(nib.load(out / "stop.nii.gz").dataobj) > 0)
    keep &= binary_dilation(np.asarray(nib.load(out / "prob.nii.gz").dataobj) >= LIMIT_PCT, iterations=LIMIT_MM)
    nib.Nifti1Image(keep.astype(np.uint8), t1.affine).to_filename(out / "mask.nii.gz")
    return out


def xtract_track(tract):
    """Track one tract on the Lv template (in its space), cached as work/xtract/<tract>.tck."""
    out = WORK / "xtract" / f"{tract}.tck"
    opts = {**TRACK_DEFAULT, **TRACK.get(tract, {})}
    stamp = json.dumps({"n": N_TRACK, "limit": [LIMIT_PCT, LIMIT_MM], **opts}, sort_keys=True)
    if out.exists() and out.with_suffix(".json").exists() and out.with_suffix(".json").read_text() == stamp:
        return tract
    m = xtract_masks(tract)
    seed, targets = m / "seed.nii.gz", sorted(m.glob("target*.nii.gz"))
    runs = [(seed, targets, N_TRACK)]
    if (protocol_dir(tract) / "invert").exists():
        runs = [(seed, targets, N_TRACK // 2), (targets[0], [seed], N_TRACK - N_TRACK // 2)]
    streamlines = []
    for i, (start, includes, n) in enumerate(runs):
        part = out.with_suffix(f".{i}.tck")
        cmd = [tool("tckgen"), need(LV_DIR / "FOD.mif", "sources/lv2022/README.md"), str(part),
               "-algorithm", "iFOD2", "-seed_image", str(start), "-select", str(n), "-seeds", str(opts["seeds"]),
               "-maxlength", "300", "-mask", str(m / "mask.nii.gz"), "-nthreads", "0", "-force", "-quiet"]
        for inc in includes:
            cmd += ["-include", str(inc)]
        if (m / "exclude.nii.gz").exists():
            cmd += ["-exclude", str(m / "exclude.nii.gz")]
        cmd += ["-cutoff", str(opts["cutoff"])]
        # one thread and a fixed random seed give the same streamlines on every run
        env = {**os.environ, "MRTRIX_RNG_SEED": str(zlib.crc32(tract.encode()) + i)}
        subprocess.run(cmd, check=True, capture_output=True, env=env)
        streamlines += list(nib.streamlines.load(str(part)).streamlines)
        part.unlink()
    nib.streamlines.save(nib.streamlines.Tractogram(streamlines, affine_to_rasmm=np.eye(4)), str(out))
    out.with_suffix(".json").write_text(stamp)
    print(f"  tracked {tract}: {len(streamlines)} streamlines", flush=True)
    return tract


@lru_cache(maxsize=None)
def xtract_tracts():
    """Tract name -> all its streamlines in MNI152NLin6Asym. Tracks the tracts not cached yet."""
    (WORK / "xtract").mkdir(parents=True, exist_ok=True)
    print(f"tracking XTRACT tracts not in {WORK / 'xtract'} yet, {JOBS} at a time", flush=True)
    with Pool(JOBS) as pool:
        list(pool.imap_unordered(xtract_track, XTRACT))
    out = {}
    for t in XTRACT:
        sl = nib.streamlines.load(str(WORK / "xtract" / f"{t}.tck")).streamlines
        sl = [s[np.r_[0:len(s) - 1:KEEP_EVERY, len(s) - 1]] for s in sl]  # every KEEP_EVERY-th point, and the last
        out[t] = points_to_nlin6(sl, "lv2022")
    return out


# --- BundleSeg ----------------------------------------------------------------------------------
def bundleseg_files():
    files = {p.stem: p for p in sorted((BUNDLESEG_DIR / "extracted/atlas/pop_average").glob("*.trk"))}
    if len(files) != 70:
        sys.exit(f"expected the 70 BundleSeg .trk files, found {len(files)} (see sources/bundleseg/README.md)")
    return files


# --- HCP1065 ------------------------------------------------------------------------------------
def hcp1065_files():
    """HCP1065 tract name -> .trk.gz path."""
    files = {p.name.split(".")[0]: p for p in sorted(HCP1065_DIR.rglob("*.trk.gz"))}
    if len(files) != 87:
        sys.exit(f"expected the 87 HCP1065 .trk.gz files in {HCP1065_DIR}, found {len(files)} "
                 "(see sources/hcp1065/README.md)")
    return files


def hcp1065_subsample(tract, ratio):
    """A fixed random subset of an HCP1065 tract's streamlines (MNI152NLin2009aAsym), at ~1 mm steps."""
    with gzip.open(hcp1065_files()[tract], "rb") as f:
        sl = nib.streamlines.TrkFile.load(f).streamlines
    sl = sl[pick(len(sl), max(int(len(sl) * ratio), 10), tract)]
    # every 2nd point and the last: a step of about 1 mm instead of 0.5 mm
    return nib.streamlines.ArraySequence(
        [s[np.unique(np.r_[np.arange(0, len(s), 2), len(s) - 1])] for s in sl])


# --- build --------------------------------------------------------------------------------------
def pick(n, k, tract):
    """Indices of a fixed random subset of k of n streamlines (all, if fewer), in source order."""
    if n <= k:
        return np.arange(n)
    rng = np.random.default_rng([SEED, zlib.crc32(tract.encode())])
    return np.sort(rng.choice(n, k, replace=False))


def build(name, out_root=ROOT / "build"):
    group, size = RESOURCES[name]
    tracts = {}
    if group == "hcp1065":
        for tract in hcp1065_files():
            tracts[tract] = (points_to_nlin6(hcp1065_subsample(tract, size), "hcp1065"), NLIN6_HEADER)
    elif group == "xtract":
        for tract, sl in xtract_tracts().items():
            tracts[tract] = (sl[pick(len(sl), size, tract)], NLIN6_HEADER)
    else:
        for tract, path in bundleseg_files().items():
            sl = nib.streamlines.load(str(path)).streamlines
            tracts[tract] = (points_to_nlin6(sl[pick(len(sl), size, tract)], "bundleseg"), NLIN6_HEADER)

    out_dir = Path(out_root) / f"tracts-{name}" / name
    if out_dir.parent.exists():
        shutil.rmtree(out_dir.parent)
    out_dir.mkdir(parents=True)
    for tract, (sl, header) in tracts.items():
        nib.streamlines.save(nib.streamlines.Tractogram(sl, affine_to_rasmm=np.eye(4)),
                             str(out_dir / f"{tract}.trk"), header=header)
    shutil.copy(ROOT / "licenses/tracts" / f"{group}.md", out_dir / "LICENSE.md")
    counts = [len(sl) for sl, _ in tracts.values()]
    print(f"{name}: {len(tracts)} tracts, {sum(counts)} streamlines (fewest {min(counts)})", flush=True)


if __name__ == "__main__":
    from build_subcortical import parse_args
    args = sys.argv[1:]
    if "--register" in args:
        register(args[args.index("--register") + 1])
        sys.exit()
    if "--hcp1065" in args:
        i = args.index("--hcp1065")
        HCP1065_DIR = Path(args[i + 1]).expanduser().resolve()
        args = args[:i] + args[i + 2:]
    names, out = parse_args(args, RESOURCES)
    for name in names:
        build(name, out)
