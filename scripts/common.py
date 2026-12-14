"""Helpers shared by preview.py and overview.py."""
import re
from pathlib import Path

import yabplot as yab

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = [ROOT / "build", ROOT / "preview"]


def check_yabplot():
    print(f"yabplot {yab.__version__} from {Path(yab.__file__).parent}")
    if ROOT.parent / "yabplot" not in Path(yab.__file__).resolve().parents:
        print("WARNING: not the development yabplot next to this repo; old versions lack "
              "arguments used here and download other files (pip install -e ../yabplot)")


def resources(category, only=None):
    """(name, where it comes from, plot arguments) for every resource of a category.

    A resource built locally into build/ or preview/ is used instead of the shipped one.
    """
    local = {}
    for folder in FOLDERS:
        for res in sorted(folder.glob(f"{category}-*")):
            inner = [p for p in res.iterdir() if p.is_dir()]
            local[res.name.split("-", 1)[1]] = (f"{folder.name}/{res.name}", inner[0] if inner else res)
    natural = lambda n: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", n)]
    for name in sorted(set(yab.get_available_resources(category)) | set(local), key=natural):
        if only and name not in only:
            continue
        if name in local:
            where, path = local[name]
            yield name, where, {"custom_atlas_path": str(path)}
        else:
            yield name, "shipped", {"atlas": name}


def regions(category, kw):
    return yab.get_atlas_regions(kw.get("atlas"), category, custom_atlas_path=kw.get("custom_atlas_path"))


def bmesh_paths(name, kw):
    """Left and right surface files of a brain mesh, shipped or local."""
    from yabplot.data import get_surface_paths
    if "atlas" in kw:
        return get_surface_paths(name, "bmesh")
    return [next(Path(kw["custom_atlas_path"]).glob(f"*.{h}.*.surf.gii")) for h in "LR"]
