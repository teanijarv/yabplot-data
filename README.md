# yabplot-data

Atlases, tracts and brain meshes for [yabplot](https://github.com/teanijarv/yabplot).
The files are zips attached to the [releases](https://github.com/teanijarv/yabplot-data/releases)
of this repository. yabplot downloads each zip the first time it is needed and checks it
against the hash in its `yabplot/data/registry.txt`.

## What's in it

The name above each picture is what you pass to yabplot, e.g.
`yab.plot_subcortical(atlas='aan')`. Where each one comes from, its licence and the paper
to cite are in `sources/README.md` and `licenses/`, and in the `LICENSE.md` inside each zip.

<details open><summary><b>Cortical atlases</b> (<code>plot_cortical</code>)</summary>

![cortical atlases](overview/cortical.png)
</details>

<details open><summary><b>Subcortical, cerebellar and brainstem atlases</b> (<code>plot_subcortical</code>), shown without the brain</summary>

![subcortical atlases](overview/subcortical.png)
</details>

<details open><summary><b>Tracts</b> (<code>plot_tracts</code>)</summary>

![tracts](overview/tracts.png)
</details>

<details open><summary><b>Brain meshes</b> (<code>bmesh=</code>), medial wall in darker grey</summary>

![brain meshes](overview/bmesh.png)
</details>

## Rules

1. **Never replace or delete a file in a published release.** Released yabplot versions
   pin the hash of every file, so a replaced file breaks them.
2. **A changed or new file goes into a new release** (`v2`, `v3`, ...). The file keeps its
   name; only its hash and URL change in the registry.
3. **Never reorder the regions of an existing atlas.** yabplot matches list or array data
   to regions by position: the line order of the LUT for cortical and subcortical atlases,
   alphabetical file names for tracts. Keep a LUT in the source atlas's own order. Adding
   or removing a region changes how many values array input needs (yabplot refuses arrays
   of the wrong length), so do it only on purpose and say so in `CHANGELOG.md`.

## Zip layout

`<category>-<name>.zip` holds one folder with the files, e.g. `subcortical-aseg.zip`
holds `aseg/*.vtk` and `aseg/atlas_LUT.txt`. Categories are `cortical`, `subcortical`,
`tracts`, `bmesh` and `label`. The name after the category is what users pass to
yabplot (`atlas='aseg'`).

## From source to zip

Everything a published zip is made from lives here:

- `sources/<atlas>/`: the original files, as downloaded, one folder per source atlas (one
  source can give several resources: `sources/aal3` gives `cortical-aal3` and
  `subcortical-aal3`). `sources/README.md` says where each came from, and
  `sources/SHA256SUMS` has their hashes. Sources too big for git (the HCP1065 tracts, the
  Lv 2022 FOD template, the BundleSeg atlas, and the transforms made from them) or whose
  terms don't allow redistribution (Brainnetome, MuSus-100) are linked instead: their
  folder's `README.md` gives the URL and hashes, and the download goes into its git-ignored
  `files/` folder.
- `luts/<category>/<name>.txt`: region lists we wrote (names, IDs, order), see
  `luts/README.md`.
- `licenses/<category>/<name>.md`: licence and paper to cite, copied into the zip as
  `LICENSE.md`. Add one for every new resource. A resource made from several sources joins
  theirs (`bmesh-pial_cb` gets `pial.md` and `cerebellum_brainstem.md`).
- `scripts/build_<kind>.py`: one per kind, `build_cortical.py`, `build_subcortical.py`,
  `build_tracts.py` and `build_surfaces.py` (bmesh and label). Each takes resource names
  and `--out DIR` (default `build/`).

Subcortical meshes are made by yabplot's `build_subcortical_atlas`, and cortical atlases
projected from a volume (`aal3`, `brainnetome`) by its `build_cortical_atlas`, so they
depend on the yabplot version that builds them: v2's were built with yabplot 0.7.0. Every
v2 resource rebuilds byte-identically from these with that version, and so does every v1
resource that v2 doesn't replace. v2 replaces all the tracts: v1's `tracts-hcp1065_*` were
sampled without a seed (v1's streamlines are an exact subset of the source) and v1's
`tracts-xtract_*` were HCP1065 streamlines cut to a warped XTRACT mask that is lost. In v2
every tract atlas is in MNI152NLin6Asym, the space of the brain meshes: hcp1065 is moved
there from ICBM 2009a, xtract is tracked anew from the XTRACT protocols, and bundleseg is
new. They rebuild byte-identically from the transforms whose hashes are in their source
READMEs (see `build_tracts.py`).

yabplot's builders are kept general, for any user's atlas. Fixes for one atlas live
here instead: in `build_subcortical.py`, `PREP` holds steps a source needs first
(splitting bilateral labels, removing stray voxels, cleaning Brainnetome's ragged label
borders) and `TOO_SMALL` holds regions left out because they are only scattered voxels.
`GROUPS` says which regions are parts of one structure (the thalamic nuclei, the cerebellar
lobules, the parts of a Tian region): yabplot meshes them together (`groups=`), so
neighbouring regions share their walls instead of each being rounded off on its own.
In `build_cortical.py`, `KEEP_MEDIAL_WALL` lists atlases whose source labels some medial
wall vertices, kept as v1 had them.

## Adding or updating a resource

1. Empty `build/`, then build only the resources for this release into it, e.g.
   `python scripts/build_subcortical.py tian2020_s1`. To try something without touching
   `build/`, use `--out preview`.
2. Look at them: `scripts/preview.py` plots everything in `build/` and `preview/` (run it
   cell by cell in VS Code or Jupyter, or as a script to save PNGs to `preview/png/`).
3. Redraw the overview pictures with `python scripts/overview.py` (it uses `build/` too)
   and commit them with the release.
4. Write the release's section in `CHANGELOG.md`: what is new, what changed, and anything
   that breaks list or array input.
5. `python scripts/package.py v2` zips `build/*` into `dist/v2/` and writes `dist/v2/registry.txt`.
6. Create the release and upload, with the release's `CHANGELOG.md` section as the notes:
   `gh release create v2 dist/v2/*.zip --repo teanijarv/yabplot-data --notes "..."`.
7. Copy the lines from `dist/v2/registry.txt` into yabplot's `yabplot/data/registry.txt`,
   replacing the lines with the same file name, and add new ones. The other lines keep
   pointing at older releases.
8. Check the downloads: delete the changed resources from the download cache
   (`~/Library/Caches/yabplot` on macOS, see `pooch.os_cache("yabplot")`) and plot each one.

Run the scripts with an environment that has yabplot installed.

## Changes

What changes between releases, and what can break for users, is in `CHANGELOG.md`.
