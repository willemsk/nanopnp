# WP6.13 hand-off

## Step

Plan, finished in one helper: the plan is written, grounded, self-checked and committed. No question went to the
author, so there was no `ASK` and no second plan helper.

## Done

- `f3bb386` docs: WP6.13 implementation plan
  ([the plan](wp6.13-ver-13-on-a-3d-mesh.md), `docs/plans/current.md`, the Phase 6 plan's WP6.13 entry and its
  open decision 21, `docs/plans/index.md`, `docs/project/decisions.md`).

## Measured

At `52d69fc`, NGSolve 6.2.2606, four cores, by scripts in the planning session's scratch directory, which are
gone. No error of the 3D solve was evaluated.

- The 1 nm cylinder at `maxh` 0.4, 0.2, 0.1: 750, 6,829 and 50,334 tetrahedra; 1,523, 11,311 and 76,192 order-2
  unknowns; `h = (V/N)^(1/3)` 0.2559, 0.1225 and 0.0630; meshed in 0.07, 0.45 and 2.7 s.
- The linear solve on the finest of those: 4.7 s, peak 1,489 MiB.
- The 4 nm cylinder: 2,868, 24,760 and 206,766 tetrahedra; at 0.2 (37,371 unknowns) 1.6 s and 620 MiB; at 0.1
  (293,324 unknowns) killed for want of memory, `MemTotal` 16,473,316 kB.
- The unit cube, 28 tetrahedra: a stated rule of order 20 misses 1/315 by 3.3 × 10⁻² today, by 3.9 × 10⁻¹⁴ with
  the `TET` rule; `AXISYMMETRIC.integrate(1, cube)` returns 0.5.
- VER-13's 2D test at the same sizes: errors 1.12 × 10⁻³, 1.48 × 10⁻⁴, 1.99 × 10⁻⁵; orders 2.92 and 2.90.
- The closed form's series against `scipy.special.i0` at `r` = 1.9: 4 × 10⁻¹⁶.
- The plan's words: 2,955 in all, 1,348 outside *Grounding* and *Implementation details*, 932 in the latter, the
  In brief 274. `docs/plans/current.md`: 699, from 752.

## Decided

- The planning model is Fable 5.2 at high effort, the author's choice (§8.2.56 BF9).
- No decision is the author's: BL4 and CON-01's NOTE rule the scope, the phase plan's open decision 21 gives the
  floor and the sizes to the plan, and §7.6's NOTE keeps an analytic benchmark on every push.
- Close calls the plan holds as decisions: the cylinder is 1 nm long, not VER-13's 4 nm (D5); the norm is `L²`
  over the volume, not the 2D test's sample along a radius, and the order is taken against the meshes' own sizes
  (D6); the sampler in 3D is refused through `coordinate_names` and left to WP6.15 (D4); the stated rule reaches
  tetrahedra alone, not prisms, pyramids or hexahedra (D3).
- VER-83's row and its NOTE are written with the test, in item 2, as VER-82's were; the plan holds their wording.
- `docs/plans/current.md` lost three spent bullets to meet its 700 words: the re-pin rule of WP6.10 to WP6.12, the
  wind and the log branch's case key. Their clauses hold them.
- The branch `claude/sweet-shannon-8vdgaf` was at `origin/main` (`52d69fc`, `v0.7.0-alpha.12`) and not on `origin`
  when this step began, so no pull request is open.

## Open

None.

## Next

1. After the land, open the package's pull request, as `.claude/skills/np-plan/wp.md` *Finishing* step 4 and
   `.claude/workflow/finish.md` say: title `feat: WP6.13 — VER-13 on a 3D mesh`, base `main`, head this branch, the
   body's In brief the plan's. `gh pr create` is refused here; use
   `gh api repos/willemsk/nanopnp/pulls -f title=... -f head=... -f base=main -f body=...`.
2. Then `/np-implement wp 6.13`, at item 1 of the plan: edit `src/nanopnp/numerics/measures.py` first, then
   `src/nanopnp/physics/backend.py`, and write `tests/tier1/test_measures.py`.
3. Item 2 runs the benchmark for the first time. Its floor of 2.5 stands whatever it shows; a miss no defect
   explains is a `BLOCKED` hand-back with the three errors, the sizes and the orders.
