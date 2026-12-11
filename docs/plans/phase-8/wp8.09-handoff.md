# WP8.09 hand-off

**Step**: implement. Items 1 to 5 are done, and item 6 is next. This helper handed back after item 5 so
that item 6, a move of about 1,900 lines (`meso_tools.py` 1,154 and `pages.py`'s `/api/meso/` routes), starts
in a fresh context. Item 7, the compaction checkpoint, follows item 6.

**Done**

- `8b2f5e9` feat: the outline's and the charge's checks carry their numbers and are worded (item 5)
- `0e8cc75` its tick

**Measured**

- Item 5's files, with `test_errors.py`, `test_structure_axis.py` and `test_meso_charge.py`: 206 passed in
  47 s with `-n 4 --dist loadfile`. `test_charge_fields.py`, `test_dielectric_field.py` and
  `test_nan_gates.py`: 72 passed.

**Decided**

- The numbers of each place are as item 5's Outcome in the plan gives them. For item 6's map marks: a
  place is `r_nm` and `z_nm` in a refusal's `numbers`. The cumulative charge's plane carries `z_nm` alone, so
  mark it as a line across the map, or as a point at r = 0. Where no number is a place (the outline that
  spans no plane, the map below the isolevel, the closing), mark nothing.
- `checks._Check.carries` names the number only its case carries. `said` skips a check whose `carries` is
  absent, so in `CHECKS` the cases that share a criterion stand in order, and the case with no `carries` comes
  last.
- `gui/assess.Refusal.refusal()` returns a `core.errors.Refusal` (kind `ContourGateError`, no rule) for
  `checks.said`. Item 8's *Measure* answer words each failure through it: title, first line, then "Move the
  outline at the mark."
- The charge's checks link no field. *lattice spacing* names `charge.smearing.grid_spacing_nm` in its words.
- `ResidueCopies.among(present)` returns copies that name each residue by its first present copy.
  `ResidueCharges` takes `present` from the table's residue arrays. `ResidueAtoms` and `DensityAtoms` take it
  from their atoms. `copies(key)` still lists the copies from the first unit's.

**Open**

None.

**Next**

Item 6 of `docs/plans/phase-8/wp8.09-meso.md` (D1, D9, D11 to D13). Read the plan's *Grounding* D1 and *The
logic* under *Implementation details*. Then read `src/nanopnp/gui/web/meso.py` (296 lines), the `/api/meso/`
routes of `src/nanopnp/gui/web/pages.py` (lines 380 to about 560) and `_MesoPane` in
`src/nanopnp/gui/web/meso_tools.py`. Move the NiceGUI-free logic into `gui/web/meso.py` as `scene(model,
look)`, `plane(model, look)`, `annotation(model, by)`, `structure(model)` and `residues(model, look)`, and have
both shells call it. Add `failed` to `plane.plane` and `plane.charge_plane`: a point layer `failed`, each place
a point with its title, from `checks.said`. Add `plane.py:grid_of(image)` and the glossary's three terms.
Done when `uv run pytest tests/tier1/test_meso.py tests/tier1/test_meso_charge.py
tests/tier1/test_gui_screens.py -n 4 --dist loadfile` passes. Playwright's own Chromium is absent in this
container. Run browser tests with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome
NANOPNP_REQUIRE_BROWSER=1`.
