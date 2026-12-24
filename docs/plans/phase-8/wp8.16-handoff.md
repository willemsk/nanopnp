# WP8.16: hand-off

**Step:** Implement, part 4. Items 23 and 24 are done; item 25 is handed back as four `WORKER`s.

**Done:** Item 23 (`b55d1b3`): every screen measured, the faults fixed, `docs/design/audit/wp8.16.json`; REV-p801-3,
REV-p801-4 and REV-8.16-1 `fixed`, REV-8.16-2 new. Item 24 (`d178d27`): `wp8.16-criteria.md`, 40 pass and 15 not
applicable, four faults fixed, QR-16's row.

**Measured:** On `8145925`, before the rebase, with the two items' changes: K1 0 of 404 runs fail, K2 0 of 808,
`cut` 0 of 808, `words` 0 of 203, K3 210 of 210 in both themes, K11 met.

**Decided:** Nothing that a record does not hold.

**Open:** No question for the author. In `web/tests/suites/library.test.ts` the test of the chooser at 320 px stands
last: before the others it made one or two miss a press, and the cause is not found.

**Next:**

1. **The rebase** onto part 3's reviewed head (`9e69c23`) is done: every recorded answer agrees with the server, and no
   number is shared.
2. **Measure again**, once the last code of this part is in, by what the three reviews change:
   - Study: `runs`, `runs-tabs`, `overview`, `setup`, `before-run`, `manifest`, `differences`, `variable`, `sweep`,
     `sweep-crossed`, `sweep-linked`, `sweep-sample`, `sweep-known` and the keys (Convergence, Points, a sweep's boxes).
   - Analysis: `map`, `comparison`, `relative`, `differences`, `streamlines`, `measured`, `map-si`.
   - Molecular: `ensemble`, `protonation-record`, `built-si`. Meso: `density-record`, `charge`, `charge-si`.
     Continuum: `mesh`, `mesh-quality`.
   - Physics: `conditions`, `names`, `si`. Frame: `changes`, `problems`, `settings`.

   Then name the new head in the `about` of `wp8.16.json`.
3. **Item 25:** the four reports are in `.git/wp8.16/ledger/{1,2,3,4}.md`. Read them, check each `does not hold` in the
   code yourself, fix it where the fix is small or write it as a review item, write
   `docs/design/audit/wp8.16-ledger.md`, and change the status line of `audit-ledger.md`.
4. Item 26 is the checkpoint, 27 the records, 28 the digest. The record's `looks` are for the digest.

Part 4's pull request is not opened: its base is `claude/happy-thompson-86we2s-part3`, which `np-pr-base` names when
the part closes. Run `tests/tier1/architecture/test_written_architecture.py` whenever a test file is added.

How to work, learned here:

- The browser: set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` for `tests/gui/`, and
  `/opt/pw-browsers/chromium` with `NODE_PATH=$(npm root -g)` for the kit, after `npm ci` in `.claude/scripts/gui/` and
  `uv run just web`. The component tests need neither.
- The kit on a few states again: `.git/wp8.16/m.sh <name> <states file> k1,k2,cut,words <ids>` writes
  `.git/wp8.16/audit/<name>.json` and its shots, and `write.py` beside it writes `wp8.16.json`. Put your worktree's path
  in both, and build the page first.
- The answers: record with `OMP_NUM_THREADS` and its like unset, because the manifest records the threads. A recording
  also changes times, hashes and digits, so put back each file whose words did not change; but keep `gallery/solved`
  and `analysis/solved` whole or not at all, because their tests compare one file's numbers with another's. A `.bin`
  answer holds texts in its head too. The command compares every folder after it records one, so it fails until the
  last changed folder is recorded: join the commands with `;`, not `&&`.
- A command past 120 s goes to the background by itself, so start it with `nohup` and a log.
- The commit hook refuses the whole Bash call, so commit in a call of its own, after `uv run ruff check .`: the
  formatter wraps no docstring.
- `NANOPNP_REQUIRE_BROWSER=1` makes `tests/gui/` fail rather than skip where it finds no browser: with no variable set,
  a run that skips all reads as a pass.
