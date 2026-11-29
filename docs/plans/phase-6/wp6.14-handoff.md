# WP6.14 hand-off

## Step

Implement: item 1 done and committed; item 2's script written, its `small` child run in the foreground, and the
measure handed back as a `RUN`.

## Done

- `51386fe` feat: the pore's 3D mesh, gated on its tetrahedra (item 1).
- This commit: docs: WP6.14 hand-off, implement (the tick of item 1, `docs/plans/current.md`).
- The package's PR is [#234](https://github.com/willemsk/nanopnp/pull/234), opened before item 1; its body still
  says "to come with item 1" under *Identifiers discharged* and *Specification changes*.

## Measured

- The small pore (2, 6, 10 nm; `maxh` 2.5, wall 1.0) through `mesh_cylinder_pore_3d`: 2,939 tetrahedra in 0.42 s,
  SICN 0.5762, gamma 0.5260, as *Grounding* D1 says.
- `measure.py child small`, one BLAS thread: 14,691 unknowns, 11,859 free, 1,110,033 non-zeros; assembly 0.17 s,
  UMFPACK factor 0.42 s, update 0.05 s; free residual 56.85 to 6.27 × 10⁻⁶; `ru_maxrss` 165 MiB after the
  assembly, 313 MiB at the end.
- The three test files of item 1: 52 passed in 2.9 s.
- Gmsh's tetrahedron SICN has the opposite sign of ours (it signs by `det[p₁−p₀, p₂−p₀, p₃−p₀]`); the test
  compares `-ours` to Gmsh's, magnitudes equal to 10⁻⁹.

## Decided

- The author approved the plan as written.
- The inverted-tetrahedron diagnostic says "flat or wound against the mesher's vertex order", not a volume
  claim: NGSolve's integration takes `|det J|`, so the plan's 2D wording about negative volume does not carry.
- The script is `/home/user/nanopnp/.git/wp6.14/measure.py`; its parent prints one JSON line per rung, then the
  table, then `exit 0`. A rung meets the marks on `ru_maxrss` at the end (≤ 4 GiB), the three times (≤ 10 s) and
  a residual drop of 10³; the table's peak column is the larger of `ru_maxrss` and the sampled `VmRSS`.

## Open

None.

## Next

1. Read the log the main session names (`/home/user/nanopnp/.git/wp6.14/measure.log`). A rung that failed for
   any reason but the marks is a defect of item 1: fix it and hand back `RUN` again.
2. Write item 2's Outcome under its tick in `docs/plans/phase-6/wp6.14-the-pores-3d-mesh.md`: each rung's row,
   the machine line, NGSolve's version, "no stabilisation, UMFPACK, one thread", and the verdict against D5.
3. On a miss, hand back `ASK` as the plan's *Implementation details*, item 2, says, the table in the question.
   On a pass, tick item 2 and go on to item 3, then bring PR #234's body to the tree.
