# WP0.1299 hand-off: item 8, its measures running

- **Step:** Implement, stretch 3 (items 8 to 10, Sonnet 5.6 at high, D10). Item 8 is under way: the measure over the
  nine states files is handed back as one `RUN`.
- **Done:** This note alone. Stretches 1 and 2 (items 1 to 7) are on the branch.
- **Measured:** At `a0ec6695e`, K1, K2 and `cut` are met over `library.states.json` (11 states, 22 and 44 runs) and
  over the state `map` of `gallery/views.states.json`.
- **Decided:** Item 8's nine runs are one command that skips a file whose log already ends `exit 0`, so that a run cut
  off by a time limit resumes. By the plan, under the author's instruction.
- **Open:** Nothing.
- **Where things are:** Each states file's log is `<git common dir>/np-wp0.1299-measure/<name>.log`, and its folder
  beside it. `<git common dir>/np-wp0.1299-measure/sum.py <log>...` prints each mark and each fault. The *before* shots
  for item 9's cards are in `<git common dir>/np-wp0.1299-before/all/`, named
  `<states file>-frame-<state>-<theme>.png`, and item 9's `earlier.render` is that folder. Item 9's ochre and olive
  cards are as the plan's *Implementation details* says.
- **This machine:** `nproc` gives 4. Browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. A fresh worktree
  needs `uv run just web` and `npm ci --prefix .claude/scripts/gui` before a render. No state of the nine uses the
  trial's fixture. One shared view's state takes 35 s with its server.
- **Next:** Run `python3 <git common dir>/np-wp0.1299-measure/sum.py <git common dir>/np-wp0.1299-measure/*.log`, after
  checking that each of the nine logs ends `exit 0` (`smoke.log` is not one of them). Fix each fault where it stands.
  Where `cut` lists a pane's head, both `.np-PaneHead` and `.np-HeadName` take `0.875rem` (item 5's text). Rebuild with
  `uv run just web`, measure the faulty states again with `render_workbench.py --kit <r> --states <file> --state-ids
  <ids> --only k1,k2,cut --json`, and write `records/design/audit/wp0.1299.json` in the form of `wp15.05.json`.
