# WP8.09 hand-off

**Step**: implement. Items 1 to 8 are done, and item 9, VER-107's test, is next. This helper ended after item 8
to leave item 9 a fresh context.

**Done**

- `f6d3636` feat: Meso's side, its plugin and the pore's continuum model (item 8)
- `325ea07` its tick, with its Outcome
- `3452dd3` fix: the wedge said in RUL-8.09-2's words, *One subunit* only for a ring (item 8)

**Measured**

- `pore.py` on residues 100 to 130, the continuum model walked to its charge included: 15 s.
- Each Meso form reads in 0.1 s to 0.2 s, a map in 0.4 s at most; the deployed charge draws in 1.8 s.
- Item 8's files: `test_gui_plugins.py`, `test_meso.py`, `test_meso_charge.py`, `test_gui_continuum_side.py`
  pass; `test_gui_physics_side.py`, `test_gui_physics.py`, `test_gui_molecular.py`, `test_gui_frame.py` with the
  browser required: 58 passed in 348 s with `-n 4 --dist loadfile`.

**Decided**

- `MesoSide` (`src/nanopnp/gui/workbench/suites/meso.py`) holds by project and model a `_Held`: the tool shown,
  each tool's picture, the residue, the representation, `subunit`, `meso.Overlay`, the layer and each layer's
  span, Density's point, `linked`, the chosen vertex, the running `AssessProcess` and its answer, the save's
  name and the deployed drawing's failure.
- Reads `tools`, `pane`, `states`, `scene`, `file`, `map`, `marks`, `residues`; writes `set`, `shown`, `pick`,
  `probe`, `switch`, `vertex`, `choose`, `insert`, `remove`. Every view's subject is the same for each tool
  (`source`, `item`, `model`, `title` *Structure, Map, Residues, <model>*); the views follow the tool by the
  topic `meso:look` (`LOOK`), named by `shown`, a pick, a probe and every look's write.
- A form's own ids: `built-over`, the tool's case paths, `look.image`, `look.representation`, `look.layer`,
  `map.range` (in the shown unit; reset returns to the clip), `point.r`, `point.z`, `vertex.r`, `vertex.z`,
  `edit.name`, `overlay.full`, `overlay.revolved` (levels). Actions: `build`, `cancel`, `dismiss`, `edit`,
  `seed`, `measure`, `insert`, `delete`, `undo`, `redo`, `discard` (with `confirm`), `save` (answers `select`),
  `overlay:<which>`, `link`, `unlink`, `unpick`.
- The map's marks: Outline's vertices with `vertex`, `choose`, `insert`, `remove` while an edit is held;
  Density's point with `probe`; Charge map's `probe` while linked. While unlinked the molecule's scene has no
  `pick` write either; *Residues* keeps its.
- Charge map's sections: the build, *Conservation* (tables `legs` and `figures`), *Built over*, *View* (layer,
  *Map range*, *Structure*), *Overlay* (table `volumes`, pressed rows), the wedge's note `wedge`, *Residue*.
- `Opened.later`'s call returns its topics; `run_due` returns them and `pump` publishes them.
  `BuiltModel.loads()` replaces `bool(body)` in the Continuum, Molecular and Physics forms.
- The point group is a held field saying where to set it: a form's link names a path of its own item only.

**Open**

None.

**Next**

Item 9 of `docs/plans/phase-8/wp8.09-meso.md`: read VER-107 (`uv run .claude/scripts/clause.py VER-107`), then
`tests/tier1/gui_molecular.py` and `tests/tier1/test_gui_molecular.py` as the pattern, and write
`tests/tier1/gui_meso.py` (`served`, as `gui_molecular.py:served`, the pore's project or a state) and
`tests/tier1/test_gui_meso.py`, an assertion a test. Item 8's browser walk found a form slow to re-read under
software GL: wait on the form's selector, not a delay. Done when `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/
chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_meso.py` passes, after
`uv run just web`.
