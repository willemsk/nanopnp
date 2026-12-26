# WP8.18 hand-off, the closing digest built

- **Step:** Implement, part 2 of the stack, in item 16: the closing digest is built and committed, and waits for the main
  session to publish it and for the author's marks. Items 14 and 15 are ticked; item 16 is ticked once the marks are
  collected.
- **Done:** `489707f91` the screens measured and four faults fixed (item 14); `bc77aed77` the records (item 15); and the
  commit of this note, with `docs/design/composer/round-2/`.
- **Measured:** `docs/design/audit/wp8.18.json` holds every mark, all met. The browser files `test_gui_physics.py` and
  `test_gui_views_others.py` pass (11 tests), as do the component files of the equations, the table and Physics (60) and
  the three static Tier 1 files (38). `current.md` is 471 words against 500.
- **Decided:**
  - Item 14 handed back no `RUN`: each run of the kit takes under 4 minutes and none measures time.
  - The digest is round 2 of the topic `composer`, on round 1's page. It has ten cards, one feel and nine detail, each
    marked keep, drop or change. The helper checked every crop by eye, because a hook lets it start no describer.
  - Item 15 wrote the Phase 8 plan's delivered line and the position page ahead of the verdicts, as the plan has it.
- **Open:** None.
- **Next:** With the marks of round 2 (`MARKS`, `/np-gui collect` from its step 2), write the verdicts into
  `docs/design/reviews/` beside `2026-12-26-composer.md`, tick item 16, and do item 17: each fault fixed, each wish a
  review item in `docs/project/review/`, each card its line. Then *Finishing* of
  `.claude/skills/np-implement/SKILL.md`. These facts help:
  - Item 17 also records, as a review item, a fault that no card can show: the hidden status of the form's pane
    (`web/src/frame/Properties.tsx`, `data-said="notes"`) still holds "Study blocked" after the block is gone, in every
    suite.
  - Card `refused` asks about the words "or remove Terms" beside *Use every term of pnp-ns*. The words are NUM-18's
    refusal in `pipeline/checks.py:_check_strategy`, which the command line prints too, where no button stands.
  - *Finishing* still has the plan's status line and its delivered summary to write, and the pull request's text for
    part 2, where that is not open yet (`.claude/workflow/stack.md`).
  - After any change of a screen: `uv run just web`, then the states with
    `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states <copy without measures> --json
    --only k1,k2,cut,words --state-ids <ids> --shots <out>/shots`, after `npm ci` in `.claude/scripts/gui/`, and with
    `NODE_PATH=$PWD/web/node_modules`. The states file itself names `measures`, whose server needs the trial's
    fixture, so take that key out of the copy.
  - Set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
    and `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests.
  - The commit hook runs before a whole Bash call, so make an edit and its commit in two calls.
