# WP8.32 hand-off, the rebase and the marks

- **Step:** Implement, finished: all 12 items are ticked. Pull request 989 is open; the review's fixes are next.
- **Done:** The package's 23 commits were joined into four and rebased on `main` at `1ee0996`: `9cd3b3d` item 1;
  `7b8a68b` items 2 to 11; `95debc1` the digest; `7dba1d4` the plans. Then `f644d2f`: the *Change…* window's icons, the
  marks' record (`docs/design/reviews/2026-12-22-library.md`), item 12, and both Status lines.
  Then `b575ef5`: `library_root` imports `load_yaml` itself, which mends the push gate's one failure (VER-32).
- **Measured:** After the rebase: the tier 1 tests of the workbench and the architecture, 657 passed; of `api` and
  `core`, 336; the `records` tests, 14. Browser files, 77 passed (undo, layout, robust, Continuum, Molecular) and 139
  (tree, Library, Study, Physics, Analysis, frame), before the icons; after them, the Library and the plugins, 24.
  `just docs` built. K1, K2 and `cut` found nothing on the chooser's two states, the map, the lit and
  the stale map, *Runs* out of date, the ladder's note and *Overview*. Not run: the push gate, and the rest of the
  browser suite (CI's).
- **Decided:**
  - One mark of a run out of date, `main`'s `gui/workbench/outdated.py`: it covers parameter sets and answers in the
    background. The package's `gui/web/stale.py` is gone; its map cell and count, amber notes and values in words stay.
  - Names in the project's tree break at a hyphen or an underscore, as `main` has them (REV-p961-3), not cut on one
    line.
- **Open:**
  - **Before the merge:** K1, K2 and `cut` over Molecular's other 17 states. Only `new-model` was read. Run
    `render_workbench.py --kit <r> --states <copy> --json --only k1,k2,cut --shots <r>/shots`, the copy without
    `measures` and without the servers that name a `fixture`, then correct `wp8.32.json` and the line on it in
    `wp8.32-criteria.md`. Its 1.4.12 row still says that a name in the tree ends in an ellipsis; it breaks first now.
  - The bug hunt on `b90bbc1` found six things, for the review to fix. The rebase settles `_stamps`, whose file is
    gone. *Reset* on a physics or continuum fork's own value (`suites/served.py`) still writes the schema's default.
  - `Project.studies.clone` sets the copied sweep's base to the copy, also where the source's sweep varies another case.
    `main` now refuses such a turn in `write_sweep` ("not the study"). Neither side says what a clone does there.
  - A study given a model solved in one step takes `continuation: none` only where the study then loads; one refused
    for another value does not, and the problems list says so later.
  - *Back* returns to the suite, study, item and tool, not to the project map: after a cell opened from the map it
    lands on the study's *Overview*.
  - The shared note's "3 finished runs" counts a sweep's points, where the tree and the map count the study's own runs.
  - Analysis' narrow tree squeezes the names of runs. Meso's forms carry no fork note. The Library's *Updates* has no
    shot; VER-120 (e) reads it.
  - Two `test_ver56_…` tests in `tests/tier1/physics/test_model_interface.py` differ in the last digits on this host,
    on `main` too, unless `OMP_NUM_THREADS=1` is set, with which they pass.
  - Browser tests here need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`; the kit also needs
    `NODE_PATH=/opt/node22/lib/node_modules` and `npm ci` in `.claude/scripts/gui`.
- **Next:** `/np-ship wp 8.32`: np-reviewer fixes the hunt's five findings left on this branch, then a helper runs
  Molecular's 17 states as *Open* says, then CI and the merge.
