"""
Build cortical atlases on the fs_LR 32k surface into build/.

Each atlas becomes build/cortical-<name>/<name>/ with <name>_conte69.csv (one label ID
per vertex, left then right hemisphere, 0 = medial wall or unlabelled) and
<name>_LUT.txt (id, name, r, g, b, 0). Vertices outside the cortex mask
(sources/nomedialwall) are 0, except for atlases in KEEP_MEDIAL_WALL, which are
kept as their source has them.

Run with an environment that has yabplot installed:
    python scripts/build_cortical.py              # all atlases
    python scripts/build_cortical.py destrieux
    python scripts/build_cortical.py --out preview glasser   # build somewhere other than build/

Sources are read from sources/<atlas>/ (brainnetome from sources/brainnetome/files/,
see its README). destrieux, dkt, aal3 and brainnetome need Connectome Workbench (wb_command);
aal3 and brainnetome were made with version 1.5.0.
"""
import io
import sys
import shutil
import zipfile
import tempfile
import subprocess
import contextlib
from pathlib import Path

import numpy as np
import nibabel as nib

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"
LUTS = ROOT / "luts/cortical"
MASK = ROOT / "sources/nomedialwall/tpl-fsLR_den-32k_hemi-{}_desc-nomedialwall_dparc.label.gii"
N_VERT = 32492


def cortex_mask():
    """True for cortex, False for the medial wall, left then right hemisphere."""
    return np.concatenate([nib.load(str(MASK).format(h)).darrays[0].data != 0 for h in "LR"])


def glasser():
    """HCP-MMP1.0 (Glasser 2016), 360 areas, from hcp_utils' copy of the HCP release."""
    z = np.load(SRC / "glasser/mmp_1.0.npz")
    v = np.load(SRC / "glasser/fMRI_vertex_info_32k.npz")
    # map_all is over the 91k grayordinates: left cortex, right cortex, then subcortex
    nl, nr = len(v["grayl"]), len(v["grayr"])
    labels = np.zeros(2 * N_VERT, int)
    labels[v["grayl"]] = z["map_all"][:nl]
    labels[N_VERT + v["grayr"]] = z["map_all"][nl:nl + nr]
    lut = [(int(i), str(n), *(np.asarray(c[:3]) * 255).round().astype(int))
           for i, n, c in zip(z["ids"][1:361], z["labels"][1:361], z["rgba"][1:361])]
    return labels, lut


def _write_gifti_label(annot, out):
    """FreeSurfer .annot to a GIFTI label file (unlabelled vertices get key 0)."""
    labels, ctab, names = nib.freesurfer.read_annot(annot)
    table = nib.gifti.GiftiLabelTable()
    for key, (name, row) in enumerate(zip(names, ctab)):
        lab = nib.gifti.GiftiLabel(key, *(row[:3] / 255), 1.0)
        lab.label = name.decode()
        table.labels.append(lab)
    data = np.where(labels < 0, 0, labels).astype(np.int32)
    img = nib.gifti.GiftiImage(labeltable=table,
                               darrays=[nib.gifti.GiftiDataArray(data, intent="NIFTI_INTENT_LABEL")])
    nib.save(img, out)


def _write_gifti_surface(surf, out):
    """FreeSurfer surface to a GIFTI surface file."""
    coords, faces = nib.freesurfer.read_geometry(surf)
    img = nib.gifti.GiftiImage(darrays=[
        nib.gifti.GiftiDataArray(coords.astype(np.float32), intent="NIFTI_INTENT_POINTSET"),
        nib.gifti.GiftiDataArray(faces.astype(np.int32), intent="NIFTI_INTENT_TRIANGLE")])
    nib.save(img, out)


