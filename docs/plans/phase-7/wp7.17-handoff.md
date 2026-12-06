# WP7.17 hand-off

**Step.** Implement, items 1 to 5 done (Opus 5.5 at high); item 6 handed back as a `WORKER` (`general-purpose` on
Sonnet 5.5, high effort). No pull request exists yet; the branch was last pushed at `76228ac1`.

**Done.**

- `c160de1f fix: a manufactured solution's sources check the fits' range and branches on the domain (WP7.17 item 4)`.
- `cd7dea0d docs: Item 4: REV-7.12-1 fixed, ticked (WP7.17 item 4)`.
- `842f7390 test: drop VER-93 (c)'s two schema-refusal cases and their words (WP7.17 item 5)`.
- `ecb961d9 docs: Item 5: REV-7.18-3 fixed, ticked (WP7.17 item 5)`.
- `docs: WP7.17 hand-off, items 4 and 5 done`: this note.

**Measured.**

- `uv run pytest tests/tier2/test_mms.py`: 9 passed in 54 s (two new tests among them).
- `uv run pytest tests/tier1/test_names.py`: 18 passed in 3.8 s.
- The commit hook's Tier 1 at item 4: 2,130 passed in 418 s, before a VER-88 fix (no modal "would" in a message).

**Decided.**

- Item 6's "this record's four lines" are the four lines of `specification/history/wp7.17-the-close.holds.yaml`
  that end `open: WP7.17` (RUL-7.17-2 to RUL-7.17-5): the worker drops `; open: WP7.17` from each, as the close
  delivers them in its pull request; RUL-7.17-1 is left as it is. `holds-now.yaml`'s BC8, `open: Phase 7's close`,
  is this package and loses its `open:` the same way. WP7.01 to WP7.18 but WP7.17 are on `origin/main`.
- REV-7.18-3's file says why VER-47's test stays: it guards the case file's provenance, the schema identifier a
  document is read and upgraded under, a core mechanism in the test scope.

**Open.** None handed back. REV-7.17-1 still waits for its ruling (item 6 does not rule it; the ship puts it to the
author).

**Next.** Read the worker's reply. Run `uv run .claude/scripts/decisions.py --check`; if it fails, or the worker's
commit touches more than the item names, revert it and do item 6 yourself from the plan's work item 6. Then tick
item 6 in `docs/plans/phase-7/wp7.17-the-close.md` in its own commit (`docs: Item 6: ...`), and start item 7 from
the plan's *The report's numbers*: its two `RUN`s (the nightly drift over D10's nine files, then
`python -m nanopnp.validation.speedup tube` and `walks`) are one hand-back, in sequence.
