# WP7.13 hand-off

**Step.** Plan, first helper: the draft holds its `### Decisions` and `### Grounding`; two decisions are with
the author.

**Done.** `eca933a` docs: WP7.13 plan draft; this note's commit, docs: WP7.13 hand-off, plan draft.

**Measured.** In the draft's Grounding, and nowhere else.

**Decided.**

- The author chose Fable 5.2 at high effort, and "Lanes where they pay (Recommended)": judge D9 once the items
  are drafted. A likely split, after a serial item for `estimate`'s signature:
  the estimator, its Tier 1 test and marks (a) to (c) (`post/mesh_error.py`, `tests/tier1/test_mesh_error.py`,
  `tests/tier2/test_mesh_error.py`) against the sweep's side and the command (`sweep/`, `api/`, `cli/`, their
  Tier 1 tests); mark (d), the ledger and the records after the join.
- The proof is VER-100. The rulings are RUL-7.13-1 and RUL-7.13-2, in
  `specification/history/wp7.13-the-mesh-error-estimate.md` with its `.holds.yaml`.
- Drafted, not in the plan yet. `MESH_ERROR` joins `SWEEP_ONLY_OUTPUTS`; `_lines_by_rest` takes the path it
  leaves out. `SweepPlan` gains `mesh_error` and `ladders`, each line coarse to fine, written by
  `document_record` only where asked. `MemberResult` gains `elements`, in its row only where set, which
  `_run_point` sets from the mesh artefact's summary where the plan asks. `collect` writes `mesh_error` and
  `mesh_error_notes` only where asked, one entry per line and quantity: `line`, `quantity`, `value`,
  `elements`, `values`, `orders`, `order`, `extrapolated`, `estimate`, `safety_factor`, `floor`, `bar`,
  `verdict`; the floor and the element order come from `plan.case(index)`. `dataset_lines` prints the table.
  `estimate` takes the floor and the element order, and refuses under three values.
- The plan's commit amends: NUM-32's NOTE (D2 to D4, D7's grading); §5.3.1's NOTE on `outputs` and §5.3.4;
  VER-100 in Tier 2's table with its NOTE, and Appendix A's FR-46 row; the phase entry's WP7.13 text and
  verification row, with a line in `phase-7-record.md`; `docs/plans/phase-7/current.md`. The build sets
  REV-286 to `fixed` and writes the knowledge concept and its log note.
- The draft holds 1,012 words outside `### Grounding`, against 1,650 at most: move D6's marks into the
  Verification table and fold D8 into the Pointers.
- Against a recommendation. Question 1, three meshes: `meshes=3` is the default and the bar is `3 δ` unless the
  user asks four; the sweep's output only: no command, no `Session.mesh_error`, the guide shows the axis to
  write. Question 2, leave it out: no mark (c), the phase's row and Appendix A's name three benchmarks, and
  mark (b)'s second half still proves `floor`; a benchmark with an exact current: stop, `/np-plan amend 7`.

**Open.**

1. "A user will be able to ask how far a result may be from the answer on an ever finer mesh: the program
   solves the case again on finer meshes and reports the result with an error bar (FR-46). Today no result
   carries one; a user can sweep the mesh's size by hand and compare the numbers. The requirement says 'on
   request' and not how the request is made, nor how many meshes it solves. How should a user ask?"
2. "The estimate has to be proved on problems whose answer is known. The phase plan proposed to show its
   convergence order on four benchmarks. On one, the limiting current of a thin film (VER-16), the prototype
   finds nothing to show: between the test's mesh and finer ones the current changes by less than the solver's
   stopping tolerance lets the estimate read, and its 1.7% distance from the textbook value is the formula's
   approximation, not the mesh's. The order shows on the other three. What should the proof require there?"

**Next.** Read the draft, `docs/plans/phase-7/wp7.13-the-mesh-error-estimate.md`, and the answers in your
prompt. Record them as `.claude/skills/np-plan/rulings.md` says, then finish the plan as
`.claude/skills/np-plan/wp.md`'s *What to write* and *Finishing* say, reading `.claude/workflow/lanes.md` first.
