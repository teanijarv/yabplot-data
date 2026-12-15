# Region lists

The region list of each atlas, one line per region: `ID name` (`aparc` also has its colours,
`ID name R G B 0`). The builders write it into the zip as the atlas's LUT.

yabplot matches list or array data to regions in this line order, so **never reorder the
lines of a released atlas**. Write a new list in the source's own order, and log any added or
removed region in `../CHANGELOG.md`.

- `subcortical/`: one per subcortical atlas. The IDs are the labels in the source volume.
- `cortical/`: only `aparc` and `brainnetome`, whose sources are bare label numbers. The other
  cortical atlases come with a table of names and colours, which the builder uses (see
  `scripts/build_cortical.py`).

Tracts have no list: yabplot orders them by file name.
