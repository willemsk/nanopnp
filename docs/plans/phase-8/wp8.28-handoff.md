# WP8.28 hand-off

- **Step:** implement, in part 2 of 2 (D1), in item 17: the digest's round 2 of `study` is built and checked, and waits
  to be published and marked. Items 1 to 16 are ticked. Part 1's pull request is 1016, a draft; part 2 has none yet.
- **Done:** `158a8671` item 16, and this note with the round's picks, `digest.json` and shots.
- **Measured:** in `docs/design/audit/wp8.28.json`: K1 56 runs and K2 112, none failing; K3 28 of 28 key actions in each
  theme; K4 40 pass, none fails, 15 not applicable; K11 met; `cut` fails 4 of 112, all in the state `solver`
  (REV-8.28-1). All of `test_gui_study.py`, `test_gui_frame.py` and `test_gui_frame_layout.py` pass, 90 tests.
- **Decided:**
  - The walk's two faults at 320 px are fixed: the summary's values stand under their names in a pane under 320 px, and
    a tab bar whose tabs do not all fit scrolls sideways and brings the shown tab into sight (VER-121 (j) amended).
  - `study.states.json` gains `manifest`, `runs-tabs`, `sweep-cancel` and `sweep-stopped`, the last two on a server of
    their own.
  - The helper described the shots and checked the crops by eye itself, starting no Haiku agent, as a helper starts
    none.
  - The guide's picture `docs/guide/img/workbench-study.png` is the new Runs screen: take it again if a mark changes
    Runs (`frame-runs-light.png` of the kit's `runs`).
- **Open:** none for the author but the twelve cards. Five of them ask for a choice, where `change` means: `before-place`,
  the summary at the right of the study's column (this amends RUL-8.28-3, WB-142 and D11, which say under the map);
  `sweep-open`, a point named by its place alone under its sweep (this amends RUL-8.10-7 and WB-102); `differences`, both
  runs' columns in sight with the names cut; `tabs`, whole names in a bar that scrolls; `own-value`, names above their
  boxes in a narrow pane (this closes REV-8.28-1, and runs `--only cut` over every states file).
- **Next:** the main session lands this on `claude/relaxed-ramanujan-8s7hcb-part2`, publishes the round over the page of
  round 1, and once the author has marked it reads the rows of round 2. The next helper takes them as JSON and resumes
  `.claude/skills/np-gui/collect.md` at step 2, writing `docs/design/reviews/<yyyy-mm-dd>-study.md`, applies the
  marks, runs `kit.cjs`'s marks over the states a fix touches, refreshes the guide's picture, ticks item 17 and goes
  on to item 18. Before a browser run: `uv sync --all-extras --frozen`, `uv run just web`, `npm ci` in
  `.claude/scripts/gui`, `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; run `render_workbench.py --kit` in the background
  over a copy of the states file that holds the needed states alone, since it starts a server for each it names.
