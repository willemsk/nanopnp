# WP8.09 hand-off

**Step**: implement. Items 1 to 7 are done, and item 8 is next. Item 7, the compaction checkpoint, ends this
helper: item 8, Meso's side, starts in a fresh context.

**Done**

- `a55e3f0` feat: Meso's logic moved out of NiceGUI, the checks' places marked (item 6)
- `de3b245` its tick, with its Outcome
- `06607c2` the compaction checkpoint ticked (item 7)

**Measured**

- Item 6's files, `test_meso.py`, `test_meso_charge.py` and `test_gui_screens.py`, with the browser required:
  171 passed in 438 s with `-n 4 --dist loadfile`.
- On `charged-tube`, the quads of `scenes.grid_of(charge_map.image)` carry the lattice's charge to a relative
  10⁻⁹.

**Decided**

- `meso.MesoLook` is the side's look: `tool`, `image` (`picture` gives the tool's default), `residue`,
  `positive`, `representation`, `subunit`, `overlay` as `(volume, level)` pairs, `layer`, `span`, `point` and
  `measured`, the held edit's last measure's failures as `core.errors.Refusal`s
  (`assess.Refusal.refusal()`). The side keeps one per project and model, with a `meso.Overlay` for the levels.
- `meso.scene(model, look, address)` returns `Scene(document, files)`. `address(what, query)` names where the
  side serves `structure`, `annotation` (query `colour`, `positive`) and `volume` (query `which`). The
  side's `file(model, what, ...)` serves the same three: `meso.structure`, `meso.annotation` and
  `MesoModel.volume_text`.
- `meso.plane(model, look, text)` marks the build's refusal at `contour` (Density, Outline) or `charge`, and
  `look.measured`, worded by `checks.said` with `text`. Pass `Look.text`. A height alone is marked at r = 0.
- The map's pictures have the ids `density`, `mean`, `cn_variance`, `raw_variance` and `lattice`. Give
  `scenes.from_plane` their grids: `grid_of(_picture(...))` for the first four, and for `lattice`
  `grid_of(replace(image, values=NaN where 0, palette=...), dark=...)`, as `pages.meso_charge_image` paints it.
- `meso.residues(model, look)` gives `Residues(columns, units, rows, note, filter)`. Each cell is text or a
  float. Format each float with `Look.text(value, unit)`. Copies are floats: show them whole.
- `meso.conservation_rows(view)` and `meso.conservation_figures(view)` give the Conservation section.
  `meso.map_range(model, layer, span)` gives *Map range*. `meso.start_render` and `meso.render_of` give the
  deployed charge's drawing, for `Opened.later` to poll.
- No screen was rendered for item 6. The classic pane looks as before, except that it shows every figure of
  the conservation record. Item 10 measures the screens.

**Open**

None.

**Next**

Item 8 of `docs/plans/phase-8/wp8.09-meso.md` (D2 to D14). Read *The side* and *The fixture* under
*Implementation details*. Then read `src/nanopnp/gui/workbench/suites/meso.py` (55 lines), the shared logic at
the foot of `src/nanopnp/gui/web/meso.py`, and the pattern in `src/nanopnp/gui/workbench/suites/molecular.py`
(`scene`, `file`, `pick`, `_file_url`) and `suites/continuum.py` (`marks`, `probe`, `_Form`). Build `MesoSide`'s
reads and writes, `web/plugins/meso/index.ts`, and `pore.py:build`'s continuum model `pore`. Done when
`uv run just web` and `uv run pytest tests/tier1/test_gui_plugins.py` pass. Playwright's own Chromium is absent
in this container. Run browser tests with
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1`.
