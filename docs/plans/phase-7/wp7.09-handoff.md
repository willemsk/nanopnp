# WP7.09 hand-off

## Step

Plan, first helper: the draft is committed, written for the recommended answer of the three decisions that are
with the author (D1, D2, D3). No ruling record, specification edit or pull request exists.

## Done

- `docs: WP7.09 plan draft`: `wp7.09-the-models-open-terms.md` (D1 to D8, grounded on `ffef379`, with
  implementation details, items and verification) and this note.

## Measured

- The draft: 2,952 words of 3,850; 634 in Grounding, 673 of 1,100 in Implementation details, 1,645 of 1,650
  outside; 273 of 275 in the In brief.
- Prototyped for D5: an order-1 `H1` field on the electrolyte with `mesh.MaterialCF(values, default=field)`;
  its gradient integrates to the jump within 10⁻¹³.
- Not measured: any ClyA solve. The cost is from example 05's 2,512 s on one core.

## Decided

- The author chose Fable 5.2 at high effort as the planning model (§8.2.56 BF9).
- D1's doubt, held by no record. PHY-07 gives the reference's hand-added term
  `(u*d(rho,r) + w*d(rho,z))*test(p)` and not the reference's own continuity row. Three readings: (A) its row
  is `∇·(ϱu)` and the term takes `u·∇ϱ` out, so the net row is today's `ϱ∇·u = 0`, the likeliest; (B) its row
  is `ϱ∇·u` and the sum is `ϱ∇·u − u·∇ϱ`; (C) mass conservation. The switch builds (C).
  `knowledge/09-comsol-reference-settings/04-physics-settings.md` holds neither the row nor the
  compressibility setting; the report's §2.5 prints both.
- D2: the frozen ClyA cases name no pore charge, and `nanopnp --env` reports no reference data. A cold single
  rung on ClyA is unsafe and the ladder refuses the switch, hence the warm solve from the ladder's state.
- Eight decisions, not six: the package owns five review items.
- Close calls for the report: D5 blends `ε_p` smoothly and does not assemble an edge term, which moves
  `2wcd-shell`; D1 adds a seventh guard walk, since the phase's verification row names VER-80; D6 builds the
  varying-density manufactured solution that WP7.12's entry lists.

## Open

1. "Which continuity equation does the model state for the flow?" Options: "Not settled now: build and
   measure (Recommended)"; "Today's equation is the model's"; "Mass conservation is the model's".
2. "Which cases stand for the reference case in the measurement?" Options: "The five as they are, plus the
   charged example pore (Recommended)"; "The five with the reference charge table"; "No measurement now".
3. "How large a change counts, as a move and as a re-pin's drift?" Options: "One part in a thousand for both
   (Recommended)"; "Tighter for the term"; "One percent for both".

## Next

Read the draft, `.claude/skills/np-plan/rulings.md` and `review.md`. Record RUL-7.09-1 to RUL-7.09-3 in
`specification/history/wp7.09-the-models-open-terms.md` with its `.holds.yaml`, and set each *Why/source*.

- Question 1, "Today's equation": drop D1's switch, D2, D6, items 1 to 3 and the guard walk; REV-223 closes on
  NOTEs at PHY-07 and NUM-04, and `physics/terms.py`'s note on `Velocity continuity` goes; the phase entry
  narrows, by `amend.md`. "Mass conservation": the switch defaults on, as `inertia`; `SOLVE_ALGORITHM_REVISION`
  moves; all thirteen walks are re-pinned under D3; the guard becomes the term off; PHY-07 and NUM-04 change.
- Question 2, "with the table": ground how a case names the delivered table (`charge/fields.py`; VAL-15's
  test) and make item 3 stop where it is absent. "No measurement": item 3 keeps the guard walk alone, and
  REV-223 stays open for Phase 12.
- Question 3: write the bounds into D3 and the *Verification* rows.

Then the finishing commit: the amendments the draft's *Pointers* name, `physics.density_continuity` in §5.3.1,
VER-80's seventh walk, VER-18's and VER-22's rows; the phase plan's WP7.09 entry and open decision 11;
`docs/plans/phase-7/current.md`; the self-check; `docs: WP7.09 implementation plan`; the pull request
`docs: plan WP7.09: The model's open terms`.
