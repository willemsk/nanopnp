---
id: REV-8.05-1
title: The mesh map tells its materials apart by colour alone (WCAG 2.2 1.4.1)
area: interface
severity: medium
status: fixed
ruling: 'the author, 8 December 2026: "Recommended option, but you should be able to hide the label." The map names each material inside it, a layer the Layers toggle hides; fixed in WP8.05 item 8'
---

# REV-8.05-1: The mesh map tells its materials apart by colour alone

Found by K4's walk of the shared views ([the walk](../../design/audit/wp8.05-criteria.md), row 1.4.1). The map of the
Conditions plane with its mesh (`gallery:mesh`, `views:map?mesh=true&source=gallery%2Fplane`) fills each cell by its
material, a `cells` layer with a `palette` and a `legend`, and the column lists the three as a swatch and a name
(`web/plugins/views/map/furniture.ts:249-259`). Nothing on the map names a region: no label, pattern or readout says
which cells are protein and which membrane. The colours are `plane.py`'s `MATERIAL_COLOURS`: electrolyte
`rgb(168 207 230)`, protein `rgb(217 146 91)`, membrane `rgb(184 176 126)`, the same in both themes. Protein and
membrane differ by 1.16:1 in luminance, and under a simulated deuteranopia (Machado 2009, full severity) they become
`rgb(184 168 91)` and `rgb(188 176 128)`, nearly one colour. A reader who cannot tell them apart cannot tell which
side of the pore wall is the protein. The plane without its mesh draws the regions as outlines alone and conveys
nothing by colour.

*Recommendation:* name each material on the map. Either the scene adds a `labels` layer with each domain's name at
a point inside it (`gui/web/plane.py`'s `physics_plane`, beside its parameter labels, `_labels`), which the map already
draws; or the map's readout names the material under the pointer and under a key-placed probe, by finding the cell
that holds the point (a search over the `cells` layer's triangles, `map/view.ts`'s `hover`). The first serves a
reader without a pointer as well and touches one server function; the second is about 25 lines in the map. Either is
more than a small edit to the views, so it is left to the package's author.

*Resolution.* The author chose the first, with the names hideable. `physics_plane`'s Conditions plane with its mesh,
generated or supplied, adds a layer *Material names* (`gui/web/plane.py`, `material_names`): each material's name at
the centre of its element farthest from the other materials' elements and from the view's edges. The map draws it as
labels, and the Layers section of the properties pane turns it off like any other layer. Today's Conditions view
(`assets/plane.js`) leaves the layer out and keeps its legend.
