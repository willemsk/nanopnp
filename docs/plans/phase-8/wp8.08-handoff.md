# WP8.08 hand-off

**Step.** Implement: every item ticked, 1 to 10. Finishing is next (`.claude/skills/np-implement/finish.md`,
*Keeping the record straight* and *Finishing*). The branch is `claude/elegant-babbage-oofv8w`; no package PR is open
yet.

**Done.**

- `c3088c3` fix: the round-2 verdicts acted on (WP8.08 item 10)
- `66e98ec` docs: WP8.08 item 10 ticked (WP8.08 item 10)

**Measured.**

- The groups table in View at 1440 by 900: 431 px wide in a region of 392 px, scrolled 39 px to its end.
- `tests/tier1/test_gui_molecular.py` and `tests/tier1/test_gui_views_others.py`: 28 passed, about 165 s at
  `-n 2 --dist loadfile` (needs `NANOPNP_CHROMIUM` set to `/opt/pw-browsers/chromium-*/chrome-linux*/chrome`, as the
  gate sets it, or the browser tests skip).

**Decided.**

- Item 10's record is `docs/design/reviews/2026-12-10-molecular-2.md` (round 1's record holds the date's plain name).
- REV-8.08-2, the cut that cuts nothing seen, deferred to WP8.09 as the author asked. Nothing for WP8.16: no card was
  a wish. No note states a general rule, so no chore after the merge folds one (RUL-p801-5).
- VER-106 (f) failed in two of five runs of its file before its added `drawn(page, structure)`, with and without
  item 10's change to the table; passed in each run after it.

**Open.** None.

**Next.** Finish the package by `.claude/skills/np-implement/finish.md`: the delivered summary under the WP plan's
**Status** line (`docs/plans/phase-8/wp8.08-molecular.md`), the phase plan's WP8.08 section and roll-up
(`docs/plans/phase-8/phase-8-the-workbench-rebuilt.md`), the stream's `docs/plans/phase-8/current.md`, a check of
`changelog.d/wp8.08.md` and the knowledge-log note; commit, then open the PR by `.claude/workflow/finish.md`'s *PR
contract* (origin has the branch). First command: `git log --oneline -5`.
