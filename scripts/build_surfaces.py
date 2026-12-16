"""
Build the fs_LR 32k brain meshes and the cortex mask into build/.

Each mesh becomes build/bmesh-<name>/fs_LR.32k.{L,R}.<name>.surf.gii and the mask becomes
build/label-nomedialwall/fs_LR.32k.{L,R}.desc-nomedialwall_dparc.label.gii, each with
a LICENSE.md.

Each mesh also has a version with the cerebellum and brainstem, build/bmesh-<name>_cb/:
the same two cortex files plus cerebellum_brainstem.{L,R}.<name>.surf.gii, each the left or
right half of the cerebellum and of the brainstem (two closed meshes in one file), made from
FreeSurfer's aseg (the volume subcortical-aseg is made from, in MNI152NLin6Asym like the
cortex) and the diedrichsen2009 lobules. pial, midthickness, white and swm share the same
ones; the inflated ones are rounder. See cerebellum_brainstem().

Run with an environment that has yabplot installed:
    python scripts/build_surfaces.py              # all
    python scripts/build_surfaces.py swm nomedialwall
    python scripts/build_surfaces.py --out preview white   # build somewhere other than build/

Sources are read from sources/fs_lr_32/, sources/nomedialwall/, sources/aseg/ and
sources/diedrichsen2009/.
"""
import sys
import shutil
import functools
from pathlib import Path

import numpy as np
import nibabel as nib
import pyvista as pv
from scipy import ndimage
from skimage import measure
from yabplot.utils import restore_volume

ROOT = Path(__file__).resolve().parent.parent
SURF = ROOT / "sources/fs_lr_32"
MASK = ROOT / "sources/nomedialwall"
ASEG = ROOT / "sources/aseg/aseg.nii.gz"


def copy_surface(name):
    """An HCP group-average surface from DiedrichsenLab/fs_LR_32, as is."""
    def write(out_dir):
        for h in "LR":
            shutil.copy(SURF / f"fs_LR.32k.{h}.{name}.surf.gii", out_dir)
    return write


def save_gii(coords, faces, path):
    img = nib.gifti.GiftiImage(darrays=[
        nib.gifti.GiftiDataArray(np.asarray(coords, np.float32), intent="NIFTI_INTENT_POINTSET"),
        nib.gifti.GiftiDataArray(np.asarray(faces, np.int32), intent="NIFTI_INTENT_TRIANGLE")])
    nib.save(img, path)


def swm(out_dir, depth=1.5):
    """Superficial white matter: the white surface moved depth mm further in, away from the pial."""
    for h in "LR":
        pial = nib.load(SURF / f"fs_LR.32k.{h}.pial.surf.gii").darrays[0].data
        white, faces = (d.data for d in nib.load(SURF / f"fs_LR.32k.{h}.white.surf.gii").darrays)
        inward = white - pial
        coords = white + inward / (np.linalg.norm(inward, axis=1, keepdims=True) + 1e-10) * depth
        save_gii(coords, faces, out_dir / f"fs_LR.32k.{h}.swm.surf.gii")


def nomedialwall(out_dir):
    """Cortex mask from neuromaps' copy of TemplateFlow tpl-fsLR, renamed only."""
    for h in "LR":
        shutil.copy(MASK / f"tpl-fsLR_den-32k_hemi-{h}_desc-nomedialwall_dparc.label.gii",
                    out_dir / f"fs_LR.32k.{h}.desc-nomedialwall_dparc.label.gii")


# cerebellum and brainstem, from FreeSurfer aseg labels and the diedrichsen2009 lobules
CEREBELLUM = [7, 8, 46, 47]   # left/right cerebellum white matter and cortex
BRAINSTEM = 16
VENTRAL_DC = [28, 60]
DIEDRICHSEN = ROOT / "sources/diedrichsen2009/atl-Anatom_space-MNI_dseg.nii.gz"
# The midbrain-diencephalon border: the plane through the posterior commissure and the caudal
# edge of the mammillary bodies, square to the midsagittal plane (MNI152NLin6Asym mm).
PC = np.array([0., -26., 0.])    # behind aseg's third-ventricle back wall (y = -25 at z = -1..2),
                                 # between the pineal recess above and the aqueduct below
