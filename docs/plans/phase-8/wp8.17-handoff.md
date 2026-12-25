# WP8.17 hand-off

**Step.** Implement: part 3, on `claude/gracious-clarke-cz4b39-part3`. Items 22, 17, 18, 19, 23, 24 and 25 are built.
Items 20 and 21 are left. Parts 1 and 2 are reviewed (pull requests 1084 and 1086).

**Done.**

- `147d206`, the plan's items 23 to 25 and RUL-8.17-8: the author chose "Fix all three in part 3 (Recommended)".
- `8f5fbc6`, item 23: a code box left as another value is read sends nothing over it.
- `4ee6adc`, item 24: a damaged structure file is refused by name wherever it is read.
- `e8f4ff5`, item 25: a tab shows nothing of a project whose folder another was made in.

**Measured.**

- Each fault was seen before its fix. The code box sent "old" over "new from elsewhere". Of 22 damaged or odd structure
  files, 20 raised a reader's own error; those 20 are now refused by name. With the open project's folder emptied and a
  project made in it, the tab did not reload.
- These pass: `robust`, `route`, `project`, `dialogs`, `first.empty` and `settings.empty` of `web/tests/frame/`, and
  `web/tests/suites/physics.test.ts`; `test_structure_stage.py`, `test_project_first.py`, `test_gui_route.py` and
  `test_gui_molecular_side.py` without their `ci` tests, `test_gui_answers.py`, `test_gui_frame_side.py`,
  `test_gui_library_side.py` and the static Tier 1 checks; `test_gui_frame.py`, `test_gui_tree.py` and
  `test_gui_first_study.py` of `tests/gui/frame/`. No other browser file was run.

**Decided.** A trajectory that is no NetCDF file is refused as the other damaged ones are, in item 24's commit.

**Open.**

- Whether the 1.07:1 contrast of a hovered fold button (K2 over `new-model` in `molecular.states.json`) was there before
  this package. Item 20 settles it by rendering that state at `9b80261`: if it was there, record a review item; if this
  package caused it, fix it.
- `tests/ci_tests.txt` gained two lines by hand in part 2. `just ci-tests` records the whole list on four idle cores.
- Read, not run: a tab whose event stream is cut while another project is made in its project's folder can still send a
  write into the new one, because a write names its project by the folder alone. RUL-8.17-8 covers what a tab shows.

**Next.**

1. Item 20. Set `NANOPNP_CHROMIUM` to
   `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` in every Bash call,
   because it does not persist between calls. Run `uv run just web`, run `npm ci` in `.claude/scripts/gui/`, and set
   `NODE_PATH` to `web/node_modules`. Start with `uv run python .claude/scripts/gui/render_workbench.py --kit <out>
   --states .claude/scripts/gui/frame.states.json --state-ids <the route's and the first study's> --shots <dir>`. K1 was
   0 of 6 runs with a violation over `route-structure`, `route-salt` and `route-bias`. Measure K3 and K11, and the two
   states never measured whole, `route-charges` and `route-salt`.
2. Settle the fold button's contrast, as **Open** says.
3. Item 20's records: `docs/design/audit/wp8.17.json` with the walk of WCAG 2.2's criteria; the review items of the
   plan's status line; `changelog.d/wp8.17.md` (with `ToolState.held`, the scenes' `next`, `Project.first_study`, the
   forgotten folder, and items 23 to 25; `orient.py:UNREADABLE` was never released); the knowledge log; the phase plan's
   entry; `current.md`; and the plan's status, which still reads "planned, not started".
4. Item 21, the digest: `/np-gui publish`, then `PUBLISH`.
