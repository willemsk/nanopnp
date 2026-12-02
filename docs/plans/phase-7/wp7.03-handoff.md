# WP7.03 hand-off

**Step.** Plan, first helper: the draft is committed and one question is with the author. The plan is not
finished and has no pull request.

**Done.**

- `2f685e8` `docs: WP7.03 plan draft`: the draft,
  [`wp7.03-the-run-record-and-the-quantity-catalogue.md`](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  with its Decisions (D4 open), its Grounding on `1c8c6a1`, and drafted details, items and verification rows.
- `docs: WP7.03 hand-off, plan draft`: this note.

**Measured.**

- 12 places parse `run.json`, in 9 modules of `src/nanopnp`; 0 `run.json` files are committed.
- 5 tables turn a key's suffix into a unit; their union is 15 suffixes; the shipped outputs write 6 of them.
- The draft: 3,033 words; 1,520 outside Grounding and Implementation details (cap 1,650); details 602.

**Decided.**

- The author chose Fable 5.2 at high effort as the planning model, at the plan's start.
- One question goes to the author, D4. The close calls the draft decides and does not ask:
  - `nanopnp inspect` still lists a record of another schema key by key: IF-02's NOTE on reading says so, and
    AZ5's refusal is the reader's (D5).
  - A script gets the typed record, with no plain-table twin: F4 allows the break, and the author chose the
    clean break in RUL-7.02-2 (D8).
  - The catalogue sits in `core`, not in the survey's `post`: `io/variables.py` reads it (D7).
  - A record that does not read for any reason is hidden as an old one is (D3).
  - `gui/web/tools.py:UNITS` stays out: reading it from the catalogue would change a screen.
  - VER-90, the catalogue's factors against pint, is proposed beyond the phase's verification row.

**Open.** The question handed back, verbatim:

> After the update to version 0.8, a project folder still holds the runs that version 0.7 made. You ruled that
> they are not shown and not converted, and that a study is run again (AZ5). Today a clean-up of the store keeps
> every stored result that any run's record names, and an export copies every run. Your ruling does not say what
> a clean-up and an export do with runs that are no longer shown. What should they do?

Its options: "Treat them as absent (Recommended)" and "Hide them, but keep what they hold".

**Next.** The fresh helper, `/np-plan wp 7.03`, with the author's answer in its prompt:

1. Read the draft, then `.claude/skills/np-plan/rulings.md`. Record the answer as RUL-7.03-1 in
   `specification/history/wp7.03-the-run-record-and-the-quantity-catalogue.md`, with its `.holds.yaml`.
2. In the draft, write D4's row and keep the one line of *D4* in Grounding that the answer selects; set
   item 2 and the `tests/tier1/test_project.py` row to it; empty *Open questions*.
3. In the same commit, the specification: VER-89 and VER-90 in `specification/07-verification/02-tier-1.md`
   and their rows in `specification/a-traceability-matrix.md` (FR-25 and QR-08 for VER-89); a NOTE in
   `specification/05-software-design/03-3-provenance-manifest.md` on the record's schema, its one reader and
   its refusal; IF-02's NOTE on reading, the run directory whose record is of another schema; D4's ruling where
   §5.3.5 or §5.3.2 describes the clean-up and the export.
4. Give each work item its test files and its executor, add the checkpoints, set the status line (this helper:
   Fable 5.2 at high effort; then yours), and keep the caps.
5. Replace the In brief and the Position of `docs/plans/phase-7/current.md`: it still says WP7.02 awaits its
   merge, and WP7.02 is merged.
6. Run *The self-check* of `.claude/skills/np-plan/review.md`, commit `docs: WP7.03 implementation plan`,
   delete nothing of this note (the ship does), open the plan's pull request
   `docs: plan WP7.03: The run record and the quantity catalogue` once `origin/claude/festive-thompson-d2pfgb`
   holds the commit, and hand back `DONE` with the manager's summary.