MB = np.array([0., -11., -14.])  # caudal edge of CIT168's mammillary nucleus (sources/cit168)
BLUR = {"inflated": 3.0, "very_inflated": 6.0}   # voxels (mm); 1 for the others
GAP = 0.2      # how much stronger a part's blurred mask must be than a neighbour's to claim a point
CLEAR = 1.0    # mm the cerebellum keeps from the pial cortex (non-inflated)
SHARE = 0.5    # fraction of the gap to the pial that the cerebellum's top takes
SPREAD = 4.0   # mm, smoothing of that displacement
DEPTH = 3.0    # mm, depth of the grooves between diedrichsen2009 lobules


@functools.lru_cache(maxsize=None)
def _grid():
    """aseg cropped around the cerebellum and brainstem with a 25 mm margin, its affine, and
    the world coordinates of its voxels, with the midbrain relabelled as brainstem.

    aseg stops its brainstem label below the front of the upper midbrain: the substantia nigra,
    red nucleus, VTA and cerebral peduncles are labelled ventral DC, with the hypothalamus and
    subthalamic nucleus. Ventral DC voxels below and behind the PC-MB plane, no wider than aseg's
    own brainstem above z = -15 (wider is optic tract and lateral geniculate) and connected to
    the brainstem, become brainstem.
    """
    img = nib.load(ASEG)
    lab = np.asarray(img.dataobj)
    b = np.argwhere(np.isin(lab, CEREBELLUM + [BRAINSTEM]))
    lo, hi = b.min(0) - 25, b.max(0) + 26
    lab = lab[tuple(slice(a, c) for a, c in zip(lo, hi))].copy()
    affine = img.affine.copy()
    affine[:3, 3] = nib.affines.apply_affine(img.affine, lo)
    world = nib.affines.apply_affine(affine, np.indices(lab.shape).reshape(3, -1).T)

    stem = world[(lab == BRAINSTEM).ravel()]
    width = np.abs(stem[stem[:, 2] > -15, 0]).max()
    n = np.cross([1., 0, 0], MB - PC)
    below = ((world - PC) @ n < 0).reshape(lab.shape)
    narrow = (np.abs(world[:, 0]) <= width).reshape(lab.shape)
    candidate = np.isin(lab, VENTRAL_DC) & below & narrow
    pieces, _ = ndimage.label(candidate | (lab == BRAINSTEM))
    lab[candidate & np.isin(pieces, np.unique(pieces[lab == BRAINSTEM]))] = BRAINSTEM
    return lab, affine, world


def _lobules():
    """diedrichsen2009 labels on the aseg grid (both are MNI152NLin6Asym)."""
    lab, affine, _ = _grid()
    img = nib.load(DIEDRICHSEN)
    m = np.linalg.inv(img.affine) @ affine
    return ndimage.affine_transform(np.asarray(img.dataobj).astype(np.int16), m[:3, :3], m[:3, 3],
                                    output_shape=lab.shape, order=0)


def _envelope():
    """The cerebellum: aseg's cerebellum or any diedrichsen2009 label, but not brainstem."""
    lab = _grid()[0]
    return (np.isin(lab, CEREBELLUM) | (_lobules() > 0)) & (lab != BRAINSTEM)


def _fine(f):
    """A field on a grid of half the voxel size (same origin)."""
    return ndimage.zoom(f, [(2 * n - 1) / n for n in f.shape], order=1)


@functools.lru_cache(maxsize=None)
def _pial():
    """The non-medial-wall pial cortex of both hemispheres, as one mesh."""
    keep = []
    for h in "LR":
        v, f = (d.data for d in nib.load(SURF / f"fs_LR.32k.{h}.pial.surf.gii").darrays)
        m = pv.PolyData(v.astype(float), np.column_stack((np.full(len(f), 3), f)).ravel())
        k = nib.load(MASK / f"tpl-fsLR_den-32k_hemi-{h}_desc-nomedialwall_dparc.label.gii").darrays[0].data > 0
        keep.append(m.extract_cells(np.flatnonzero(k[f].all(1))).extract_surface(algorithm="dataset_surface"))
    return pv.merge(keep).extract_surface(algorithm="dataset_surface")


def _distance(points, mesh):
    _, closest = mesh.find_closest_cell(points, return_closest_point=True)
    return np.linalg.norm(closest - points, axis=1)


