"""
Look at every resource yabplot ships, before releasing a change.

It shows each resource in yabplot's registry (downloaded as users get it). A resource
built locally into build/ or preview/ is shown instead of the shipped one, and new
ones there are added, so you see what users will get after the next release.

Run it cell by cell (the # %% markers) in VS Code or Jupyter to see the plots inline,
or as a script to save one PNG per resource into preview/png/:
    python scripts/preview.py

Use a kernel with the development yabplot installed (pip install -e ../yabplot), so the
registry and plotting are the ones being released.
"""
# %%
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import nibabel as nib
import yabplot as yab
from yabplot.data import get_surface_paths
from yabplot.utils import load_gii2pv

# common.py sits next to this file (an interactive window may start in the repo root)
sys.path.insert(0, str(Path(__file__).parent) if "__file__" in globals() else "scripts")
from common import ROOT, bmesh_paths, check_yabplot, regions
from common import resources as _resources

check_yabplot()
# as a script, save PNGs here instead of showing them
SAVE = ROOT / "preview/png" if __name__ == "__main__" and "ipykernel" not in sys.modules else None
# 'matplotlib' for static views, 'interactive' to rotate one at a time
DISPLAY = "matplotlib"
# names to show, e.g. ["aan", "tian2020_s1"]; None shows all
ONLY = None
# the tracts are slow to draw; set to False to skip them
TRACTS = True


def resources(category):
    return _resources(category, ONLY)


def show(name, plot, **kwargs):
    """Run one plot, saving it as preview/png/<name>.png when run as a script."""
    if SAVE:
        SAVE.mkdir(parents=True, exist_ok=True)
        kwargs["export_path"] = str(SAVE / f"{name}.png")
    out = plot(display_type=DISPLAY, **kwargs)
    if SAVE:
        plt.close("all")
    else:
        plt.show()
    return out


# %% subcortical: in the brain, then a close-up without it to see small regions
for name, where, kw in resources("subcortical"):
    names = regions("subcortical", kw)
    print(f"subcortical {name} ({where}): {len(names)} regions\n  {', '.join(names)}")
    show(f"subcortical-{name}", yab.plot_subcortical, **kw)
    show(f"subcortical-{name}_closeup", yab.plot_subcortical, bmesh=None, **kw)

# %% cortical
for name, where, kw in resources("cortical"):
    print(f"cortical {name} ({where}): {len(regions('cortical', kw))} regions")
    show(f"cortical-{name}", yab.plot_cortical, **kw)

# %% tracts
for name, where, kw in resources("tracts") if TRACTS else []:
    names = regions("tracts", kw)
    print(f"tracts {name} ({where}): {len(names)} tracts\n  {', '.join(names)}")
    show(f"tracts-{name}", yab.plot_tracts, **kw)

# %% brain meshes, coloured by the cortex mask (label-nomedialwall), so holes, flipped
# parts or a misaligned mask stand out
mask = [nib.load(p).darrays[0].data for p in get_surface_paths("nomedialwall", "label")]
for name, where, kw in resources("bmesh"):
    lh, rh = (load_gii2pv(str(p)) for p in bmesh_paths(name, kw))
    lh["cortex"], rh["cortex"] = mask
    print(f"bmesh {name} ({where}): {lh.n_points} + {rh.n_points} vertices")
    show(f"bmesh-{name}", yab.plot_vertexwise, lh=lh, rh=rh, scalars="cortex", cmap="viridis")
