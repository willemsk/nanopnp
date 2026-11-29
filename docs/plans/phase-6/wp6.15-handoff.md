# WP6.15 hand-off

**Step.** Plan, first helper of two: the draft is committed and D1 is handed back as an `ASK`. The plan is
not final and has no pull request.

**Done.**

- `ce34483` docs: WP6.15 plan draft ([the draft](wp6.15-the-iterative-solver.md), `docs/plans/index.md`,
  `docs/project/decisions.md`).

**Measured.** The draft's *Grounding* holds every number; no iterative solve ran at a rung. Words: 3,512 in
all, 1,650 outside *Grounding* and *Implementation details*, 834 in the latter, 274 in the In brief.

**Decided.**

- The author chose Fable 5.2 at high effort to plan this package (§8.2.56 BF9); the status line names it.
- The planning scripts were in the session's scratchpad and are gone; *Grounding* holds each fact they gave.
- `decisions.py` lists D1 as "session, own call" until its row ends "ruled by the author".
- The draft is written for the recommended answer. Its In brief, D1, D8's bracketed sentence, *Out of scope*
  and *Open questions* change with the ruling.

**Open.**

> How much of the iterative solver does this package build? Today there is none: the direct solver took 6 GB
> and 51 seconds for one step on the 3D pore, and you ruled the iterative solver first. The specification's
> solver has two parts, one for the electric potential and the ions and one for the fluid flow (NUM-22). The
> 3D pore test and the measure you asked for use the first part alone. No 3D test solves the flow, and whether
> the flow is built in 3D is your ruling after the next package prices it. The phase plan lists both parts, so
> leaving one out is yours to decide. "Both parts now" is the more general option: it finishes the solver as
> the specification words it.

Options: "Potential and ions now (Recommended)"; "Both parts now".

**Next.** The second helper of the plan, with the author's answer in its prompt:

1. Read `docs/plans/phase-6/wp6.15-the-iterative-solver.md`, then `.claude/skills/np-plan/rulings.md`,
   `.claude/skills/np-plan/review.md` (*The self-check*, *The manager's summary*) and
   `.claude/workflow/finish.md`.
2. Record the answer as `rulings.md` says: a new record `specification/history/65-*.md`, row BO1, with
   §8.2's map in `SPECIFICATION.md` and `specification/history/holds-now.yaml`.
3. **If "Potential and ions now":** D1's row states the choice and ends "ruled by the author" with BO1. Write
   the draft's amendment of NUM-22, with its bracketed sentence, and its NOTE into
   `specification/06-numerics.md`. In the Phase 6 plan, amend WP6.15's entry to the block `(φ, c_i)`, WP6.16's
   entry so that its trial tries the `(u, p)` block, open decision 25 to settled, and the status line.
4. **If "Both parts now":** the `(u, p)` block has no grounding. Ground it first on a five-field 2D benchmark
   (`tests/tier2/test_electroosmosis.py`): the multiplicative split, a two-level cycle on the velocity, the
   Schur complement by `selfp` or the pressure mass matrix, and the pressure's `NumberSpace` constraint of
   `CoupledModel.space`. Then add its decisions, items and rows; if the caps cannot hold them, hand back
   `ASK` proposing two packages.
5. Set the status line to "planned, not started", the In brief's **Your call** to the approval question, and
   *Open questions* to "None". Update `docs/plans/current.md` (its *Handoff Rules*).
6. Run the self-check, then `uv run .claude/scripts/decisions.py` and
   `uv run .claude/scripts/index_records.py`. Commit `docs: WP6.15 implementation plan`, naming NUM-22,
   CON-07 and BN1; overwrite this note and commit it.
7. Open the pull request by *The PR contract* if `origin/<head>` exists, and hand back `DONE` with the
   manager's summary, `land: yes`. Close calls for it: the solver departs from "multigrid per scalar block"
   on measured counts; the time mark is predicted to be as likely missed as met; three runs and their median
   decide it; the solver is weak on stretched elements.