def _pial_distance(envelope):
    """mm from each voxel centre to the pial, exact within 10 voxels of the cerebellum."""
    lab, _, world = _grid()
    d = np.full(lab.shape, 99.)
    near = ndimage.binary_dilation(envelope, iterations=10)
    d[near] = _distance(world[near.ravel()], _pial())
    return d


def _room(near, stem):
    """[mm left to the pial limit, mm outside the brainstem mesh (exact within 5 mm of it)]."""
    lab, _, world = _grid()
    solid = lab == BRAINSTEM
    d = np.where(solid, -9., 9.)
    band = ndimage.binary_dilation(solid, iterations=5) & ~ndimage.binary_erosion(solid, iterations=4)
    d[band] = pv.PolyData(world[band.ravel()]).compute_implicit_distance(stem)["implicit_distance"]
    return [near - CLEAR, d]


def _halfway(parts):
    """Displacement field (mm, 3 x grid) that takes SHARE of the gap to the pial where the
    cerebellum faces it (times the cosine of how directly), smoothed by SPREAD mm."""
    lab, affine, _ = _grid()
    num, den = np.zeros((3, *lab.shape)), np.zeros(lab.shape)
    for k, m in parts.items():
        if k[1] != "cerebellum":
            continue
        m = m.compute_normals(auto_orient_normals=True, cell_normals=False)
        _, c = _pial().find_closest_cell(m.points, return_closest_point=True)
        v = c - m.points
        gap = np.linalg.norm(v, axis=1)
        facing = np.clip(np.einsum("ij,ij->i", v, m.point_normals) / gap, 0, 1)
        disp = (SHARE * facing)[:, None] * v
        ijk = np.rint(nib.affines.apply_affine(np.linalg.inv(affine), m.points + disp)).astype(int)
        np.add.at(den, tuple(ijk.T), 1)
        for a in range(3):
            np.add.at(num[a], tuple(ijk.T), disp[:, a])
    g = lambda q: ndimage.gaussian_filter(q, SPREAD, truncate=6)
    return np.stack([g(q) for q in num]) / (g(den) + 1e-9)


def _grooves(envelope):
    """On the fine grid: 1 at the borders between diedrichsen2009 lobules near the surface,
    fading to 0 at DEPTH mm in. The vermis joins its hemisphere lobule, so the grooves follow
    the fissures, not the vermis edge."""
    lob = _lobules()
    lob[lob > 28] = 0   # lobules only, not the nuclei
    idx = ndimage.distance_transform_edt(lob == 0, return_indices=True, return_distances=False)
    lob = lob[tuple(idx)]
    fissure = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 4, 9: 4, 10: 4, 11: 5, 12: 5, 13: 5,
               14: 6, 15: 6, 16: 6, 17: 7, 18: 7, 19: 7, 20: 8, 21: 8, 22: 8, 23: 9, 24: 9, 25: 9,
               26: 10, 27: 10, 28: 10}
    lob = np.vectorize(lambda i: fissure.get(int(i), 0))(lob)
    fields = [ndimage.gaussian_filter((lob == i).astype(float), 1.5) for i in range(1, 11)]
    margin = np.sort(np.stack([_fine(f) for f in fields]), axis=0)
    border = np.clip(1 - 2 * (margin[-1] - margin[-2]), 0, 1)
    return border * np.clip(1.5 - _fine(ndimage.distance_transform_edt(envelope)) / DEPTH, 0, 1)


