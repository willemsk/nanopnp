# WP8.16: hand-off

**Step:** Implement. Part 1 (items 1 to 8) is built and its closing item is ticked. Item 9, the first of part 2, is
next.

**Done:**

- `bfae7da` feat: Physics's, Study's, Analysis's and the Library's words read once (item 6)
- `cd1501d` feat: a message names a value by its field's label (item 7)
- The part's title, body and base are in `np-pr-title`, `np-pr.md` and `np-pr-base`, in the git common directory.

**Measured:**

- The mark `words` listed texts in 27 of the four suites' 80 states, and lists none now.
- `tests/tier1/gui` without `test_gui_answers.py`: 798 tests in 222 s on four workers, beside a kit run.
- `just web-answers all`: 107 to 117 s.

**Decided:**

- *Manifest*'s numbers are typeset as every other table's are. Item 18 still leaves them in the record's units.
- `study.py:text_of` typesets, so a box takes `suites/study.py:_boxed`, which writes plain text that is read back.
- *Rungs* shows the last update to two figures, since three with a raised power cut a column at 1440 px.
- `gui/web/analysis.py:_axis_words` titles every swept axis by its quantity and unit, as "concentration (M)", through
  `_shown_unit`; item 19's axes go through it.
- A linked CSV's refusal keeps its case paths, which head the file's columns.
- The sentences of `gui/web/study.py:value_hint` and of `suites/study.py:_value_line` changed form: `_limit_line`
  writes the range, which item 18 gives the look.

**Open:** No question for the author.

**Next:** The main session lands, opens part 1's pull request, and branches part 2 from the landed head
(`stack.md`, *Under `/np-carry`*). The next helper first updates the chain in part 1's description where part 2 is open,
then builds item 9 of `docs/plans/phase-8/wp8.16-the-audit-and-polish.md`: `StripTool.menu` in
`web/plugins/views/chrome.ts`, `export: Download` in `icons.ts`, and `plot/view.ts` and `table/view.ts`. Read
`.claude/skills/np-implement/screens.md` first, and check that `lucide-static` in `web/node_modules` holds `Scissors`
and `ChartPie` (item 10).

How to work, learned here:

- The browser: set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` for `tests/gui/`, and
  `/opt/pw-browsers/chromium` with `NODE_PATH=$(npm root -g)` for the kit, after `npm ci` in `.claude/scripts/gui/`.
  The component tests need neither.
- The mark: `render_workbench.py --kit <out> --states <copy without measures> --json --only words`, 1 to 10 minutes a
  file, so run it in the background.
- The answers: record with `OMP_NUM_THREADS` and its like unset, because the manifest records the threads. A recording
  also changes times, hashes and digits, so put back each file whose words did not change; but keep `gallery/solved`
  and `analysis/solved` whole or not at all, because their tests compare one file's numbers with another's. A `.bin`
  answer holds texts in its head too.
- A command past 120 s goes to the background by itself, so start it with `nohup` and a log.
- The commit hook refuses the whole Bash call, so commit in a call of its own.
