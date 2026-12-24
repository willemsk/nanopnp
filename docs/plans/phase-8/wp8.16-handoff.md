# WP8.16: hand-off

**Step:** Implement. Items 14 to 16 are built, which closes part 2. Item 17, the first of part 3, is next.

**Done:**

- `9ede081` feat: a difference of two runs over their fluids' whole overlap (item 14)
- `2e8bb54` fix: a press in a view keeps its place, and a view's read goes first (item 15)

**Measured:**

- At 320 px, the press of VER-125 (l)'s test moved the views 62 px with the hold taken out, and at most 1 px with it.
- The kit's marks `k1`, `cut` and `words` list nothing in Analysis's states `run`, `quantities` and `relative`.
- The time to read a difference over the whole overlap was not measured again.

**Decided:**

- A difference's bar marks an end wherever a cell drawn lies past it, a typed end too, where a single run's map leaves
  a typed end unmarked.
- REV-8.16-1 records a gap in older code: a press in a view that kept the focus does not make it active again.

**Open:** No question for the author.

**Next:** The main session lands part 2 on its own branch, above #1062's `claude/happy-thompson-86we2s`, and opens its
pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`. It then links the two and branches part 3 from the landed
head. The next helper first updates the chain in both descriptions with part 2's number and ticks the gate's and the
documentation build's lines of part 2's, then builds item 17 of
`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`: `core/quantities.py:in_si`, the setting `units` in
`gui/web/settings.py`, `Look.units` and `Look.unit`, with `tests/tier1/core/test_quantities.py`, new.

How to work, learned here:

- The browser: set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` for `tests/gui/`, and
  `/opt/pw-browsers/chromium` with `NODE_PATH=$(npm root -g)` for the kit, after `npm ci` in `.claude/scripts/gui/` and
  `uv run just web`. The component tests need neither.
- The kit: `render_workbench.py --kit <out> --states <copy without measures> --json --only k1,cut,words --state-ids <ids>
  --shots <out>/shots`, one to two minutes for a state. The script has no `--help`: it takes the word as its output
  folder and fills the working tree. A state's `"viewport": [1440, 3000]` in the copy shows a long form whole.
- The answers: record with `OMP_NUM_THREADS` and its like unset, because the manifest records the threads. A recording
  also changes times, hashes and digits, so put back each file whose words did not change; but keep `gallery/solved`
  and `analysis/solved` whole or not at all, because their tests compare one file's numbers with another's. A `.bin`
  answer holds texts in its head too. The command compares every folder after it records one, so it fails until the
  last changed folder is recorded: join the commands with `;`, not `&&`.
- `data-held` is a form's own attribute for a held field, so a test's marker needs another name.
- A form's last section is now *Record* once its stage is built, so a test finds a section by its title or its actions,
  not by its place.
- A command past 120 s goes to the background by itself, so start it with `nohup` and a log.
- The commit hook refuses the whole Bash call, so commit in a call of its own, after `uv run ruff check .`: the formatter
  wraps no docstring.
