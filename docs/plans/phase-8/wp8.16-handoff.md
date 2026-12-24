# WP8.16: hand-off

**Step:** Implement. Items 17 to 22 are built, which closes part 3, the Units setting. Item 23, the first of part 4, is
next.

**Done:**

- `5b19297` feat: the setting *Units* and the library's conversions (item 17)
- `3b5a0e8` feat: texts, messages and Record in the units chosen (item 18)
- `92f825f` feat: maps, bars and charts in the units chosen (item 19)
- `1b74e47` feat: every box in the units chosen, typed values stored exactly (item 20)
- `b48ccd3` feat: the four screens under SI, and Units in the guide (item 21)

**Measured:**

- The kit's marks `k1`, `cut` and `words` list nothing in the states `si`, `charge-si`, `built-si` and `map-si`.
- 20,000 random concentrations shown in mol m⁻³ and typed back are stored as the same floats.

**Decided:** The plan's Outcomes under Items 18 to 21 say each.

**Open:** No question for the author.

**Next:** The main session lands part 3 on its own branch, above #1064's `claude/happy-thompson-86we2s-part2`, and opens
its pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`. It then links the three and branches part 4 from the
landed head. The next helper first updates the chain in the descriptions of #1062, #1064 and part 3 with part 3's
number, ticks the gate's and the documentation build's lines of part 3's, then builds item 23 of
`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`: the kit over the nine states files, each fault fixed, and
`docs/design/audit/wp8.16.json` (D1, D8).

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
- `NANOPNP_REQUIRE_BROWSER=1` makes `tests/gui/` fail rather than skip where it finds no browser: with no variable set,
  a run that skips all reads as a pass.
