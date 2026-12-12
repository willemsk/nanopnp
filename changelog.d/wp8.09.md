WP8.09: Meso, the fourth suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-33, FR-34; QR-13,
QR-16; VER-102 (n), (o); VER-103 (n) to (p); VER-106 (m); VER-107; WB-93 to WB-97; RUL-8.09-1 to RUL-8.09-5; REV-266,
REV-274, REV-8.08-2, REV-8.09-2, REV-8.09-3). The [plan](../docs/plans/phase-8/wp8.09-meso.md) records the work, [the
record of the measures](../docs/design/audit/wp8.09.json) each mark, and [the audit](../docs/design/audit/wp8.09-criteria.md)
Meso against WCAG 2.2.

- **Added**: Meso in `nanopnp gui`. Under each continuum model the project tree lists its three tools, Density,
  Outline and Charge map, each building row saying whether its part is built. The three share *Structure*, the
  molecule side on with its near half cut away, *Map*, the (r, z) map at its right, and *Residues*, a table under the
  molecule (RUL-8.09-1); the views stay drawn as the tools change and follow the tool shown. Density lists the five
  residues nearest a point probed on the map by a click or the keys. Outline edits the outline by the keyboard as by
  the mouse: a vertex chosen by a click or `[` and `]`, dragged, stepped by the arrows or typed, inserted by Insert, a
  double click on an edge or the form, and deleted by Delete or the form; *Measure* marks each failed check's place on
  the map, *Residues* lists the residues the edit moves, and *Discard edit…* asks first. Charge map builds the charge
  through the queue, *Conservation* first in its form with every figure of the record; the map's scale opens on the
  90th percentile, *Map range* changes it, and the overlay has a key. *One subunit* cuts the overlay to the subunit's
  wedge of the ring, and the form says so (RUL-8.09-2). A residue picked in the molecule, a row or a point of the map
  is picked in the other two, every copy. `nanopnp gui --classic` keeps today's Meso.
- **Added**: a build stopped by one of the outline's six checks or of the twelve on a charge map's path, and each
  failure of *Measure*, says in the workbench's words what is wrong with its numbers and what to change, its place
  marked on the map (RUL-8.09-3). `ContourGateError` and `ChargeFieldError` carry their `criterion` and `numbers`,
  and `gui.assess.Refusal` its `numbers`.
- **Added**: the properties pane's one polite status says a note that appears or changes once a form is drawn, for
  a screen reader; Meso's *Measure*, *Seed from the map* and the deployed charge's drawing say their start and end in
  notes (RUL-8.09-4).
- **Added**: kernel width, kernel sharpness and deployed charge in the glossary, each marked on Meso's fields.
- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md)): a served tool's `shown`, the
  write the workbench sends as the pane shows the tool; an action's `confirm`, asked before it is written; a third
  `beside` view opening under the first; `workbench.server.heard()`, the count of writes a page has heard; a map's
  vertices `chosen`, with `choose`, `insert` and `remove` writes; a `MoleculeScene`'s `switches`, its `switch` write,
  and `keys` beside its bar. No part of version 0 breaks.
- **Changed**: in a view area under 640 px wide a tool's views named beside open as tabs of one area, Molecular's
  *Titratable groups* as Meso's (RUL-8.09-4); the map's colour bar wraps its ends' texts, the high end under the low
  where the two do not fit.
- **Changed** (development): `render_workbench.py --kit` measures Meso over `meso.states.json`, on the continuum
  model `pore` that `.claude/scripts/gui/pore.py` now builds over `pore-prepared` and walks to its charge;
  `frames.cjs` keeps the marks measured before one fails.
- **Fixed**: *Cut away the front half* cut the far half and left the pore whole in view (REV-8.08-2); a residue that
  its first chain lacks is named by its first present copy, not by a key none of its atoms carries; a bare continuum
  model read as *does not load* in every Continuum form; each read of a model walked its stages to the mesh's, 3 to
  8 s a read, now 0.03 s; a view whose read was in flight missed a write heard meanwhile and kept the scene before
  it; a choice's box showed its reason beside its label; a moved project's deployed charge was read from the store
  its record names, not its own.
