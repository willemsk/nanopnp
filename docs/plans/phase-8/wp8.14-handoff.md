# WP8.14 hand-off, implement items 19 and 20

- **Step:** Implement. Items 1 to 20 are built and ticked; item 21 is next. No package PR is open yet: `finish.md`
  opens it after item 23.
- **Done:** `212f851` item 19, the dielectric on the mesh and its width on the continuum model; `0c376e4` its tick;
  `109e292` item 20, the compaction checkpoint's tick; and this note.
- **Measured:** `test_meso_charge.py` 7 passed in 4 s; `tests/tier1/gui`, `tests/tier1/api`,
  `test_case_fields.py` and the fast static Tier 1 checks 548 passed in 139 s on 4 workers; `tests/tier1/sweep`,
  `tests/tier1/pipeline`, `tests/tier1/post`, `test_physics_model.py` and `test_derived_dielectric.py` 388 passed in
  23 s on 4 workers; `test_gui_meso.py` under `NANOPNP_REQUIRE_BROWSER=1` 17 passed in 77 s on 4 workers.
- **Decided:**
  - The plan's Outcome under *Item 19* records `render.ELEMENTS_FILENAMES`, `MesoModel.solid_fraction()`,
    `meso.dielectric(record)`, the held choice with `plane.NO_SOLID_FRACTION` and *Map range* left off the
    dielectric's fixed scale.
  - *Dielectric transition width* stands first in Charge map's *View*, with its help; *Materials* (columns *Mean
    solid fraction* and *Counts as*, *Solid* or *Fluid*) shows only while the layer is *Dielectric on the mesh*.
  - A render's poll key carries its quantity: `(NAME, "render", quantity, root, name)`.
  - `/np-gui render` was not run on the changed screen; the digest (item 23) shows it.
  - The browser host has no Playwright 1255 shell: run browser tests with
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Open:** none.
- **Next:** the main session lands these commits. The next helper, on Opus 5.5 at high, resumes with
  `/np-implement wp 8.14` at item 21 (the measures). It reads the plan's item 21 and `.claude/skills/np-gui/render.md`
  (the `render_workbench.py --kit` paragraph), then measures the new states of
  `.claude/scripts/gui/molecular.states.json` and `.claude/scripts/gui/meso.states.json` a few states at a time,
  handing back `RUN` for any run over about 4 minutes, and writes `docs/design/audit/wp8.14.json` as
  `docs/design/audit/wp8.24.json` is laid out. A miss is fixed or put to the author (RUL-P7.1-8). Items 22 (the
  records) and 23 (the digest) follow.