def from_fsaverage(annots, skip=()):
    """FreeSurfer fsaverage annots ({hemi} in the path) to fs_LR 32k, IDs 1..n per hemisphere.

    Resampled with the fs_LR sphere registered to fsaverage (the HCP/neuromaps route),
    keeping the largest label at each vertex. Labels named in skip, and labels the annot
    lists but no vertex has, are left out. Names get an L_/R_ prefix.
    """
    spheres = SRC / "destrieux"
    labels, lut = np.zeros(2 * N_VERT, int), []
    with tempfile.TemporaryDirectory() as tmp:
        for k, (h, fh) in enumerate([("L", "lh"), ("R", "rh")]):
            sphere, label, out = f"{tmp}/{fh}.sphere.surf.gii", f"{tmp}/{fh}.label.gii", f"{tmp}/{h}.32k.label.gii"
            annot = str(annots).format(hemi=fh)
            ids, _, names = nib.freesurfer.read_annot(annot)
            used = {names[i].decode() for i in np.unique(ids) if i >= 0}
            _write_gifti_surface(spheres / f"{fh}.sphere", sphere)
            _write_gifti_label(annot, label)
            subprocess.run(["wb_command", "-label-resample", label, sphere,
                            spheres / f"tpl-fsLR_space-fsaverage_den-32k_hemi-{h}_sphere.surf.gii",
                            "BARYCENTRIC", out, "-largest"], check=True)
            g = nib.load(out)
            table = [lab for lab in g.labeltable.labels if lab.label not in skip and lab.label in used]
            new_id = {lab.key: i + 1 + k * len(table) for i, lab in enumerate(table)}
            labels[k * N_VERT:(k + 1) * N_VERT] = [new_id.get(int(x), 0) for x in g.darrays[0].data]
            lut += [(new_id[lab.key], f"{h}_{lab.label}", *(np.asarray(lab.rgba[:3]) * 255).round().astype(int))
                    for lab in table]
    return labels, lut


def destrieux():
    """FreeSurfer aparc.a2009s (Destrieux 2010), 74 regions per hemisphere."""
    return from_fsaverage(SRC / "destrieux/{hemi}.aparc.a2009s.annot", {"Unknown", "Medial_wall"})


def dkt():
    """FreeSurfer aparc.DKTatlas (Desikan-Killiany-Tourville, Klein & Tourville 2012), 31 regions
    per hemisphere.

    fsaverage has no DKT annot, so sources/dkt holds the one FreeSurfer's classifier gives on
    fsaverage, made the way recon-all makes it (see sources/README.md).
    """
    return from_fsaverage(SRC / "dkt/{hemi}.aparc.DKTatlas.annot", {"unknown", "corpuscallosum"})


def aparc():
    """Desikan-Killiany (FreeSurfer aparc), 34 regions per hemisphere, from the ENIGMA Toolbox.

    IDs are the FreeSurfer annot indices (right hemisphere + 35), with corpus callosum (4, 39)
    on the medial wall. The LUT was written by hand with FreeSurfer's colours.
    """
    return np.loadtxt(SRC / "aparc/aparc_conte69.csv", dtype=int), (LUTS / "aparc.txt").read_text()


def schaefer(k):
    """Schaefer 2018, k parcels, 7 networks, from BrainSpace; LUT is CBIG's freeview LUT as is."""
    labels = np.loadtxt(SRC / f"schaefer/schaefer_{k}_conte69.csv", dtype=int)
    return labels, (SRC / f"schaefer/Schaefer2018_{k}Parcels_7Networks_order.txt").read_text()


def from_volume(nii, names, exclude=()):
    """Project a labelled MNI volume to fs_LR 32k with yabplot.build_cortical_atlas.

    names holds every label of the volume (id: name); regions whose name contains a word in
    exclude are left out after the projection. Colours are random, seeded by the ID.
    yabplot's builder fetches the fs_LR surfaces and cortex mask from the released v1
    resources, which are the files in sources/fs_lr_32 and sources/nomedialwall.
    """
    import yabplot as yab
    with tempfile.TemporaryDirectory() as tmp:
        with open(f"{tmp}/labels.txt", "w") as f:
            for i, n in names.items():
                np.random.seed(i)
                f.write(f"{n}\n{i} {' '.join(map(str, np.random.randint(50, 255, 3)))} 255\n")
        with contextlib.redirect_stdout(io.StringIO()):
            yab.build_cortical_atlas(str(nii), f"{tmp}/labels.txt", tmp, exclude_list=list(exclude),
                                     atlasname="atlas")
        return np.loadtxt(f"{tmp}/atlas.csv", dtype=int), Path(f"{tmp}/atlas.txt").read_text()


