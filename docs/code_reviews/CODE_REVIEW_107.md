# Code review 107: WP6.14, the pore's 3D mesh

2026-11-29 · PR #234, branch `ccr-6ee47662-49sawl`, head `897cff6` on base `0309966` · scope: the package's
commits `51386fe`, `c75e11c` and `0179787` with their hand-off and index commits, 39 files, +1,051 and −114, read
from `git diff 0309966...897cff6`, against [the plan](../plans/phase-6/wp6.14-the-pores-3d-mesh.md), VER-10 (on
tetrahedra), CON-01 and its NOTE (REV-301), QR-12, NUM-21's and NUM-22's NOTEs, §5.2.2's two NOTEs, §8.2.62 BL4,
§8.2.64 BN1 and Phase 6's open decisions 22 and 25 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with seven
hunt findings · status: completed.

Probes, at the head: `CylinderPore(2, 6, 2√2).solid()` names all four flat faces `interface` and none `membrane`;
the unoptimised small pore (`optsteps3d` 0) has 5,075 tetrahedra, none inverted, minimum SICN 0.0301, 210 under the
floor on SICN and 21 more on gamma alone; the curved order-2 meshes of the small pore (2,939 tetrahedra) and the
registered one (46,443) have no negative `det J` at any point of an order-6 rule; the NOTE's heights `t` 0.118496
and 0.204269 and their partner values follow from the test's closed forms. `uv run pytest` of
`tests/tier1/test_mesh_quality.py`, `test_primitives.py`, `test_mesh_adapter.py` and `test_mesh_ingest.py` after
the fixes: 68 passed; `tests/tier1 -k "mesh or quality or pore or primitive or gate"`: 302 passed, 5 skipped. No
benchmark, sweep, `gate.sh run` or `--nightly`; item 2's measure was not repeated. Line numbers are the reviewed
head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Medium | `src/nanopnp/geometry/pore.py:139-146` | Axis 3, CON-01's NOTE and D1 (the five named faces). A flat face at `\|z\| = L/2` was `interface` when its area was `πa²` to 10⁻⁶; the membrane annulus has area `π(R² − a²)`, so at `R = √2·a` both annuli were `interface` and no `membrane` existed, and a condition on `membrane` would fall silently on nothing. Both faces are centred on the axis, so area was the only discriminator. Hunt finding 1. Confirmed by probe | Fixed in `a887660`: the face is `interface` where its outermost vertex lies within `TOL_NM` of the pore radius (the bounding box carries OCC's 10⁻⁷ enlargement, so it is not used). The plan's *Implementation details* keep the area rule as planned; the five names and D1 are unchanged |
| 2 | Low | `src/nanopnp/mesh/quality.py:254-273`, `src/nanopnp/mesh/primitives.py:271` | Axis 1, QR-12 (the location). `mesh_tetrahedra` always said "this mesh", so its refusal from the 3D mesher did not name the pore that `check_tetrahedra` names. Hunt finding 2. Confirmed | Fixed in `a887660`: `mesh_tetrahedra(mesh, *, where="this mesh")`, and `mesh_cylinder_pore_3d` passes the same `where` to both |
| 3 | Low | `src/nanopnp/mesh/quality.py:303` | Axis 1, QR-12. The shared gate's detail said "above 0.3" whatever `floor` was, so a floor of 0.5 gave a self-contradicting message. Pre-existing in `check_quality`; the diff moved it into `_gate`. Hunt finding 4. Confirmed | Fixed in `a887660`: the detail names `{floor:g}` and cites section 5.2.2 |
| 4 | Low | `src/nanopnp/mesh/quality.py:277-296` | Axis 3, QR-12. `check_tetrahedra` on no tetrahedron raised a bare `ValueError` from `np.argmin`. It aborted, so no wrong number escaped, but outside the gate family and its exit code 4. In 2D `MeshData` already refuses a mesh with no triangle. Hunt finding 5. Confirmed | Fixed in `a887660`: `_gate` raises a `MeshQualityError`, gate `element count`; `CHANGELOG.md` says so. No test: the guard is not a numerical gate's threshold (§8.2.13 N1) |
| 5 | Low | `knowledge/06-numerics-fem/13-tier-1-test-evidence-the-domain.md:38-39` | Axis 1, CLAUDE.md *Durable learnings*. The bullet on netgen's sign carried a footnote and no `[verified]`; the next bullet's `[tested:]` covered "netgen's default optimisation leaves the pore's 3D mesh under the floor", which the test does not show: it patches the steps to 0, and on the small pore the default passes. Hunt finding 6, widened. Confirmed | Fixed in `a887660`: the sign bullet is `[verified]` to the plan; the test's mark covers the unoptimised small pore alone, and the default's failure and the table are `[verified]` to the plan |

