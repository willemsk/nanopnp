# WP7.16 hand-off

**Step.** Plan, first helper: the draft is committed with its grounding and its drafted decisions; three decisions
wait for the author.

**Done.**

- `d28cdc3` docs: WP7.16 plan draft (`wp7.16-the-speed-up.md`); this note after it.

**Measured.** No cost was timed (AZ6). On `e715582`, NGSolve 6.2.2608, 4 cores, Xeon at 2.30 GHz, 15 GiB:

- Session 03's case at `numerics.mesh` 0.175 and 0.175: 16,562 cells, 8,463 vertices, meshed in 1.5 s.
- The same at 0.068 and 0.068: 108,512 cells, 54,723 vertices, meshed in 10.7 s.
- A held UMFPACK inverse after `Update()` against a fresh one: a difference of 0.0.
- A Jacobian and a residual on 1, 2 and 4 threads against the serial ones, 10,554 unknowns: 0.0.
- Threads inside `ngs.TaskManager()` with nothing set: 4, and still 4 under `OMP_NUM_THREADS=1`.

**Decided.**

- Lanes: the author answered "Lanes where they pay"; the draft's D8 is serial, 50 minutes against 40.
- The thresholds are registered from WP56's recorded numbers, before REV-282's trial: AZ6 and RUL-P7.1-8 over the
  item's "before it sets its thresholds". Q1's question says so.
- QR-07's case is the tube at 108,512 cells, not the ClyA reference mesh, which has 44,316.
- The draft's words outside *Grounding* are 1,438 of 1,650: trim its *Decisions* rows when the rest is written.
- `uv run --with mkl` was refused by this session's permission classifier. The build's PARDISO leg needs the
  author to allow it; otherwise it records "not run" and REV-281 stays open on that part.

**Open.** Handed back as `ASK`, the options in the hand-back:

1. "How large may each part of a solve be before this package must fix it or leave it as an open item? Today
   nothing is written down: when a 16,000-cell tube was last timed it took 13 minutes, 72 % of it building the
   equations, and each step of the corrected model took 3 to 4 times a classical step. Your earlier ruling asks
   that each limit is written down before anything is timed, and that no speed factor is promised (AZ6)."
   Options: Half, twice, a twentieth (Recommended); Tighter: a third, one and a half times, a fiftieth; Looser:
   two thirds, three times, a tenth.
2. "What should the requirement on a large solve promise? Today it says that a production-sized solve, about
   120,000 cells, takes 'acceptable' time and memory on a laptop, which cannot fail. You ruled that this package
   puts seconds and gigabytes on a named machine in its place (BC12). Open is which machine, and how the number
   follows from the timing." Options: The timed solve on the development machine, with a margin (Recommended);
   Also timed on your laptop; A limit you name now.
3. "When the equations can be built on several processor cores, should a plain run use every core without being
   asked? Today they are built on one core, while the linear solver already takes every core unless a count is
   set. A trial on a small problem gave identical numbers on 1, 2 and 4 cores. The change is kept only if it is at
   least one and a half times faster on four cores." Options: Every core unless a count is set (Recommended); Only
   when asked.

**Next.** Read `docs/plans/phase-7/wp7.16-the-speed-up.md`, then `.claude/skills/np-plan/rulings.md`. Record the
three answers as `specification/history/wp7.16-the-speed-up.md` with its `.holds.yaml` (RUL-7.16-1 to RUL-7.16-3)
and move D2, D5 and D6 to them. Write the rest of the plan, replace its status line, and edit
`docs/plans/phase-7/current.md` and the phase plan's WP7.16 entry. Run `review.md`'s self-check, commit
`docs: WP7.16 implementation plan`, open the plan's pull request and hand back `DONE`. First command:
`git log --oneline -3`.
