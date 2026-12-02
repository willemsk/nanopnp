# WP7.04 hand-off

## Step

Plan, first helper: the draft is written and grounded on `fc98102`; one decision, D4, is with the author.

## Done

- `docs: WP7.04 plan draft`: `docs/plans/phase-7/wp7.04-the-fields.md` and this note.

## Measured

By two spikes outside the repository, on `mesh_cylinder_pore(FIRST, maxh_nm=4.0, wall_h_nm=1.0)`, model
`epnp-ns`, each field set through `Set` and sampled by `fields_of`:

- 5 × 10⁻¹⁵: the largest error, relative to the field's largest magnitude, of a quadratic read back between
  nodes by the six P2 basis functions, over 20,000 random points, both branches.
- 2.6 × 10⁻³: the same error of today's read on the four-triangle split.
- 5 × 10⁻¹⁵: the largest difference between the P2 read and NGSolve's own point evaluation of a state that is
  no polynomial, the P1 pressure among its fields.
- 0.9 s: 10⁶ points located and read among 85 fluid cells, 0.8 s of it the search.
- 2,494 words in the draft: 836 in Grounding, 358 in Implementation details, 1,300 outside both, before the
  In brief.

## Decided

- Seven of the eight decisions are settled by a ruling or decided by the plan; the draft's table gives each
  its source. Close calls the report
  names: `plot_field` keeps its shading of the nodal values (D6, on REV-270's "On one run this is drawing");
  a read concentration may be negative between nodes on the default branch and is shown, not clipped (D2);
  the file is written on demand at `<run>/fields.npz` and the run record is unchanged (D5).
- No library reader of a run's fields file by its folder is added: `AnalysisModel.fields` keeps its own read
  and cache on the new path, and WP7.05's facade owns the rest.
- The tolerance of the Tier 2 row, 10⁻¹⁰, is argued in the draft before any run on example 01.
- The finishing commit still owes, beside the sections the draft marks: VER-91's row in
  `specification/07-verification/02-tier-1.md`; a NOTE beside IF-07's in `specification/03-requirements.md`
  on a field read between nodes; IF-07's NOTE and §5.3.1's NOTE on `outputs:` for D4 as ruled; Appendix A's
  rows of FR-30, FR-32 and IF-07; `holds-now.yaml`'s lines of AZ2 and AZ5, edited in place; the ruling record
  `specification/history/wp7.04-the-fields.md` with its `.holds.yaml`; a work item that sets REV-270 `fixed`;
  the stream's `current.md`.
- *Out of scope* defers an exported field's statement of its order and branch to WP7.11: judge whether it is a
  review item, `REV-7.04-1`, or already WP7.11's entry.

## Open

D4, handed back as one question: "What should the program do when the fields of a run solved with
third-order elements are asked for?" Options: "Refuse, and say why (Recommended)"; "Read it exactly, at ten
points per cell"; "Read it through the solver library".

## Next

Read the draft, `docs/plans/phase-7/wp7.04-the-fields.md`. Record the author's answer as RUL-7.04-1, as
`.claude/skills/np-plan/rulings.md` says. Where the answer is not "Refuse", ground D4 again in
`src/nanopnp/post/export.py:sampled_fields` and `p2_nodes`, and rewrite D4, D1's order check, item 4 and
row (f). Then write the In brief, the work items with their executors, and the rest of the list under
*Decided*; run the self-check of `.claude/skills/np-plan/review.md`; count the words with

```bash
wc -w docs/plans/phase-7/wp7.04-the-fields.md
```

and commit `docs: WP7.04 implementation plan`.
