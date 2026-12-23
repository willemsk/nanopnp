# WP8.15 hand-off, implement: item 2, its last measure

- **Step:** Implement, part 1 of 3. Item 1 is ticked. Item 2's marks are built and its `before` holds `continuum`,
  `meso` and `analysis`; it lacks `big` alone, which the `RUN` handed back with this note builds and measures.
- **Done:** 07d2157e4 `feat: a finely meshed project and a big one for the speed measures (WP8.15 item 1)`, and this
  commit, `feat: five speed marks and the measures before (WP8.15 item 2)`.
- **Measured:** In [the audit](../../design/audit/wp8.15.json), `before`. A trial of `big` with 20 solved points and a
  sample of 100, not recorded there: a page starts in 13 to 31 s; *Runs* opens in 0.6 to 2.0 s, its sweep unfolds
  in 0.5 to 1.2 s, the project map opens in 4.1 to 4.9 s and answers in 19 s, and *Points* answers a seed in 14 s and
  up. `forecast` keys a point in 16 ms, because `QoIStage.key` reads the mesh file for each point; three reads plan
  the same sweep at once, and `study/states` plans every study's at each start.
- **Decided:**
  - `big` stops a screen's opens, and its changes, after 5 minutes and at a draw over 5 minutes; a page may take 20
    minutes to start. Without these limits the mark would not end.
  - `redraw` reports `whole`, to the map's last draw, beside the first draw that gates.
  - `bytes` tells arrays apart by a digest of its own, so it reads answers with keys and without; an array left out
    has `offset: null` and its `key`.
  - `named_measures.fine` starts in Study, because Continuum's own layout draws Mesh before its row is pressed.
  - Analysis's measured map had a stale name in `analysis.states.json`, so its C1 and C2 found no view; it is corrected.
- **Open:** None.
- **Next:** Copy the `RUN`'s output into the audit: `python3 "$(git rev-parse --git-common-dir)/wp8.15/assemble.py"
  docs/design/audit/wp8.15.json before study=<git common dir>/wp8.15/big-before.json`, check that `sample-seed` is 7
  again in `<git common dir>/wp8.08/big-*/sweeps/study-50.sweep.yaml`, correct "about 20 minutes" for the build in
  `render_workbench.py` and `render.md` if the log says otherwise, tick item 2 and commit. Then start item 3 at
  `src/nanopnp/gui/workbench/interface.py:Arrays.encode`. Each `frames.cjs` run needs an otherwise idle machine,
  `OMP_NUM_THREADS=1` and `NODE_PATH=/usr/local/lib/node_modules_global`; `npm ci` in `.claude/scripts/gui/` gives
  `kit.cjs` its axe-core.
