# WP8.07 hand-off

## Step

implement, item 11: the round's verdicts acted on and recorded, but for the card `blocked`, whose wording is put to
the author (`ASK`); item 11 stays unticked until it is applied.

## Done

- The commit of this step: `fix: WP8.07 round 1's verdicts acted on (WP8.07 item 11)`, with this note,
  `docs/design/reviews/2026-12-10-continuum.md`, `REV-8.07-1` and the fixes the record's table names.

## Measured

- `render_workbench.py --kit .git/wp8.07/r11 --states .claude/scripts/gui/continuum.states.json --only k1
  --state-ids region,region-blocked,refused,mesh-2560,region-grip,mesh,exposed --shots .git/wp8.07/r11/shots`: K1
  0 of 14 runs failing; the shots read and each fix seen.
- `tests/tier1/test_gui_continuum_side.py`: 9 passed. The browser tests skip here: Playwright's Python wants
  `chromium_headless_shell-1255`, and `/opt/pw-browsers` holds 1243; the kit (node) renders.

## Decided

- `blocked`'s note asks to discuss alternatives: the question below is the `ASK`. The record's `blocked` row says
  it was put to the author; replace it with the answer and what was done.
- The library's message comes from `geometry/gate.py:RegionGateError` (46 criteria across stage 5's checks, each
  `criterion`, `measured`, `threshold`, `where`); the title is `suites/continuum.py:_Form.notes`, "<Stage> blocked
  by <check>", "a check" where `model.refused_path` names no field. REV-8.06-1 holds the library messages' wording
  for WP8.16.

## Open

The question handed back, verbatim: "A build stopped by a check: how should the workbench say it?" with the options
*Plain title and remedy, written by the workbench (Recommended)*, *Rewrite the library's own messages* and *A plain
title now, the message's words in WP8.16*.

## Next

The prompt gives the author's answer. Apply it in `src/nanopnp/gui/workbench/suites/continuum.py:_Form.notes` (and,
for the second option, `src/nanopnp/geometry/gate.py` and the stage-5 criteria), render `region-blocked` again with
the command under *Measured* (`--state-ids region-blocked`), read the shot, replace the `blocked` row's disposition
in `docs/design/reviews/2026-12-10-continuum.md`, add item 11's Outcome to `docs/plans/phase-8/wp8.07-continuum.md`,
and commit; then tick item 11 in its own commit and go on at `finish.md`'s *Finishing*. First command: `git log
--oneline -5`.
