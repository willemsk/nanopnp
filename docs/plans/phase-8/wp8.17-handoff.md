# WP8.17 hand-off

**Step.** Implement: parts 1 (items 1 to 8) and 2 (items 9 to 16) are built. Part 1 is reviewed; part 2 awaits its review.

**Done.**

- `b808c1c`: `first_study` in `frame.py` forgets what is held through `making`, the helper of part 1's review fixes.
- `13b1e19`, item 13: `gui/web/route.py`, the read `frame/route` and `Project.runs.standing`.
- `33ca9b0`, item 14: `web/src/frame/Route.tsx`, the command `app:route`, the start page's and the Help menu's
  *Guided route*, eleven `route-` states in `frame.states.json`, and the design document's section.
- `f7f686c`, item 15: VER-126 (k) and (o), FR-36's row, and two lines in `tests/ci_tests.txt`.

**Measured.** On one core:

- `test_gui_route.py` and `tests/gui/frame/test_gui_first_study.py`: 6 passed in 83 s, of which (k) takes 40 s.
- `web/tests/frame/route.test.ts`: 18 passed. The other files run of `web/tests/frame/` pass.
- `test_gui_frame_side.py` and `test_gui_frame.py` pass. The rest of the browser suite was not run.
- The kit over nine of the `route-` states: K1 0 of 18, K2 0 of 36 and `cut` 0 of 36 runs with a finding.

**Decided.** The plan's Outcomes under *Items 13 and 14* hold what differs from its text.

**Open.**

- The K2 check of `new-model` in `molecular.states.json` marks one hovered fold button's fill at 1.07:1. The state was
  not rendered at the base, so whether it failed there is not known.
- `tests/ci_tests.txt` gained its two lines by hand. `just ci-tests` records the whole list on four idle cores.

**Next.** Part 3, on the branch that the main session makes from part 2's landed head.

1. First write the author's added item into the plan as item 22, with its ruling in
   `specification/history/wp8.17-the-guided-route-and-the-full-guide.md`: the fix of finding 11 of
   `docs/code_reviews/wp8.17-2.md`. *New project* from a case file (`frame.py`), in a folder where the same server had an
   earlier project open that was since emptied, keeps what is held by that folder and its items' names. A project made in a
   folder must forget everything held for that folder. The author ruled on 25 December 2026 to fix it in part 3
   (pull request #1084). Place the item before items 17 to 21, and correct D11's count of part 3's items.
2. Build item 22, then start at item 17.
3. Item 18's page on the route: the start page opens *New project…* and then the route; the Help menu and the palette open
   it too. Its pictures can come from the `route-` states.
4. Item 20 runs K3 and K11, and the states not measured yet: `route-charges`, `route-salt`.
5. Before a browser test, set `NANOPNP_CHROMIUM` to the `chrome-headless-shell` under `/opt/pw-browsers/` and run
   `uv run just web`. `render_workbench.py --kit` also needs `npm ci` in `.claude/scripts/gui/` and `NODE_PATH` set to
   `web/node_modules`. It has no `--help`: it takes that word as its output folder.
