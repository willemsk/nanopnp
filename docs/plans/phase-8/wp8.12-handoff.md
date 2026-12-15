# WP8.12 hand-off, item 10 done

- **Step:** Implement. Item 9 (`views:revolved`) is built and ticked, and the item 10 compaction checkpoint is
  ticked; next is item 11. The author asked to compact here. Opus 5.5 at high.
- **Done:**
  - `335d154` feat: views:revolved turns a run in 3D, its faces parted by material (WP8.12 item 9)
  - `f96d43e` docs: tick WP8.12 item 9, views:revolved
  - `131e2ea` docs: tick WP8.12 item 10, the compaction checkpoint
  - this note's commit
- **Measured:** `test_gui_scenes.py`, `test_gui_views_others.py` and `test_gui_plugins.py`: 67 passed (38 s,
  `-n 4 --dist load`), and `test_gui_views_others.py` alone 46 passed serially (61 s), all under
  `NANOPNP_REQUIRE_BROWSER=1` with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  `test_gui_analysis_side.py`: 49 passed (15 s). `test_project_results.py`, `test_analysis.py` and the static
  checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`): 71 passed (27 s). `uv run just docs`
  passed. `render_workbench.py --kit <r> --states .claude/scripts/gui/analysis.states.json --only k1 --state-ids
  b-revolved`: K1 0 of 2 runs with a violation. Reading a run's mesh (`ProjectResults.mesh`) takes about 10 ms on
  `solved`.
- **Decided:**
  - The plan's item 9 Outcome *a revolution's materials* records the build.
  - A revolution's head is `parts` (a material's name, `faces` with no mesh, or `boundary`), replacing `faces` and
    `shell`; the arrays `faces.points`, `faces.values`, `faces.triangles` and `shell.*` keep their names, and each
    mapped material adds `faces.<k>.triangles`, each unmapped one `solid.<k>.points` and `.triangles`, `k` its
    index in `mesh.materials`.
  - `MapGroup.materials` (by mesh material name, `MaterialLook`: `opacity` 0 to 1, `colour` `#rrggbb` or none) and
    `MapGroup.boundary` (opacity 0.7, `io/results.py:BOUNDARY_OPACITY`, the board's) are new keys with defaults;
    §5.3.5 and VER-112 (d), (h) are amended. The form's fields are `materials.<name>.opacity`, `.colour` (for an
    unmapped material alone) and `boundary.opacity`, `.colour`; a material set back to its defaults leaves the
    file's `materials` map.
  - A run's node in *Data* offers *Turn it in 3D* (`act` action `revolve`), which adds the revolution
    `<entry>-3d-<n>` and its map group `<revolution>-map-<n>` in one step. Without it no user could make a
    revolution, which item 11's (j) needs.
  - The view's grey for an unmapped part is `#b4b4b4` light and `#6e727b` dark; `0` fits and resets the view angle
    to 30°. The view's probe gives `parts` (each id, mapped, opacity, shown, triangles and plain colour),
    `camera`, `frames` and `contextLost`.
  - The browser tests wait on the view's own probe (`_turned_open`), not on `revs`: in a page that opened the view
    before, `revs` is already counted while the new mount is still loading.
- **Open:** None.
- **Next:** Start item 11 (VER-112's browser tests, (i) to (m)). First run `git reset`, `uv sync --all-extras
  --frozen` and `uv run just web` as the prompt directs. Then write `tests/tier1/gui_analysis.py` after
  `tests/tier1/gui_physics.py:served` and `tests/tier1/gui_study.py`, serving `states.boot("solved")`, and write
  `tests/tier1/test_gui_analysis.py`, marked `ci`. For (j)'s revolution, act `revolve` on
  `analysis/data:shown` and open `analysis/groups:map/shown-3d-1-map-1`, as `analysis.states.json`'s `b-revolved`
  does. Item 11 is done when `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_analysis.py` passes.