def _solve(fields, k, volume=None, level=None, affine=None, limits=None, stem=None, smooth_i=30):
    """One part as a closed mesh: where its field beats `level` and every other part by GAP.

    Give the volume to keep (the level is found by bisection) or the level. limits = _room():
    the part stays where both are positive; smoothing rounds the result, so each limit is
    raised in 0.25 steps until it holds.
    """
    affine = _grid()[1] if affine is None else affine
    f = fields[k]
    rival = np.max([g for j, g in fields.items() if j != k], 0) + GAP
    margin = [0., 0.]
    while True:
        wall = -9. if limits is None else 4 * np.clip(np.maximum(margin[0] - limits[0], margin[1] - limits[1]), -1, 1)

        def at(lev):
            v, t, _, _ = measure.marching_cubes(f - np.maximum(np.maximum(rival, lev), lev + wall), 0,
                                                method="lorensen")
            return pv.PolyData(nib.affines.apply_affine(affine, v), np.column_stack((np.full(len(t), 3), t)).ravel())
        lev = level
        if lev is None:
            lo, hi = 1e-3, f.max() * .999
            for _ in range(12):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if abs(at(mid).volume) > volume else (lo, mid)
            lev = (lo + hi) / 2
        m = at(lev).connectivity("largest").clean()
        m.clear_data()
        m = restore_volume(m.smooth(n_iter=smooth_i, relaxation_factor=.5), volume or abs(m.volume))
        if limits is None:
            return m, lev
        bad = [_distance(_pial().points, m).min() < CLEAR,
               m.compute_implicit_distance(stem)["implicit_distance"].min() < -.1]
        if not any(bad) or max(margin) >= 2:
            m.clear_data()
            return m, lev
        margin = [a + .25 * b for a, b in zip(margin, bad)]


def _thin(m, n_points):
    """Decimate to n_points or somewhat fewer: the first reduction that leaves the mesh closed.
    Stray line or point cells that clean() can leave are dropped first."""
    if not m.is_all_triangles:
        t = m.triangulate()
        m = pv.PolyData(t.points, t.faces).clean()
    for r in np.arange(max(0, 1 - n_points / m.n_points), .9, .05):
        d = m.decimate(r)
        if d.is_manifold:
            return d
    raise RuntimeError("no reduction leaves the mesh closed")


def _parts(cerebellum, surface="pial", disp=None, groove=None):
    """The four parts {(side, "cerebellum" | "brainstem"): mesh} for a cerebellum mask.

    Each part is its mask on its side of x = 0 (the x = 0 voxels count half to each side),
    blurred, and drawn at the level that keeps its volume; a part only claims points where its
    blurred mask is also GAP above every other part's, so the parts meet with a narrow gap.
    The brainstem is drawn first; for pial the cerebellum then stays CLEAR mm from the cortex
    and outside the brainstem. disp (from _halfway) and groove (from _grooves) change the
    cerebellum fields, which are then drawn again at the same levels.
    """
    lab, affine, world = _grid()
    x = world[:, 0].reshape(lab.shape)
    side = {"L": (x < 0) + .5 * (x == 0), "R": (x > 0) + .5 * (x == 0)}
    masks = {(h, p): m * side[h] for h in "LR" for p, m in (("cerebellum", cerebellum), ("brainstem", lab == BRAINSTEM))}
    fields = {k: ndimage.gaussian_filter(m.astype(float), BLUR.get(surface, 1.0)) for k, m in masks.items()}
    near = _pial_distance(cerebellum) if surface == "pial" else None
    out, levels = {}, {}
    for h in "LR":
        k = (h, "brainstem")
        out[k], levels[k] = _solve(fields, k, volume=masks[k].sum())
    for h in "LR":
        k, stem = (h, "cerebellum"), out[h, "brainstem"]
        out[k], levels[k] = _solve(fields, k, volume=masks[k].sum(), stem=stem,
                                   limits=None if near is None else _room(near, stem))
    if disp is None and groove is None:
        return out
    if disp is not None:
        c = np.indices(lab.shape).astype(float) - np.tensordot(np.linalg.inv(affine[:3, :3]), disp, 1)
        fields = {k: ndimage.map_coordinates(f, c, order=1) if k[1] == "cerebellum" else f for k, f in fields.items()}
    fine_affine = affine
    if groove is not None:
        fine_affine = affine @ np.diag([.5, .5, .5, 1])
        if disp is not None:   # the grooves move with the surface
            groove = ndimage.map_coordinates(groove, 2 * np.stack([_fine(q) for q in c]), order=1)
        fields = {k: _fine(f) - (groove if k[1] == "cerebellum" else 0) for k, f in fields.items()}
    for k in fields:
        if k[1] == "cerebellum":
            n_before, stem = out[k].n_points, out[k[0], "brainstem"]
            out[k], _ = _solve(fields, k, level=levels[k], affine=fine_affine, stem=stem,
                               limits=[_fine(q) if groove is not None else q for q in _room(near, stem)])
            if groove is not None:
                out[k] = _thin(out[k], 2 * n_before)
    return out


