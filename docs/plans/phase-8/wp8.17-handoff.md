# WP8.17 hand-off

**Step.** Implement: part 1 (items 1 to 8) is closed. In part 2, items 9 to 11 are built, and item 12 is this checkpoint.

**Done.**

- `a128cca`, item 9: `Project.first_study` in `api/project/first.py`, the write `frame/first-study`, and the shipped
  `data/structures/clya-2wcd.pdb.gz`.
- `417324e`, item 10: the panel `FirstStudy.tsx`, the command `app:first-study`, and the recorded folder
  `project/empty-project`.
- Item 11: `next` on `FormTable` and the four scenes, its buttons from `suites/served.py` (`to_tool`, `to_box`,
  `to_build`, `to_study`, `to_run`, `to_blocked`, `to_cause`), drawn by `chrome.ts:nextButton`. A second commit corrects
  the molecule view's probe, whose `empty` had taken in the button's text.

**Measured.** After item 11, on a machine shared with part 1's review:

- `test_gui_scenes.py`: 57 passed in 20 s, of which VER-126 (j)'s state `shared` takes 17 s where it is not built yet.
- The seven suites' Tier 1 files pass, the slowest `test_gui_molecular_side.py` and `test_gui_study_side.py` in about
  50 s and `test_gui_analysis_side.py` in 65 s.
- All component tests: 390 passed and 1 failed in 522 s. The failure, an action's id shared by two buttons, is corrected,
  and `study.test.ts` passes again whole.
- Browser: `tests/gui/states/`, `suites/`, `views/` and `test_gui_{tree,frame,plugins}.py` of `frame/` pass, one file at a
  time. The rest of `tests/gui/frame/` was not run.

**Decided.** The plan's Outcomes under *Item 10* and *Item 11* hold what differs from its text.

**Open.**

- The render's K2 check of `new-model` in `molecular.states.json` marks one hovered fold button's fill at 1.07:1. The
  pointer rests on it where the step before pressed a button. Item 11 changes neither the button nor its place, but
  the state was not rendered at the base, so whether it failed there is not known.

**Next.**

1. Item 13: `gui/web/route.py`, new, and `frame.py`'s read `route`, after VER-126 (i) and *Items 13 and 14* of the plan.
2. In item 14, the start page's *Guided route* (`ViewArea.tsx`) must also run `app:route`: it runs `app:new-project`
   alone now. The panel needs a button for each step that is not done, for which `served.py`'s helpers serve.
3. Item 15 owns `tests/ci_tests.txt`: weigh VER-126 (j)'s state `shared` for it.
4. Before a browser test, set `NANOPNP_CHROMIUM` to the `chrome-headless-shell` under `/opt/pw-browsers/` and run
   `uv run just web`. `render_workbench.py --kit` also needs `npm ci` in `.claude/scripts/gui/` and `NODE_PATH` set to
   `web/node_modules`; the project of its `pore` server takes some minutes to build.
5. Part 1's review fixes reach part 2 between two builders: read `git log` before item 13.
