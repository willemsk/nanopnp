# WP8.14 hand-off, ship: review done, CI red on one test

- **Step:** Ship. The hunt and `np-reviewer` pass are finished (report `docs/code_reviews/wp8.14-2.md`; the reviewer's
  five commits `6a533757`, `b0c00db6`, `a76ea9f4`, `ba7adb8d`, `a72da5b5` are in this branch). PR #926. CI on `069f7b82`
  failed one leg, `tests (gui-frame)`, at `tests/gui/frame/test_gui_plugins.py:269`
  (`test_ver101_h_the_examples_interface_file_is_the_workbenchs`).
- **Done:** this step's commit is only this note; the reviewer's commits are listed above.
- **Measured:** `diff web/src/workbench-api.d.ts examples/plugin/src/workbench-api.d.ts` differs by the two lines of the
  `search?: boolean;` field and its comment (added by `0a5f6fd3`, item 16).
- **Decided:** the red is not format or lint, so it goes to `np-builder` (BF1), which copies the workbench's file over the
  example's copy.
- **Open:** none.
- **Next:** after the `np-builder` fix is committed and landed, hand back `WAIT` (`land: yes` first) on PR #926's checks;
  then continue `.claude/skills/np-ship/wp.md` §4 steps 1 to 5 (the reviewer left no small finding and no author item;
  delete this note, update `current.md` and the Status lines, write `docs: WP8.14 review recorded`), then §5 and §6.