The hunt's findings:

| Hunt | Outcome |
|---|---|
| 1. `solid()` names the membrane annulus `interface` at `R = √2·a` | Fixed in `a887660` (finding 1) |
| 2. `mesh_tetrahedra` takes no `where` | Fixed in `a887660` (finding 2) |
| 3. The gate scores straight tetrahedra, then `Curve` runs unchecked | Refuted: §5.2.2's new NOTE rules the order ("gated on its straight-sided tetrahedra and then curved"), and the plan puts a measure on curved elements out of scope with no package (N4). The probe finds no negative `det J` on either curved mesh, and the curved volume and areas are asserted to 5 × 10⁻³, which a folded element near the wall would break |
| 4. The floor-failure detail says 0.3 whatever the floor | Fixed in `a887660` (finding 3) |
| 5. Empty input raises a `ValueError`, not a `MeshQualityError` | Fixed in `a887660` (finding 4) |
| 6. The sign bullet has no marker | Fixed in `a887660` (finding 5) |
| 7. The patched test pins gate `minimum SICN` | Refuted: the gate checks inverted, then SICN, then gamma, so gamma can fire first only if all 210 tetrahedra under SICN's floor, minimum 0.0301, clear 0.3 on another platform. An inverted tetrahedron in netgen's output would contradict the knowledge entry's sign claim and the unpatched half's `not report.inverted`, and a red test is the right signal for it. The specific gate is the stronger assertion and is kept |

## Checked and found true

- **The tetrahedron's measures (D2).** `J = A W⁻¹` with `A`'s columns `p₀−p₃, p₁−p₃, p₂−p₃`; the `einsum` and the
  column swap give `det J = c₀·(c₁×c₂)` and `‖cof J‖_F` from the three cross products, so `3 det J/(‖J‖_F ‖cof J‖_F)`
  is SICN with the sign of `det J`, 1 on the regular tetrahedron. Gamma is `216V²/(ΣA √heron)` = `3 r_in/R_circ`. A
  NaN SICN is not counted inverted but becomes 0 and fails `not value > floor` (VER-70). The oracles are closed forms
  at 10⁻¹² and Gmsh's own measures at 10⁻⁹, with Gmsh's opposite sign stated.
- **The gate cannot be skipped (VER-10).** `mesh_cylinder_pore_3d` takes no switch; it gates before `Curve`, which
  moves no vertex, and the patched test shows the gate fires on what the mesher builds.
- **The tests.** All five new tests are in scope (§8.2.13 N1): check values of a numerical measure, a backend
  cross-check under CON-10, a numerical gate's diagnostic, the curved mesh's volume and face names (what the
  boundary conditions read) at a tolerance between the curved 5 × 10⁻⁴ and the straight 3.5 × 10⁻², and the gate on
  the mesher's output. None is dropped.
- **The records.** §5.2.2's NOTEs, VER-10's row, Appendix A's CON-01 row, NUM-21's and NUM-22's NOTEs, §8.2.64 BN1
  and `holds-now.yaml` say what the code and the measure do; the measure's ratios (89 %, 1.44, 1.94, 1.60, 13 %)
  follow from its table. REV-301's three messages and two comments cite CON-01.
- **Standards.** Deferred imports are `numpy`, `netgen` and `ngsolve` alone; every new public name has a docstring
  and no history; no backend enters `physics/`; `gmsh` stays in the CON-10 fixture.

## Not assessed

- Item 2's measure: its times and peaks are read from the Outcome, not repeated.
- The 3D mesher on macOS and Windows: the plan leaves it to the checks after the merge.
