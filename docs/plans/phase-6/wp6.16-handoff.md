# WP6.16 hand-off

## Step

Implement, item 1 done and committed; items 2 to 6 remain. The main session lands item 1 before the next helper
starts.

## Done

- `cf81bc2` `feat: the gates' sampler on a mesh of either dimension`: D1 as *Implementation details*, item 1,
  says, with Verification's rows 1 to 3.
- `docs: WP6.16 hand-off, implement`: this note, item 1's tick and the plan's status line.

## Measured

- The four test files of item 1's done-criterion: 72 passed in 2.5 s.
- Sample points on a 2D mesh, against the code at `33f91ec`: bitwise equal on the slab (111), VER-17's 2D pore
  at `R/12` without materials (3,209) and with the fluid's (5,089).
- The small pore: 7,836 points without materials, `nv + nedge + ne`; 32,329 with the fluid's, 11 a tetrahedron;
  `ngs.x`, `ngs.y`, `ngs.z` at the located points within 5.3 × 10⁻¹⁵.

## Decided

- The wall-distance debug line now reads `at x = …, y = …` through `_where` at 4 digits, where it read
  `at (…, …)`: the plan's "each at its present digits" kept, the bracket form gone.
- `PecletDiagnostic.measure` starts its best location at zeros of the sampler's dimension.

## Open

None.

## Next

1. Read `.claude/workflow/helper.md`, this note, `.claude/skills/np-implement/SKILL.md` with `wp.md`, and
   [the plan](wp6.16-ver-17-on-a-3d-mesh.md). Work on `ccr-c673cc9f-c36jx2`, the head of PR #640.
2. Start at item 2: edit `src/nanopnp/post/indicator.py:axial_indicator`, `src/nanopnp/numerics/measures.py`
   (`azimuthal_factor`) and `src/nanopnp/post/qoi.py` as *Implementation details*, item 2, says; add NUM-27's
   NOTE text to `specification/06-numerics.md`; write Verification's rows 4 to 6; run
   `uv run pytest tests/tier1/test_indicator.py tests/tier1/test_measures.py tests/tier1/test_qoi.py tests/tier1/test_solution_state.py -q`.
3. Commit the item, tick it, and go on to item 3 if the context allows, or hand back with `land: yes`.
