# WP7.04 hand-off

## Step

Plan, second helper: the plan is finished on the author's ruling, self-checked and committed; its pull request
is open. The plan step ends here.

## Done

- `0f3086a` `docs: WP7.04 implementation plan`: the plan, the specification's NOTEs and VER-91, the ruling record
  with its holds file, REV-7.04-1, the Phase 7 plan's two rows and the stream's page.
- `docs: WP7.04 hand-off, plan done`: this note.

## Measured

By a spike outside the repository, on `mesh_cylinder_pore(FIRST, maxh_nm=4.0, wall_h_nm=1.0)` and
`create("epnp-ns", order=3)`, each field set through `Set` and sampled by `sample_at` at ten nodes per cell:

- 9 × 10⁻¹⁵: the largest error, relative to the field's largest magnitude, of a cubic read back by the ten cubic
  basis functions at 20,000 random points, on the default branch; the pressure, of order 1, within 2 × 10⁻¹⁵.
- 4 × 10⁻¹⁴: the same on the logarithmic branch, `ln c` cubic.
- 5 × 10⁻¹⁵: the largest difference between that read and NGSolve's own point evaluation of a state that is no
  polynomial.
- 1.6 × 10⁻³: the error of the same cubic kept at the P2 nodes and read by six functions, as today.
- 595 and 273: the nodes of the whole domain at ten and at six per cell, on 124 cells.
- 3,556 words in the plan: 1,066 in Grounding, 872 in Implementation details, 1,647 outside both; 275 in the In
  brief.

## Decided

- The author's answer to D4 is RUL-7.04-1: "Read it exactly, at ten points per cell", against the recommendation,
  "Refuse".
- The ten points are the cubic's own Lagrange nodes, laid out per node set, not the six P2 nodes with four added:
  one basis per set then reads every lower order exactly, and only two places read a set's `cells` by column,
  `subdivided` and `fluid_outline_nm`.
- The XDMF export keeps six-node cells at every order, as XDMF and `meshio` name no ten-node triangle. That, and
  an export's statement of order and branch, is REV-7.04-1, deferred to WP7.11.
- The parts (a) to (f) of VER-91's Tier 1 test stand in the plan's *Implementation details*, not in its
  verification table, to hold the cap of 1,650 words outside the two long sections.
- The Phase 7 plan's entry of WP7.04 is left as written; its open decision 13 and its verification row are
  brought to the ruling.
- The pull request's boxes for the push gate and the documentation build are unticked: the land of this hand-back
  runs both, and whoever sees `land: pushed` ticks them.
- AZ2's and AZ5's lines in `holds-now.yaml` and RUL-7.04-1's keep `open: WP7.04`; item 7 of the plan drops it.

## Open

None.

## Next

The author merges the plan's pull request, `docs: plan WP7.04: The fields`. Then `/np-carry wp 7.04` builds from
`main`: the first helper of the build reads `docs/plans/phase-7/wp7.04-the-fields.md` and starts its item 1 in
`src/nanopnp/post/fields.py` and `src/nanopnp/post/export.py`, checking it with

```bash
uv run pytest tests/tier1/test_analysis.py tests/tier1/test_figures.py tests/tier1/test_field_export.py
```
