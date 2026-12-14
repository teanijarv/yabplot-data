"""
Build the fs_LR 32k brain meshes and the cortex mask into build/.

Each mesh becomes build/bmesh-<name>/fs_LR.32k.{L,R}.<name>.surf.gii and the mask becomes
build/label-nomedialwall/fs_LR.32k.{L,R}.desc-nomedialwall_dparc.label.gii, each with
a LICENSE.md.

Run with an environment that has nibabel installed:
    python scripts/build_surfaces.py              # all
    python scripts/build_surfaces.py swm nomedialwall
    python scripts/build_surfaces.py --out preview white   # build somewhere other than build/

Sources are read from sources/fs_lr_32/ and sources/nomedialwall/.
"""
import sys
import shutil
from pathlib import Path

import numpy as np
import nibabel as nib

ROOT = Path(__file__).resolve().parent.parent
SURF = ROOT / "sources/fs_lr_32"
MASK = ROOT / "sources/nomedialwall"


def copy_surface(name):
    """An HCP group-average surface from DiedrichsenLab/fs_LR_32, as is."""
    def write(out_dir):
        for h in "LR":
            shutil.copy(SURF / f"fs_LR.32k.{h}.{name}.surf.gii", out_dir)
    return write


def swm(out_dir, depth=1.5):
    """Superficial white matter: the white surface moved depth mm further in, away from the pial."""
    for h in "LR":
        pial = nib.load(SURF / f"fs_LR.32k.{h}.pial.surf.gii").darrays[0].data
        white, faces = (d.data for d in nib.load(SURF / f"fs_LR.32k.{h}.white.surf.gii").darrays)
        inward = white - pial
        coords = white + inward / (np.linalg.norm(inward, axis=1, keepdims=True) + 1e-10) * depth
        img = nib.gifti.GiftiImage(darrays=[
            nib.gifti.GiftiDataArray(coords.astype(np.float32), intent="NIFTI_INTENT_POINTSET"),
            nib.gifti.GiftiDataArray(faces.astype(np.int32), intent="NIFTI_INTENT_TRIANGLE")])
        nib.save(img, out_dir / f"fs_LR.32k.{h}.swm.surf.gii")


def nomedialwall(out_dir):
    """Cortex mask from neuromaps' copy of TemplateFlow tpl-fsLR, renamed only."""
    for h in "LR":
        shutil.copy(MASK / f"tpl-fsLR_den-32k_hemi-{h}_desc-nomedialwall_dparc.label.gii",
                    out_dir / f"fs_LR.32k.{h}.desc-nomedialwall_dparc.label.gii")


# name: (category, builder)
RESOURCES = {
    **{s: ("bmesh", copy_surface(s)) for s in ("inflated", "midthickness", "pial", "very_inflated", "white")},
    "swm": ("bmesh", swm),
    "nomedialwall": ("label", nomedialwall),
}


def build(name, out_root=ROOT / "build"):
    category, write = RESOURCES[name]
    out_dir = Path(out_root) / f"{category}-{name}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    write(out_dir)
    shutil.copy(ROOT / "licenses" / category / f"{name}.md", out_dir / "LICENSE.md")
    print(f"{category}-{name}: {', '.join(sorted(p.name for p in out_dir.iterdir()))}")


if __name__ == "__main__":
    from build_subcortical import parse_args
    names, out = parse_args(sys.argv[1:], RESOURCES)
    for name in names:
        build(name, out)
