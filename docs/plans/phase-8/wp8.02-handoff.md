# WP8.02 hand-off

**Step.** Plan, finished: [the plan](wp8.02-the-alternative-measured.md) is planned, not started, its self-check
run. Drafted by Fable 5.2 at high effort, finished by Opus 5.5 at high. The plan's pull request waits for the
author's merge, which approves it.

**Done.**

- `docs: WP8.02 plan draft`: the draft and the first note.
- `docs: WP8.02 implementation plan`: the rulings RUL-8.02-1 and RUL-8.02-2 in
  `specification/history/wp8.02-the-alternative-measured.md` and its `.holds.yaml`; the plan's In brief, D1 and
  D8 ruled, *Open questions* none; the phase plan's WP8.02 entry and status line; the stream's page; this note.

**Measured.**

- 3,535 words in the plan; 1,602 outside Grounding and Implementation details; 973 in Implementation details;
  270 in its In brief.
- 445 words in `docs/plans/phase-8/current.md`, 187 in its In brief.

**Decided.**

- The author answered "Both, side by side (Recommended)" (D1, RUL-8.02-1) and "Numbers, pictures and a page to
  try (Recommended)" (D8, RUL-8.02-2). The draft's details and work items stand as drafted for them.
- WP8.01 is merged and tagged `v0.8.0-alpha.18`.
- The self-check gave one fix: *Out of scope* now names the owners of the author's-machine measure (the
  performance package, REV-258) and the screen-reader pass (RUL-P8.2-14).

**Open.** None.

**Next.** After the author merges the plan's pull request, a fresh `np-implement` helper: run
`/np-implement wp 8.02` from `main`, which opens the package's own branch and PR (the core's *The package's PR and
branch*), and starts at item 1 of `docs/plans/phase-8/wp8.02-the-alternative-measured.md`: the `git fetch` and
`git checkout` of `2da6e04d` in its *Implementation details*, then the fixture's `RUN`,
`bash spikes/wp8.02/fixture/fixture.sh`, logged to `<git dir>/wp8.02-fixture.log`.
