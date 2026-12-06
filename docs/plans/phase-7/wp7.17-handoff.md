# WP7.17 hand-off

**Step.** Implement, done: items 1 to 8 ticked, both status lines delivered, the draft pull request
[757](https://github.com/willemsk/nanopnp/pull/757) opened (Opus 5.5 at high). The branch was last pushed at
`3b8ca49a`; the commits below land with this hand-back.

**Done.**

- `bc11cd13 docs: the End-of-phase report of Phase 7, run again on its tree (WP7.17 item 7)`: the report, the
  ledger recorded again, REV-7.17-2 opened.
- `c5e60f51 docs: Item 7: the End-of-phase report, ticked (WP7.17 item 7)`.
- `ca489ddd docs: the close's notes, the comparison's concept and the stream page (WP7.17 item 8)`.
- `39cbc4ac docs: Item 8: the notes and the stream page, ticked (WP7.17 item 8)`.
- `b56ed5f4 docs: WP7.17 delivered, both status lines (WP7.17)`.
- `docs: WP7.17 hand-off, implement done`: this note.

**Measured.**

- Implement before this helper: 1 session, 6 sub-agents, 1.9 agent hours, 0 touches.
- The report's `RUN` on `3b8ca49a`: the drift 438 s, the tube 118 s, the walks 251 s.
- `uv run just ledger`: 23 passed in 88 s; `test_field_read.py -k ver91`: 15 passed in 1.9 s;
  `test_reversal_potential.py`: 6 passed in 10.9 s; `uv run just docs`: passes.
- `uv run .claude/scripts/decisions.py --check` on `bc11cd13`: exit 0.

**Decided.**

- On 24 cores `union_deposit` (10.2 %) and `corrections` (5.1 %) are over RUL-7.16-1's twentieth; `reduce_map` is
  under (4.7 %). Criterion 10 has a cost over its threshold fixed or carried: carried as REV-7.17-2, `open`, for the
  ship to put to the author with REV-7.17-1 (RUL-P7.1-8). Its reading of the cause is the code's, not a measurement.
- The phase's cost in the report sums each pull request's plan and implement **Measured** lines, or its carry total
  where it gives one; touches exclude merges. 17 packages: 54.2 agent hours, 98 touches; 11 of 43 recorded first
  windows over 10,000 words.
- The WP7.17 plan's status line reads `delivered, 6 December 2026`, and the phase plan's roll-up lists WP7.17, as
  `finish.md` has the implement step do; the phase plan's own **Status** stays `in progress` for the ship's close.
- The *End-of-phase report*'s platforms line and QR-07's whole solve say "the ship's".

**Open.** None handed back. REV-7.17-1 and REV-7.17-2 wait for the author's ruling at the ship.

**Next.** `/np-ship phase 7` on Sonnet 5.5 at medium effort, on pull request 757 (a draft until the three platforms
pass, RUL-P7.1-5): `np-ship/phase.md` from its step 1, the review first; then REV-7.17-1 and REV-7.17-2 to the
author, the fold (`uv run .github/scripts/fold_notes.py 0.8.0`), `CITATION.cff`, the platforms' full run and QR-07's
whole solve (`python -m nanopnp.validation.speedup whole`), whose numbers fill the report's platforms line and
criterion 1. The merge takes `v0.8.0`.
