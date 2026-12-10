WP8.07: Continuum, the second suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-34; QR-13,
QR-16; VER-102 (l); VER-103 (j), (k); VER-105; WB-87 to WB-89; RUL-8.07-1 to RUL-8.07-3; REV-245, REV-262). The
[plan](../docs/plans/phase-8/wp8.07-continuum.md) records the work, [the record of the
measures](../docs/design/audit/wp8.07.json) each mark, and [the audit](../docs/design/audit/wp8.07-criteria.md)
Continuum against WCAG 2.2.

- **Added**: Continuum in `nanopnp gui`. Under each continuum model the project tree lists its three tools, Region,
  Mesh and Exposed values, each row saying whether its part is built, building, not built or blocked, with a bar
  while it builds; a build says "stage k of N", its stage and its start. Region draws the region's domains on its
  (r, z) map, each named inside its area; the membrane's faces, the reservoir's edge and an idealised pore's wall
  are grips, dragged, chosen by `[` and `]` and stepped by the arrows (0.01 nm, 0.1 nm with Shift) or moved by a
  click, each move saved as a typed value and the region rebuilt half a second after the last, a later move
  cancelling that build (RUL-8.07-1). Until a build ends the map draws the outline and the grips from the values.
  Mesh draws the elements by material, SICN or gamma, a probe saying its element's two qualities; *Mesh parts* is
  a table per group, each part's size box in its row and its name a toggle that draws the part (RUL-8.07-2); the
  quality plot is a stepped histogram with the floor's rule, each band a row that outlines its elements. Exposed
  values is as Physics'. What is shown is kept by the server while it runs, shared by every tab.
  `nanopnp gui --classic` keeps today's Continuum.
- **Added**: Continuum's grips have a keyboard path, which closes that gap of QR-16's NOTE in the rebuilt
  workbench.
- **Added**: `nanopnp.plot.data.region_faces(record)`, each named face of a stage-5 region as its closed rings in
  nm, read from the region's own shape. The workbench draws Region's domains from it, where it cut them from the
  outlines before, overshooting the reservoir's edge by five per cent.
- **Added**: SICN and gamma in the glossary.
- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md)): an `Action` may be `primary`,
  drawn in the accent, or `held` with its reason, drawn disabled; a served tool may name a read `states`, which
  returns a `ToolState`, `{state, word}`, by tool id, drawn on the tool's row; a map's marks may list `handles`
  (`HandleMark`), each moved by the write `handle` with `{id, at_nm}`; a plot's series may be drawn as `steps`;
  a form's table may set `folds`, its title a button that folds its rows away; an `Action` may name a `field`,
  drawn as a link that shows that field; a `Note` may hold a `detail`, folded under *Details*. No part of version
  0 breaks.
- **Added**: a gate's error, and the `Refusal` a build reports, carry the check that failed and what it measured,
  `criterion` and `numbers`, for the region's, the wall's and the mesh quality's checks. The region's check that
  the pore lies inside the reservoir now names `geometry.reservoir.radius_nm`.
- **Changed** (development): `render_workbench.py --kit` measures Continuum over `continuum.states.json`; the
  states file's `measures` may name a `grip`, which `frames.cjs` drags to time P2; `shoot.cjs` takes `{focus:
  <selector>}`.
- **Changed**: a build of Continuum's region or mesh that a check stops says so in the workbench's own words: a
  plain title, what is wrong with its numbers rounded, what to change, and a link to that value, the library's
  message folded under *Details* (RUL-8.07-3). It read "Region blocked by a check" over the library's message.
- **Changed**: a form says a held reason once, at its first field or action held for it; the others keep it for a
  screen reader alone. Mesh's part tables and its quality bands fold. A choice with no value reads *Choose one*,
  not "Select an item". A changed value's mark stands centred on its box's line. A name on the (r, z) map that
  would overlap another moves above or below it, with a thin line to its place. Continuum's form no longer
  repeats under *Built over* what the model is built over.
- **Fixed**: Mesh's key names the materials in the domains' order, as Region's does.
- **Fixed**: *Build region* and *Build mesh* give the focus to *Cancel* while they build and take it back; a domain
  picked on Mesh's map is drawn picked there; the cis and trans grips say their labels first; a held choice with no
  value reads *None*; a tool that builds nothing reads with no empty word; a build blocked by a check counts its
  problems at once; a chosen grip's label stays inside the plot, and a grip's segment within it.
