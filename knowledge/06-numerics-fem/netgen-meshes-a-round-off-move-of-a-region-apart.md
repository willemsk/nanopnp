---
type: Numerics
title: Netgen meshes a round-off move of a region apart, and the grid that holds it (WP7.01)
description: Why one 2WCD walk deployed a different mesh on Linux than on Windows and macOS, how far a region moved between NumPy's SIMD levels, and what rounding stage 5's vertices to 1e-9 nm cures and does not, and why a walk pinned on one platform fails the release's full matrix until its other meshes are folded in.
tags:
- numerics
- meshing
- reproducibility
sources:
- id: wp7.01-plan
  resource: docs/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md
  title: WP7.01 plan, D9 and item 10
- id: spec-5.2.2
  resource: specification/05-software-design/02-pipeline-stages.md
  title: SPECIFICATION.md §5.2.2, NOTE on the region's grid
generated:
  by: claude-code/0.7.0-alpha.49
  at: '2026-12-01T00:00:00Z'
---

## Netgen meshes a round-off move of a region apart, and the grid that holds it (WP7.01)

Netgen's 2D mesh of a stage-5 region is not a continuous function of the region's vertices. A move of
10⁻¹³ nm, far below anything the physics sees, can give a mesh with a different element count, and the
number-stability walks of VER-62 then see an unseen mesh on another platform.

### What moved

WP7.01's run on the three platforms (CI run 46636630533, on `88abf1f3`) passed on Linux and failed on every
Windows and macOS leg on one walk alone, `2wcd-charged`, an unseen mesh whose numbers lay 1.18 × 10⁻⁴ from the
Linux pin [verified][^wp701-ship].

- The stage-5 region derived under NumPy's `X86_V3` (AVX2) dispatch and under its AVX512 dispatch differs by
  at most 9.7 × 10⁻¹⁴ nm per coordinate: 279 of its 322 coordinates moved, by 5.1 × 10⁻¹² nm in sum.
- Netgen 6.2.2608 meshes the AVX2 region to 3180 vertices and 6171 triangles, and the AVX512 one to 3187
  and 6185. Netgen 6.2.2606 meshes both to 6185. Its wheel was built with 14,226 FMA instructions and
  2608's with none, so the two versions round differently as well [verified][^wp701-ship].
- A random move of every vertex by up to 10⁻¹² nm splits half and half between 6185 and 6193 triangles,
  under either version. Meshing one fixed region is bit-for-bit the same across thread counts
  [verified][^wp701-ship].

### The grid

Stage 5 rounds every coordinate it hands the mesher, the profile's vertices in the model frame, the
ion-exclusion shell's loop and the ends of the membrane's inner chord, to the nearest multiple of
`GRID_NM = 10⁻⁹` nm, and its key carries the grid
(`SPECIFICATION.md` §5.2.2, NOTE on the region's grid). Re-derived on the grid from either region, with
the walks' sizes at `size_scale` 4 and a wall size of 0.2 nm, both mesh to 3194 vertices and 6199
triangles: content hash `110510a3e6b1` under Netgen 6.2.2608 and `2fe52567d73c` under 6.2.2606
[verified][^grid-measure]. No coordinate moves by more than 5 × 10⁻¹⁰ nm, a vertex by at most 7.1 × 10⁻¹⁰ nm,
four orders below the finest wall size of 0.04 nm. A profile that rounding would leave with a repeated vertex or a
crossing is refused, naming the gate `profile on the grid`.
[tested: tests/tier1/test_region.py::test_ver62_a_profile_moved_by_round_off_assembles_the_same_region],
[tested: tests/tier1/test_region.py::test_ver62_a_profile_whose_rounding_repeats_a_vertex_is_refused]

The membrane's inner chord lies inside the pore polygon, which the face assembly cuts away, yet its ends
reach the mesh: OpenCASCADE's cut of the bilayer planes against the profile reads them at round-off. The
same rounded profile meshed with the chord's ends rounded and not rounded gave the same counts under two
content hashes (`110510a3e6b1` and `64bfb9882794` under 6.2.2608), so the ends are rounded too
[verified][^grid-measure].

### What the grid does not cure

Rounding is a step function, so it moves the knife-edge to the grid's midpoints, `(k + ½) × 10⁻⁹` nm, and
does not remove it. Two values on either side of a midpoint round one grid step apart however close they
are. For the two regions above the chance that some midpoint lies inside one of the coordinate moves is at most
the sum of the moves over the grid step, 5.1 × 10⁻¹² / 10⁻⁹ = 0.5 %, for a grid offset uniform over the
step: up to about one derivation in 200 still deploys a second mesh [verified][^grid-measure], which VER-62
folds as it folds any other. A coarser grid lowers the chance in proportion, and moves the vertices further.

### A walk pinned on one platform fails the release's full matrix

A walk the golden holds on one mesh has no `moved_tolerance`: with no spread measured between meshes,
VER-62 has no bound to hold an unseen mesh to, and refuses it by design, printing the record to fold. So a walk
pinned on Linux alone passes every pull request's CI and fails each macOS and Windows leg of the release's
full tier 1–2 the first time it runs there, until those platforms' meshes are folded in with
`merge_number_stability.py`.

`2wcd-shell` was such a walk. Pinned on `linux-x86_64/X86_V3` alone (mesh `edd876d8d795`), it failed all six
macOS and Windows full tier 1–2 legs of every `release.yml` run from 3 December 2026, so v0.8.0-alpha.9 to
alpha.18 were tagged without a published release. macOS deployed mesh `20ad1749842c` and Windows `332e2243c403`,
each the same on Python 3.12, 3.13 and 3.14; no other walk printed a record. Their quantities lie at most
2.2 × 10⁻¹⁴ from the Linux pin, `q_mesh_e` at −60 e to 10⁻¹⁴, so the three meshes argue a moved tolerance of
10 × 2.2 × 10⁻¹⁴, floored to the same-mesh tolerance 10⁻⁸ [verified][^shell-fold]. A walk added on Linux is
folded on all three platforms before the release that first runs it.

[^wp701-ship]: WP7.01's ship, item 10, 1 December 2026: the hand-off note `docs/plans/phase-7/wp7.01-handoff.md`
    at `aa3b13cd`, *Measured*, from the CI logs and the worker's probe of both Netgen wheels.
[^grid-measure]: Measured at `aa3b13cd` with the change, by re-deriving the two stored regions' profiles with
    `derive_region` and meshing them with `NetgenMesher` (global 40 nm, protein 0.4 nm, electrolyte 11.2 nm,
    arc 20 nm, axis in the pore 0.3 nm, wall 0.2 nm), under `ngsolve==6.2.2608` from `uv.lock` and under
    `ngsolve==6.2.2606` by `uv run --with`.
[^shell-fold]: Release run 47532914274 on GitHub Actions, jobs 145713913157, 145713913193 and 145713913226
    (macOS) and 145713913180, 145713913215 and 145713913242 (Windows), each printing the record VER-62 asks to
    fold; the drifts measured against the golden's Linux pin with `relative_drift` and the fold made with
    `merge_number_stability.py`, 5 December 2026.
