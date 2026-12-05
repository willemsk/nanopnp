# WP7.17 hand-off

**Step.** Plan, second helper done: the rulings are recorded and the plan is written whole but for the slots the
timing run fills, each marked **[first solves]**. Planned by Fable 5.2 at high effort, both helpers. Lanes: "Lanes
where they pay", by the author (RUL-p722-1); the plan's D12 says serial.

**Done.**

- `docs: WP7.17 hand-off, the rulings recorded and the items written`: the record
  `specification/history/wp7.17-the-close.md` with its `.holds.yaml`, §8.1's Phase 7 row, the phase plan's WP7.17
  entry with its record, [the plan](wp7.17-the-close.md) and this note.

**Measured.**

- 10 s: `nanopnp sweep plan` of the 27 points; five waves, one mesh of 44,316 elements, one charge build.
- 21: the grid's rows that the measured file holds, seven biases a salt. The question's preview said 18.
- 3,766 words in the plan, 1,650 outside *Grounding* and *Implementation details*: at the second cap exactly.
- Not measured: any solve.

**Decided.**

- The author's three answers are RUL-7.17-2 to RUL-7.17-4, and the note on ClyA-AS RUL-7.17-1. The questions'
  full wording was read from the main session's transcript, as the prompt held the labels alone.
- `G=$(git rev-parse --absolute-git-dir)/wp7.17` gained, untracked: `clya-as-close.sweep.yaml`, its plan
  `store/sweeps/clya-as-close-d0a3ef98c7e3/plan.json`, `clya-as-generated-0.5M-plus50mV.case.yaml` and
  `first-solves.sh`. `$G/reference/` is not built; item 1 builds it.
- The timing run is wider than the first note's one solve: the centre, the sweep's three cold points (0.05, 0.5 and
  3 M at +10 mV), one warm point, and the generated outline up to its charge. Each is a solve or a stage the build
  needs, kept in `$G/store`, and the cold points show before the plan is final whether the two end salts converge.
- VER-47's refusal test stays under REV-7.18-3's fix (the plan's D9): a close call the summary names.
- Not surveyed: whether `test_mms.py` runs inside four minutes.

**Open.** None with the author.

**Next.** The main session runs the `RUN` of the hand-back; its log is `$G/first-solves.log`, with a `TIMED` line
for each of `centre`, `member-0` to `member-3`, `collect` and `generated`, and each step's own `$G/<label>.log`. A
fresh `np-plan` helper then:

1. Reads this note, [the plan](wp7.17-the-close.md) and the logs. A step whose status is not 0, or a refusal in a
   log, is a finding for the author before the plan is final: hand back `ASK` with the evidence.
2. Reads `$G/run-centre/run.json` against the paper's row at 0.5 M and +50 mV (243.09 pA, 4.862 nS, 0.6565,
   0.5729 nm³/ns), for the sign of `current_A` and `eof_m3_s` and the shape of `transport_number`, and
   `$G/store/sweeps/clya-as-close-d0a3ef98c7e3/dataset.json` for a row's keys.
3. Fills each **[first solves]** slot of the plan: the In brief's machine hours; D5's ladder, the count and ratio
   of `Session.mesh_error` whose finest mesh fits 15 GiB, from the centre's peak; D7's projection, three cold and
   24 warm solves, five cold ones on the generated outline and the ladder, against six hours; the grounding's
   line; the signs in *Implementation details*; *Open questions*. It trims as many words as it adds outside
   *Grounding*.
4. Sets the status to **planned, not started**, and the phase plan's WP7.17 entry to `[Planned]`, updates
   `docs/plans/phase-7/current.md`, runs the self-check of `.claude/skills/np-plan/review.md`, commits
   `docs: WP7.17 implementation plan`, opens the plan's pull request `docs: plan WP7.17: the close of Phase 7`,
   and hands back `DONE` with the manager's summary.
