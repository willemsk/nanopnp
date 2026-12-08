WP8.05: the shared views of the rebuilt workbench (ADR-004's *Plugins* and *Renderers*; IF-09; QR-13, QR-16;
CON-07, CON-09; VER-103; WB-26, WB-57, WB-65, WB-74; RUL-8.05-1, RUL-8.05-2; REV-267, REV-275). The
[plan](../docs/plans/phase-8/wp8.05-the-shared-views.md) records the work, [the record of the
measures](../docs/design/audit/wp8.05.json) each mark, and [the audit](../docs/design/audit/wp8.05-criteria.md)
the views against WCAG 2.2.

- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md), *The shared views*): the
  workbench's own plugin `views` registers four kinds of view that any plugin opens with a subject whose
  `source` names a read: `views:map`, the pore's (r, z) plane; `views:plot`, a plot with a table of its
  values; `views:molecule`, a structure as Mol* draws it; `views:equations`, a model's equations as KaTeX
  writes them. The read returns a scene built by `nanopnp.gui.workbench.scenes` (`field`, `from_plane`,
  `marks`, `plot`, `molecule`, `equations`), whose types the built workbench carries as `scenes.d.ts`; a plot's
  `Chart`, `Panel`, `Axis`, `Series`, `Band` and `Rule` are imported from it too. A map's `lines` layer is
  drawn in its own `colour` where the scene gives one, else in its role's, and named in the map's key where it
  is `keyed`; a `regions` layer is filled in its `fill`, and a `cells` layer recedes but for its `focus`, a
  picked material, or is washed but for its `outlined` cells, a quality band, so that `from_plane` draws each
  of a plane's layers as the classic view does.
- **Added** (the plugin interface): `Context.look`, the user's significant figures, number style and charge
  colours, in which a scene writes each number it shows. A plugin's `plugin.json` may list `styles` and
  `copy`, files the build copies into the plugin's folder.
- **Added**: a map draws a field's values at the solve's own points, with its contours, outline and mesh as
  layers, its axes and an outlined colour bar drawn by the workbench; a click places a probe or a cut, and a
  probe's, a cut's and a table's values are the library's. A cut's line is dragged, and a plot that follows
  the cut redraws as it moves (RUL-8.05-1); the arrow keys and a typed value move it too. A layer is hidden by
  its toggle, a field's colour map chosen and its range typed. The mesh's map names each material inside it, a
  layer of its own.
- **Added** (the plugin interface): a map's `marks` give an outline's `vertices` in their order, `closed`
  where the last joins the first, and `layer`, the scene's layer that draws the outline; while a corner is
  dragged, its two edges follow it, drawn from the marks, until the scene is read again with the corner
  written (`scenes.marks(..., closed=, outline=)`).
- **Added**: each view's tools above it are Lucide's icons, each named in a tooltip with its key on hover and
  on the keyboard's focus. The map's four pan buttons are one *Pan* mode, in which a drag moves the map
  wherever it starts and a click centres it there; Escape leaves it.
- **Added**: the example plugin opens `views:plot` over a read of its own, *Plot the Debye length*.
- **Changed** (development): vtk.js 38.2.13 and `plotly.js-dist-min` 4.3.1 are pinned in `web/`, each a chunk
  the `views` plugin loads at its view's first mount, and `lucide-static` 1.89.0 (ISC), whose strip icons
  alone are bundled; the build's licence guard reads the packages a build bundled, not those npm installed,
  and accepts an SPDX `OR` when one side is allowed. The wheel grows by about 3.5 MB.
  `render_workbench.py --kit` measures the views over `views.states.json`, and `gallery/clips.py` shoots
  their moving pictures.
- **Changed**: today's Conditions view leaves out the mesh's material names, so `nanopnp gui --classic`
  looks as it did.
- **Fixed**: a separator moved by the arrow keys is saved in the project's file; the save missed a move made
  more than 0.3 s after the last change of the layout.
