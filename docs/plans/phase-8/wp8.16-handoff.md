# WP8.16: hand-off

**Step:** Implement. Items 9 to 13 of part 2 are built. Item 14 is next; part 2 closes at item 16.

**Done:**

- `ee34e0b` feat: a plot's and a table's copies and saves under one Export button (item 9)
- `db5d746` fix: Export's menu stands in the page only while it is open (item 9)
- `6e3a2bc` feat: a molecule's switches drawn as icons (item 10)
- `62caf46` feat: a contour drawn as an ink line over a casing (item 11)
- `ef2493c` feat: a folded Record section of what a stage recorded (item 12)

**Measured:**

- The contour's test finds about 115 pixels of ink beside the ground in each theme, and none with no casing.
- `just web-answers all`: 90 to 94 s.
- The kit's marks `k1`, `cut` and `words` list nothing in the new states `plot-export`, `protonation-record` and
  `density-record`, nor in `view-clipped`.

**Decided:**

- An entry's hint in the *Export* menu is drawn by the style sheet from `data-tip` and said as its description, so that
  its name stays the label alone, which axe holds it to.
- A switch whose icon the strip lacks is drawn as its label.
- A stage's hash also shows in the tooltips of the project map's chips, which read the same `tip`.
- *Record* writes a length with the prefix of its own size, as "50 pm", where *Built* writes "0.05 nm" by `look.text`.
- The plan's Outcomes hold the contour's widths and *Record*'s ångström, degrees and long lists.

**Open:** No question for the author.

**Next:** The main session lands. Part 2's pull request opens at item 16, so part 1's chain still says that it is not
opened. The next helper builds item 14 of `docs/plans/phase-8/wp8.16-the-audit-and-polish.md`:
`src/nanopnp/plot/data.py:difference_grid`, `in_window`, `scenes.py:difference`, `api/project/exports.py:_map` and
`suites/analysis.py:quantities`.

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
  answer holds texts in its head too.
- A form's last section is now *Record* once its stage is built, so a test finds a section by its title or its actions,
  not by its place.
- A command past 120 s goes to the background by itself, so start it with `nohup` and a log.
- The commit hook refuses the whole Bash call, so commit in a call of its own, after `uv run ruff check .`: the formatter
  wraps no docstring.
