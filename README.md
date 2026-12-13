# yabplot-data

Atlases, tracts and brain meshes for [yabplot](https://github.com/teanijarv/yabplot).
The files are zips attached to the [releases](https://github.com/teanijarv/yabplot-data/releases)
of this repository. yabplot downloads each zip the first time it is needed and checks it
against the hash in its `yabplot/data/registry.txt`.

## Rules

1. **Never replace or delete a file in a published release.** Released yabplot versions
   pin the hash of every file, so a replaced file breaks them.
2. **A changed or new file goes into a new release** (`v2`, `v3`, ...). The file keeps its
   name; only its hash and URL change in the registry.
3. **Keep the region order of an existing atlas.** For subcortical atlases and tracts,
   yabplot matches array data to regions in the line order of the LUT file, so adding,
   removing or reordering regions changes what users' arrays mean.

## Zip layout

`<category>-<name>.zip` holds one folder with the files, e.g. `subcortical-aseg.zip`
holds `aseg/*.vtk` and `aseg/atlas_LUT.txt`. Categories are `cortical`, `subcortical`,
`tracts`, `bmesh` and `label`. The name after the category is what users pass to
yabplot (`atlas='aseg'`).

## Adding or updating a resource

1. Put the resource folder in `build/`, e.g. `build/subcortical-myatlas/myatlas/...`.
   Subcortical atlases can be rebuilt from their source volumes with
   `python scripts/build_subcortical.py` (sources and LUTs: `scripts/`, `luts/`).
2. `python scripts/package.py v2` zips `build/*` into `dist/` and writes `dist/registry.txt`.
3. Create the release and upload: `gh release create v2 --repo teanijarv/yabplot-data --notes "..."`,
   then `python scripts/package.py v2 --upload` (or `gh release upload v2 dist/*.zip`).
4. Copy the lines from `dist/registry.txt` into yabplot's `yabplot/data/registry.txt`,
   replacing the lines with the same file name, and add new ones.
5. Check the downloads: delete the changed resources from the download cache
   (`~/Library/Caches/yabplot` on macOS, see `pooch.os_cache("yabplot")`) and plot each one.

Run the scripts with an environment that has yabplot installed.

## History

- `v1`: all files used by yabplot 0.7.0. Moved from OSF unchanged, except the
  subcortical atlases, which were rebuilt with volume-keeping smoothing (regions no
  longer shrink). yabplot 0.6 and earlier still download from OSF.
