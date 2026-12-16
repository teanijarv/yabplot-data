"""
Draw one overview sheet per category of every resource yabplot ships, for the README.

    python scripts/overview.py                  # all sheets
    python scripts/overview.py subcortical      # some of them
    python scripts/overview.py --preview        # also what is only in preview/

Writes overview/<category>.png. A resource built into build/ is drawn instead of the
shipped one, so the sheets show the next release: run this after building it and commit
the sheets with it. Resources only in preview/ are left out unless --preview is given. Use a kernel with the development yabplot installed.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
from matplotlib.colors import ListedColormap

import yabplot as yab
from yabplot.data import get_surface_paths

sys.path.insert(0, str(Path(__file__).parent))
from common import FOLDERS, ROOT, bmesh_meshes, check_yabplot, regions, resources

OUT = ROOT / "overview"
COLS = 3             # tiles per row
TILE = (5.0, 2.3)    # inches per tile: two views side by side and a title
DPI = 100


def bmesh_tile(name, kw, ax, views):
    """A brain mesh, with the medial wall (outside label-nomedialwall) darker."""
    mask = [nib.load(p).darrays[0].data for p in get_surface_paths("nomedialwall", "label")]
    lh, rh = bmesh_meshes(name, kw, mask)
    yab.plot_vertexwise(lh, rh, scalars="cortex", cmap=ListedColormap(["#9a9a9a", "#e2e2e2"]),
                        vminmax=[0, 1], views=views, layout=(1, len(views)), ax=ax)
    return "fs_LR 32k + cerebellum, brainstem" if name.endswith("_cb") else "fs_LR 32k"


# what each sheet shows: plot function, views, extra arguments, and what a region is called
SHEETS = {
    # default style, as most plots look (Schaefer's network colours make its parcels blend)
    "cortical": (yab.plot_cortical, ["left_lateral", "left_medial"], {}, "regions"),
    # without the brain, so small and deep regions are visible
    "subcortical": (yab.plot_subcortical, ["left_lateral", "superior"], {"bmesh": None}, "regions"),
    "tracts": (yab.plot_tracts, ["left_lateral", "superior"], {}, "tracts"),
    "bmesh": (None, ["left_lateral", "left_medial"], {}, None),
}


def sheet(category, folders=(ROOT / "build",)):
    plot, views, extra, unit = SHEETS[category]
    items = list(resources(category, folders=folders))
    rows = int(np.ceil(len(items) / COLS))
    fig, axes = plt.subplots(rows, COLS, figsize=(COLS * TILE[0], rows * TILE[1]), dpi=DPI,
                             squeeze=False)
    for ax, (name, where, kw) in zip(axes.flat, items):
        if plot is None:
            info = bmesh_tile(name, kw, ax, views)
        else:
            plot(**kw, **extra, views=views, layout=(1, len(views)), ax=ax)
            info = f"{len(regions(category, kw))} {unit}"
        ax.set_title(f"{name}  ·  {info}", fontsize=12)
        print(f"{category} {name} ({where}): {info}")
    for ax in axes.flat:
        ax.axis("off")
    for ax in fig.axes:  # colorbars
        if ax not in axes.flat:
            ax.remove()
    fig.tight_layout()
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{category}.png", facecolor="white")
    plt.close(fig)
    print(f"saved {OUT / f'{category}.png'}")


if __name__ == "__main__":
    check_yabplot()
    args = [a for a in sys.argv[1:] if a != "--preview"]
    folders = FOLDERS if "--preview" in sys.argv else (ROOT / "build",)
    for category in args or SHEETS:
        sheet(category, folders)