def aal3():
    """AAL3 (Rolls 2020) cortical regions, projected from the AAL3v1 1 mm volume.

    Subcortical, cerebellar and brainstem regions are left out by name, as in yabplot's
    custom cortical atlas tutorial.
    """
    src = SRC / "aal3"
    names = {int(i): n for i, n in (line.split()[:2] for line in open(src / "AAL3v1_1mm.nii.txt"))}
    skip = ["Hippocampus", "Amygdala", "Caudate", "Putamen", "Pallidum", "Thalamus", "Thal",
            "Cerebellum", "Vermis", "N_Acc", "VTA", "SN", "Red_N", "LC", "Raphe"]
    return from_volume(src / "AAL3v1_1mm.nii.gz", names, skip)


def brainnetome():
    """Brainnetome (Fan 2016) cortical regions 1-210, projected from FSL's maxprob-thr0 volume.

    This is the volume v1 was made from (BN_Atlas_for_FSL.zip, not BN_Atlas_246_1mm.nii.gz,
    which subcortical-brainnetome_sc uses and which differs at region borders). Its
    subcortical regions 211-246 are named so they can be left out.
    """
    read = lambda p: {int(i): n for i, n in (line.split()[:2] for line in open(p) if line.strip())}
    cortical, subcortical = read(LUTS / "brainnetome.txt"), read(ROOT / "luts/subcortical/brainnetome_sc.txt")
    with tempfile.TemporaryDirectory() as tmp:
        nii = zipfile.ZipFile(SRC / "brainnetome/files/BN_Atlas_for_FSL.zip").extract(
            "Brainnetome/BNA-maxprob-thr0-1mm.nii.gz", tmp)
        return from_volume(nii, {**cortical, **subcortical}, subcortical.values())


ATLASES = {"glasser": glasser, "destrieux": destrieux, "dkt": dkt, "aparc": aparc, "aal3": aal3,
           "brainnetome": brainnetome,
           **{f"schaefer{k}": (lambda k=k: schaefer(k)) for k in (100, 200, 300, 400, 1000)}}
# atlases published with the labels their source has on the medial wall
KEEP_MEDIAL_WALL = {"aparc", "schaefer100", "schaefer200", "schaefer300", "schaefer400", "schaefer1000"}


def build(name, out_root=ROOT / "build"):
    labels, lut = ATLASES[name]()
    # zero everything outside the cortex mask (medial wall)
    if name not in KEEP_MEDIAL_WALL:
        labels[~cortex_mask()] = 0

    out_dir = Path(out_root) / f"cortical-{name}" / name
    if out_dir.parent.exists():
        shutil.rmtree(out_dir.parent)
    out_dir.mkdir(parents=True)
    np.savetxt(out_dir / f"{name}_conte69.csv", labels, fmt="%i")
    # a LUT given as text is written as is
    if not isinstance(lut, str):
        lut = "".join(f"{i}\t{n}\t{r}\t{g}\t{b}\t0\n" for i, n, r, g, b in lut)
    (out_dir / f"{name}_LUT.txt").write_text(lut)
    shutil.copy(ROOT / "licenses/cortical" / f"{name}.md", out_dir / "LICENSE.md")

    ids = [int(line.split()[0]) for line in lut.splitlines() if line.strip()]
    missing = sorted(set(ids) - set(np.unique(labels)))
    print(f"{name}: {len(ids)} regions" + (f", {len(missing)} with no vertices: {missing}" if missing else ""))


if __name__ == "__main__":
    from build_subcortical import parse_args
    names, out = parse_args(sys.argv[1:], ATLASES)
    for name in names:
        build(name, out)
