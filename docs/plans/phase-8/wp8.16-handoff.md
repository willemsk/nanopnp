# WP8.16: hand-off

**Step:** Implement, part 4. Items 23, 24 and 29 to 32 are done, and none of 29 to 32 is left. Item 25 is next.

**Done:** Items 29 (`ac062d3`), 30 (`3793c9a`), 31 (`7a4e27a`) and 32 (`515d9e6`), each with its Outcome in the plan.
`a3e05f9` closes the open point of the chooser's test at 320 px: the page was at fault (VER-120 (k)).

**Measured:** Item 23's kit run, on `8145925`, is older than all of these commits.

**Decided:** RUL-8.16-9 and RUL-8.16-10, for items 29 and 30.

**Open:** Items 31 and 32 have no ruling. The builder's prompt held their pull-in as text whose author is not
established, so the main session confirms the author's words and adds RUL-8.16-11 and RUL-8.16-12.

No table was compiled: `pdflatex` is not installed. A menu or list that opens may still wait up to 0.6 s in the case
that `a3e05f9` fixes for dialogs. `web/tests/browser.ts:aim` accepts a press on an element's ancestor, which hid that
fault.

**Next:**

1. **Item 25:** the four reports are in `.git/wp8.16/ledger/{1,2,3,4}.md`. Read them, check each `does not hold` in the
   code yourself, fix it where the fix is small or write it as a review item, write
   `docs/design/audit/wp8.16-ledger.md`, and change the status line of `audit-ledger.md`.
2. **Measure again**, once the last code of this part is in, by what the three reviews and items 29 to 32 change:
   - Study: `runs`, `runs-tabs`, `overview`, `setup`, `before-run`, `manifest`, `differences`, `variable`, every
     `sweep*` state and the keys (Convergence, Points, a sweep's boxes).
   - Analysis: `map`, `comparison`, `relative`, `differences`, `streamlines`, `measured`, `export`, `map-si`.
   - Molecular: `prepare`, `ensemble`, `protonation-record`, `built-si`. Meso: `density-record`, `density-probed`,
     `outline-blocked`, `charge`, `charge-si`. Continuum: `region`, `region-typed`, `mesh`, `mesh-quality`.
   - Physics: `conditions`, `names`, `value-refused`, `si`. Library: `chooser`, `chooser-picked`.
   - Frame: `changes`, `problems`, `settings`, `palette`, `help-glossary`, `open-project`, `drawer-900`.

   Then name the new head in the `about` of `wp8.16.json`.
3. Item 26 is the checkpoint, 27 the records, 28 the digest. The record's `looks` are for the digest.

Part 4's pull request is not opened: its base is `claude/happy-thompson-86we2s-part3`, which `np-pr-base` names when
the part closes. Run `tests/tier1/architecture/test_written_architecture.py` whenever a test file is added.

How to work, learned here:

- The browser: set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` for `tests/gui/`, with
  `NANOPNP_REQUIRE_BROWSER=1`, or a run that skips all reads as a pass. For the kit set `/opt/pw-browsers/chromium` with
  `NODE_PATH=$(npm root -g)`, after `npm ci` in `.claude/scripts/gui/` and `uv run just web`.
- The kit again: `.git/wp8.16/m.sh <name> <states file> k1,k2,cut,words <ids>`, then `write.py` beside it writes
  `wp8.16.json`. Put your worktree's path in both, and build the page first.
- The answers: record with `OMP_NUM_THREADS` and its like unset, and put back each file whose words did not change; but
  keep `gallery/solved` and `analysis/solved` whole or not at all.
- A command past 120 s goes to the background by itself, so start it with `nohup` and a log.
- Commit in a call of its own, after `uv run ruff check .`: the hook refuses the whole call.
