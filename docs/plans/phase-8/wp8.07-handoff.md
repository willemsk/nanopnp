# WP8.07 hand-off

## Step

implement, items 1 to 4 done and ticked; item 5 is next. The branch restarted from `origin/main` at `c3636be`.

## Done

- `df0433b` feat: the served seam, tool states, primary and held actions, handles, stepped series (item 1)
- `d8d40f0` feat: a tool's state on its row, a form's primary and held actions (item 2)
- `dec0d07` feat: a map's handles, a region chosen by keys, a stepped series (item 3)
- `dc44b05` feat: the domains drawn from the region record's faces (item 4)
- `0fd89c6`, `27da0d9`, `ad75f82`, `983f6ce`: the ticks

## Measured

- `region_faces` against the record's `face_areas_nm2` less the chord deficits: within `GRAPH_AREA_RTOL`, 10⁻⁹,
  on the charged tube and an idealised cylinder pore (`tests/tier1/test_region_faces.py`, 3 tests, 1.4 s).
- `tests/tier1/test_gui_screens.py` with `test_region_faces.py`, `-n 4 --dist loadfile`: 156 tests, 7 min 15 s.
  Over the 4 minutes a helper waits: run it with `-k` on what the item touches, and let the land run the rest.
- The commit hook's Tier 1: 3 min 15 s. `states.boot("charged-tube")`: 1.1 s.

## Decided

- `suites/served.py`: `project_of`, `refused`, `typed`, `default`, `shown_default`, `file_changed(context, topic)`,
  `exposed(kind, model)`, `none_exposed`, `value_text`, `range_text`, and `Exposing(kind)` with `expose`, `unexpose`,
  `write`, `section(model, loads=, terms=, lines=)` and `table(context, model, topics)`. Physics' side holds
  `self.exposing = Exposing("physics")`.
- `suites/continuum.py` holds `NAME`, `TOPIC = "continuum:model"`, `SCENE_TOPICS`, `REBUILD_PAUSE_S = 0.5`,
  `_suite_tools`, `_tool` and a `ContinuumSide` with the read `tools` alone; `SIDES` lists it. No
  `web/plugins/continuum/` folder yet, so the server registers no Continuum plugin.
- `forms.ToolState(state, word)`; `forms.Action.primary` and `held`. The rail reads `served.states` per item of
  the suite's kind and re-reads on the tools' `topics`.
- `scenes.marks(handles=[{id, label, axis, at_nm, span_nm, text}])`, `Writes.handle`; the map writes
  `{id, at_nm}` with the marks' `context`. `[` and `]` cycle cuts, vertices, handles, then line picks, then region
  picks. `chart.Series(steps=True)`: its last y is None and the table drops that row.
- `plot.data.region_faces` and `DOMAIN_ORDER`; `geometry.shapes.CHAIN_TOL_NM` is public. `plane.py` keeps faces
  in `_REGION_FACES` by the artefact's hash; `domain_shapes` and `_rings` are gone.
- The gallery gains the reads `regions`, `handle-marks` and `steps`, the writes `move-handle` and `pick-region`,
  and the commands `gallery:handles` and `gallery:steps`. The example's `states` read gives `none` with a word.
- A message that a user reads holds no semicolon (VER-88's check).

## Open

None.

## Next

Start item 5 of `docs/plans/phase-8/wp8.07-continuum.md` (*The logic*). Read
`src/nanopnp/gui/web/continuum_tools.py` whole, `src/nanopnp/gui/web/continuum.py`, and in
`src/nanopnp/gui/web/tools.py` lines 85 to 140 (`BUILDS`, `STAGE_TITLES`, `STATES`), 456 to 470 (`covering`) and
990 to 1040 (`refresh_pane`). The browser tests need `uv run just web` first, and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1` in the
environment. First command: `git log --oneline -12`.
