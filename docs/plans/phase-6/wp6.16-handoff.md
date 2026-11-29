# WP6.16 hand-off

## Step

Implement, items 1 to 4 done and committed; items 5 and 6 remain. The main session lands items 2 to 4 before the
next helper starts.

## Done

- `cbfd44b` `feat: the indicator's axis and the restored factor by measure`: item 2, D2 and D3, Verification's
  rows 4 to 6, NUM-27's NOTE.
- `064f52b` `test: VER-84, Maxwell-Hall access conductance on a 3D mesh`: item 3, D4 and D5, VER-84's row and
  NOTE, CON-01's NOTE, Appendix A's CON-01 row, item 3's Outcome.
- `docs: WP6.16 hand-off, implement`: this note, the ticks of items 3 and 4 (the checkpoint).

## Measured

- Item 2's four test files: 70 passed in 6.8 s.
- Row 5 on the small pore: `∫ ∂z psi` over the fluid is `πa²` within 1.34 × 10⁻⁴. Row 6: `indicator_eof`
  under `PLANAR_3D` is `scales.volumetric_flow_m3_s · πa²` within 1.34 × 10⁻⁴.
- VER-84: item 3's Outcome in the plan holds both meshes' numbers (0.194 % each; 19.0 s and 60.6 s).
  Peak memory was not re-measured; *Grounding*'s 0.49 and 1.14 GiB stand.

## Decided

- `create("pnp-ns", ...)` takes no `classical` option (the builder fixes it), so the trial's children build
  `pnp-ns` without it.
- VER-84's analytic conductivity is `bulk_conductivity_S_m(model.electrolyte, 1.0)`, the model's own.
- `tests/tier1/test_qoi.py` now builds the small pore's 3D mesh for row 6; the module was pure before.

## Open

None.

## Next

1. Read `.claude/workflow/helper.md`, this note, `.claude/skills/np-implement/SKILL.md` with `wp.md`, and
   [the plan](wp6.16-ver-17-on-a-3d-mesh.md). Work on `ccr-c673cc9f-c36jx2`, the head of PR #640.
2. Start at item 5, *Implementation details*, item 5: `git checkout -b prototype/wp6.16-flow-3d
   ccr-c673cc9f-c36jx2`, write `prototype/flow_3d.py`, commit it as `chore: prototype, the flow in 3D`, run
   child 1's first mesh in the foreground, `git checkout ccr-c673cc9f-c36jx2`, and hand back the plan's `RUN`
   with `land: no` for the prototype (the package branch carries nothing new).
