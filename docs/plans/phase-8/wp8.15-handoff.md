# WP8.15 hand-off, implement: items 2 to 6

- **Step:** Implement, part 1 of 3. Items 1 to 6 are ticked. Item 6a, the profile of `big`, is next, then the fixes it
  adds, then item 7, which closes the part.
- **Done:** b71607713 `feat: the big project's speeds before (WP8.15 item 2)`; 3ba3abbb9 `feat: a read sends only the
  arrays its caller does not hold (WP8.15 item 3)`; 774dbf738 `docs: the big project's slow causes are fixed in WP8.15
  (RUL-8.15-4)`; 499317b36 `feat: a probe on Continuum's mesh reads its marks alone again (WP8.15 item 4)`; 1e494ad12
  `feat: a molecule's text is built once while its structure stands (WP8.15 item 5)`; 309a065c9 `feat: the workbench
  follows a store cleaned by another program (WP8.15 item 6)`; and this note.
- **Measured:** `big` before any fix is in [the audit](../../design/audit/wp8.15.json), `before.study.big`. No `bytes`
  mark was run after items 3 and 4: item 7 runs it.
- **Decided:**
  - RUL-8.15-4, D13 and item 6a hold the author's widened scope, the three targets and the bounds. A fix gets an item
    from 6b on, with its tests, and the clause of VER-124 that states them; a fix of the browser's drawing goes in
    part 2. Over about 4 agent hours together, or where one needs a redesign, build the cheap ones and hand back
    `ASK` for the rest.
  - The component tests' stand-ins leave held arrays out as the server does. `mountView` and `openPage` give
    `leftOut`, the arrays each read left out, so item 8's tests can hold a layer kept.
  - Region's marks stay on `continuum:model`: only Mesh's listen on `continuum:marks`.
  - VER-124 (f)'s tests stand in `test_gui_follow.py`, on a copy of the solved project. A copied run's record names
    the store it was solved in, so a test of *Solve removed* rewrites that field.
- **Open:** None.
- **Next:** Item 6a. Profile the server on `<git common dir>/wp8.08/big-7c44faaf8e0a`, which is served in place and
  left as found, its `seed: 7` in `sweeps/study-50.sweep.yaml` checked at the end. Start from the reads that the
  `big` screens of `study.states.json` make, one cost each: the start, a study selected on the map, a value typed in
  Sweep, *Points*. Read first, as leads from the code and not yet profiled:
  `gui/web/study.py:_plan`, whose `forecast` keys each point, 16 ms each in item 2's trial, because `QoIStage.key`
  reads the mesh file for each; the plan that three reads work out at once, since `_Kept` makes a value outside its
  lock; `study/states`, which plans every study's sweep at each start; and `gui/workbench/follow.py:_read`, which
  stats every run's record twice around each served read and each second. Write the causes, their shares and the
  fixes into D13, then add the items.
  A browser run here needs `NANOPNP_CHROMIUM=/usr/bin/google-chrome`, because Playwright's own browser is not
  installed, and `NODE_PATH=/usr/local/lib/node_modules_global` for `frames.cjs`; the measures also need
  `OMP_NUM_THREADS=1` and an idle machine. `uv run just web-answers all` takes 2 min 10 s, and
  `uv run just web-test tests/frame tests/suites` 5 min 20 s, so start that one in the background. A shell call that
  prints a whole file of 300 lines or more is refused with every command in it: check `git log` after a commit.
