WP8.26: Meso's outline editor and charge probe (FR-07, FR-08, FR-13; §5.2.1; QR-16's NOTE on the keyboard; VER-107 (i);
VER-117, new; WB-128, WB-129; the Phase 8 plan's criteria 8 and 18; RUL-8.26-1 to RUL-8.26-3). The
[plan](../docs/plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: `geometry.contour.smooth_vertices`, a Taubin pass over the selected vertices of a loop alone, with the
  other vertices held and the neighbours weighted by the inverse lengths of their edges, so that an evenly spaced
  loop selected whole gives `taubin` and an unevenly spaced run stays where it stands; `isolines`, every
  marching-squares line of an `[z, r]` map at a level, open or closed; and `snap_to_lines`, each point moved to its
  nearest point on those lines.
- **Added**: `geometry.profile.vertices_from_text`, which reads pasted rows of vertices as `profile_from_csv` reads a
  table: a comma, a tab or spaces between numbers, `#` a comment, a first line without a number a header, two
  numbers r and z or three a vertex's number, r and z. Rows that all carry a vertex's number are placed in its order,
  so a copy of a table sorted by r or z reads back as the loop. A line that is none of these refuses the whole text
  and names the line.
- **Added**: `plot.data.ResidueCharges.probe` and `ChargeProbe`: a deposit's volume charge density at a point in e
  nm⁻³, the residues adding most of it with their densities and shares, and the rest as *Others*, which together
  sum to the density.
- **Added**: in `nanopnp gui`, Meso's Outline edits long outlines. Select vertices with a click, Shift and a click,
  Shift+`[` and Shift+`]`, or Shift and a drag; the arrows move every selected vertex. The map's strip holds the
  vertex tools as icons, each named in its tooltip: *Insert vertex*, *Delete vertex*, *Select all*, *Smooth*, *Snap
  to isolevel*, *Align r*, *Align z*, *Paste vertices*, *Undo* and *Redo*; each press is one step of the history.
  *Zoom to* fits the map to the constriction or to a failed check. The *Vertices* table beside *Residues* lists each
  vertex's r and z, typed in their cells, copied by *Copy CSV*, and pasted from a spreadsheet by Ctrl+V. The
  vertex marks are sized to the loop on screen, and the map draws the isolevel's contour in its own colour each time
  a level is written.
- **Added**: in `nanopnp gui`, a probe on Meso's Charge map says the charge density at the point, and *Residues at
  the probe* lists the five residues adding most of it with their shares; *Clear probe* lists every charged residue
  again. Linked, the probe picks its first residue on the molecule.
- **Added**: to the plugin interface, still version 0, a map's marks' `vertices.selected` and `tools`, the writes
  `select`, `shift`, `tool` and `paste`, a map scene's `places`, which the strip lists under *Zoom to*, a table's
  `TableWrites.paste`, which Ctrl+V on the table sends, and a view's `beside: "tab"`, which opens it as a tab of the
  area of the view listed before it.
- **Changed**: Outline's form keeps *Edit outline*, *Seed from map*, the chosen vertex's r and z, *Measure*, the
  edit's name, *Discard edit* and *Save edit*; the vertex tools moved to the map's strip.
- **Changed**: the labels "stages 2 to 4" read "Density and Outline", "Outline, stage 4" reads "Outline", "Picture"
  reads "Map" and "Legs" reads "Conservation checks"; Outline's "Simplification" reads "Tolerance", which its box's
  width no longer cuts short.
- **Fixed**: in Meso, the overlay's *Reset* shows once its level differs from its opening level; a probe on
  Density's section at negative x stays where it is placed; and the deployed charge's drawing says its four steps
  with *Cancel drawing*, says a drawing that ends without its answer stopped, and does not start it again until
  *Cancel drawing* is pressed and the layer chosen again.
- **Fixed**: in `nanopnp gui`, a view's tooltip shown by the pointer hides on Escape wherever the focus is, and a
  table's number boxes hold ten characters under widened text spacing. In a narrow form, a layer's boxes, as every
  row of several fields, start at one edge.
