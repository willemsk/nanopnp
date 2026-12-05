# WP7.16 hand-off

**Step.** Plan, second helper: done. The rulings are recorded, the plan is finished and self-checked, and its pull
request is open; the author approves it by merging.

**Done.**

- `d28cdc3` docs: WP7.16 plan draft.
- The commit after this note's predecessor, `docs: WP7.16 implementation plan`: the plan
  (`wp7.16-the-speed-up.md`), the record `specification/history/wp7.16-the-speed-up.md` with its `.holds.yaml`
  (RUL-7.16-1 to RUL-7.16-3), QR-07's row and NOTE, the phase plan's entry, status, row 13 and verification row,
  `phase-7-record.md`'s amendment, `current.md`, and this note.

**Measured.** Nothing new; the draft's probes stand in the plan's Grounding.

**Decided.**

- The author took all three recommendations: half, twice, a twentieth; the timed whole solve on the development
  machine with a margin; every core unless a count is set.
- `uv run --frozen --with mkl ...` was refused by the permission classifier and the author gave no permission:
  PARDISO is not timed, REV-281 stays open on that part for the close (D6; *Out of scope*).
- The tube's after-run has three variants, `plain`, `fresh` and `untasked`, so that D4 and D5 are each judged on
  one run's numbers against the other change held; the draft's separate `step` leg is folded into `whole`, whose
  per-call record gives the first and later factorisations.
- `whole`'s budget is 10,800 s, not the draft's 6,000 s.
- The plan's words outside Grounding and Implementation details are 1,650, at the cap: an Outcome may not grow them.

**Open.** None.

**Next.** After the author merges the plan's pull request, `/np-carry` starts the build: `/np-implement wp 7.16` on
Opus 5.5 at high effort, from `main` (the core's *The package's PR and branch*, step 1: no package PR, the plan on
`main`, so restart the session's branch from `origin/main`). Read `docs/plans/phase-7/wp7.16-the-speed-up.md` and
start at item 1. First command: `git fetch origin main && git log --oneline -3 origin/main`.