@functools.lru_cache(maxsize=None)
def cerebellum_brainstem(surface):
    """The left and right halves of the cerebellum and of the brainstem, as four closed meshes.

    The cerebellum is aseg's cerebellum together with the diedrichsen2009 lobules (aseg stops
    0.4-1.1 mm inside the template's edge at the back, sides and bottom, where the lobule
    atlas reaches it). The brainstem is aseg's brainstem with the midbrain added (_grid).

    pial, midthickness, white and swm share one version (they differ in which layer of the
    cortical sheet they show, which the cerebellum and brainstem as context have no use for):
    its top is moved halfway towards the fs_LR pial where it faces it, since the fs_LR group
    average cortex sits higher above the cerebellum than any single brain's does, and it has
    grooves where the diedrichsen2009 lobules meet. The inflated and very_inflated versions
    are blurred more, so they round off like the cortex, with no move or grooves.
    """
    key = surface if surface in BLUR else "pial"
    if key != surface:
        return cerebellum_brainstem(key)
    envelope = _envelope()
    if surface in BLUR:
        return _parts(envelope, surface)
    return _parts(envelope, disp=_halfway(_parts(envelope)), groove=_grooves(envelope))


def clear_of_cortex(mesh, surface, clearance=1.0, step=0.5):
    """How far down, in steps, a mesh must move to be `clearance` mm from the cortex of a surface.

    The medial wall (outside nomedialwall) is left out: it is no cortex, and the brainstem
    rightly reaches into it.
    """
    cortex = []
    for h in "LR":
        verts = nib.load(SURF / f"fs_LR.32k.{h}.{surface}.surf.gii").darrays[0].data
        keep = nib.load(MASK / f"tpl-fsLR_den-32k_hemi-{h}_desc-nomedialwall_dparc.label.gii").darrays[0].data > 0
        cortex.append(verts[keep])
    cortex = pv.PolyData(np.vstack(cortex).astype(float))
    shift = 0.0
    while cortex.compute_implicit_distance(mesh.translate((0, 0, -shift), inplace=False))["implicit_distance"].min() < clearance:
        shift += step
    return shift


def with_cerebellum(surface):
    """The cortex as in bmesh-<surface>, plus the left and right cerebellum + brainstem halves.

    The inflated cortex bulges into the space under the occipital lobe, so with the inflated
    surfaces the cerebellum and brainstem are moved down until they clear it.
    """
    def write(out_dir):
        (swm if surface == "swm" else copy_surface(surface))(out_dir)
        parts = cerebellum_brainstem(surface)
        if surface in BLUR:
            shift = clear_of_cortex(pv.merge(list(parts.values())), surface)
            parts = {k: m.translate((0, 0, -shift), inplace=False) for k, m in parts.items()}
            print(f"  {surface}: cerebellum and brainstem moved {shift} mm down")
        for h in "LR":
            half = pv.merge([parts[h, "cerebellum"], parts[h, "brainstem"]], merge_points=False)
            save_gii(half.points, half.faces.reshape(-1, 4)[:, 1:],
                     out_dir / f"cerebellum_brainstem.{h}.{surface}.surf.gii")
    return write


SURFACES = ("inflated", "midthickness", "pial", "swm", "very_inflated", "white")

# name: (category, builder, licence files joined into LICENSE.md)
RESOURCES = {
    **{s: ("bmesh", copy_surface(s), [s]) for s in SURFACES if s != "swm"},
    "swm": ("bmesh", swm, ["swm"]),
    **{f"{s}_cb": ("bmesh", with_cerebellum(s), [s, "cerebellum_brainstem"]) for s in SURFACES},
    "nomedialwall": ("label", nomedialwall, ["nomedialwall"]),
}


def build(name, out_root=ROOT / "build"):
    category, write, licences = RESOURCES[name]
    out_dir = Path(out_root) / f"{category}-{name}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    write(out_dir)
    texts = [(ROOT / "licenses" / category / f"{lic}.md").read_text() for lic in licences]
    (out_dir / "LICENSE.md").write_text("\n---\n\n".join(texts))
    print(f"{category}-{name}: {', '.join(sorted(p.name for p in out_dir.iterdir()))}")


if __name__ == "__main__":
    from build_subcortical import parse_args
    names, out = parse_args(sys.argv[1:], RESOURCES)
    for name in names:
        build(name, out)
