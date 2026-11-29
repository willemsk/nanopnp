# WP6.14 hand-off

## Step

Plan, finished in one helper: the plan is written, grounded, self-checked and committed. No question went to the
author, so there was no `ASK` and no second plan helper.

## Done

- `1d7f8f2` docs: WP6.14 implementation plan ([the plan](wp6.14-the-pores-3d-mesh.md), `docs/plans/current.md`,
  the Phase 6 plan's WP6.14 entry and its open decision 22, `docs/plans/index.md`, `docs/project/decisions.md`).

## Measured

At `0309966`, NGSolve 6.2.2606, Gmsh 4.15.2, four cores, 15 GiB, by scripts in the planning session's scratch
directory, which may be gone. No solve ran at any size the plan registers.

- VER-17's fluid in 3D at `maxh` 50/12, wall 0.5, grading 0.2, by `optsteps3d` 3, 4, 5, 6, 7, 8, 10: 58,445,
  53,785, 50,823, 48,859, 47,401, 46,443 and 45,474 tetrahedra; minimum gamma 0.2701, 0.3842, 0.2982, 0.4018,
  0.4087, 0.4162 and 0.4167. At 3 steps: 260,406 unknowns for three fields; at 8: 212,466, meshed in 6.7 s.
- The same solid with the reservoirs' boxes at ±R, not ±2R, at 8 steps: 46,491 tetrahedra, gamma 0.3870.
- At 8 steps and wall 0.5, `maxh` 50/10, 50/8, 50/6, 50/4: 147,927, 98,250, 85,317 and 76,176 unknowns.
- The small pore (2, 6, 10 nm; `maxh` 2.5, wall 1.0): 2,939 tetrahedra in 0.5 s, SICN 0.5762, gamma 0.5260;
  with no optimisation step SICN 0.0301. Its lumen's volume misses by 3.5 × 10⁻² straight and 3.0 × 10⁻⁴ curved.
- Gmsh against the plan's two formulas on six tetrahedra: equal to 12 digits.
- One Newton step of `pnp` on the small pore, 14,691 unknowns: the free residual falls from 56.9 to 6.3 × 10⁻⁶.
  `CoupledModel.solve` refuses the 3D mesh at the gates' sampler.
- VER-17's 2D solve at `R` 50: 5 Newton iterations.
- The plan's words: 3,645 in all, 1,649 outside *Grounding* and *Implementation details*, 945 in the latter,
  the In brief 275. `docs/plans/current.md`: 700.

## Decided

- The planning model is Fable 5.2 at high effort, the author's choice (§8.2.56 BF9).
- No decision is the author's now. The phase plan's open decision 22 gives the marks and the marker to the
  plan, which takes the tightest defensible ones (4 GiB, 10 s, every push), so that a nightly test or a coarser
  mesh is the author's choice at a miss, with the numbers.
- Close calls the plan holds as decisions: the mesh is built before the measure, against the phase entry's
  order, because the trial's mesh fails gamma (D3, D4); the measured size is 212,466 unknowns, not BL4's 260,406
  (D3); the fluid alone is meshed, as the trial counted it (D1); a miss measures three coarser meshes before the
  `ASK` (D6); SuperLU is no rung (*Grounding* D5).
- The branch `ccr-6ee47662-49sawl` was at `origin/main` (`0309966`) when this step began, so no pull request
  could be opened before the land.

## Open

None.

## Next

1. After the land, open the package's pull request, as `.claude/skills/np-plan/wp.md` *Finishing* step 4 and
   `.claude/workflow/finish.md` say: title `feat: WP6.14 — The pore's 3D mesh, its solve measured first`, base
   `main`, head this branch, the body's In brief the plan's. `gh pr create` is refused here; use
   `gh api repos/willemsk/nanopnp/pulls -f title=... -f head=... -f base=main -f body=...`.
2. Then `/np-implement wp 6.14`, at item 1 of the plan: edit `src/nanopnp/geometry/pore.py` first
   (`CylinderPore.solid`), then `src/nanopnp/mesh/sizing.py`, `src/nanopnp/mesh/quality.py` and
   `src/nanopnp/mesh/primitives.py`.
3. Item 2 writes `<git dir>/wp6.14/measure.py`, runs its `small` child in the foreground, and hands back `RUN`.
   The marks stand whatever the log shows; a miss is an `ASK` with the table, not a `BLOCKED`.
