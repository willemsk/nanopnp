# WP7.17 hand-off

**Step.** Plan, finished by a fourth helper (Opus 5.5 at high): RUL-7.17-5 recorded and applied, the self-check run,
the plan's pull request opened; `DONE` handed back with the manager's summary. Lanes: "Lanes where they pay", by the
author (RUL-p722-1); the plan's D12 says serial.

**Done.**

- `docs: WP7.17 implementation plan`: RUL-7.17-5 in [the record](../../../specification/history/wp7.17-the-close.md)
  and its `.holds.yaml`; [the plan](wp7.17-the-close.md)'s D1, its grounding, `write_cases` and status
  **planned, not started**; the phase plan's WP7.17 entry `[Planned]`, its status and a verification row; the
  amendment in `phase-7-record.md`; `current.md`; this note.

**Measured.**

- Plan, before this helper: 1 session, 1 sub-agent, 0.5 agent hours, 3 touches; claude-fable-5-2 0.07 M out, 9 M
  cached, claude-opus-5-5 0.01 M out, 2 M cached.
- The plan: 3,838 words, 1,644 outside *Grounding* and *Implementation details*, 821 in the latter; its In brief 258.
- `$G/first-solves.log` (`G=$(git rev-parse --absolute-git-dir)/wp7.17`) holds the timing run the plan's D7 reads.

**Decided.**

- The relabelled bundle serves both cases: without `structure:` the charge step checks no residue, so the 27 solves'
  charge is unchanged and the two columns differ in the outline alone. Its new hash runs the charge and the solves
  again; the projection counted every solve.
- RUL-7.17-5 changes no clause: §5.3.1's NOTE on `inputs:` stands, the relabelled file meeting it.

**Open.** None.

**Next.** The main session lands this commit, then the plan's pull request, `docs: plan WP7.17: the close of Phase 7`,
waits on the author's merge. After it, `/np-carry wp 7.17` builds from `main` on Opus 5.5 at high effort, starting at
the plan's item 1 (`src/nanopnp/validation/paper.py`, `uv run pytest tests/tier1/test_paper_comparison.py`); the
reference folder of *Implementation details* is built first, under `$G/reference`.
