---
type: Library Behaviour
title: Exported fields in VTK and ParaView (WP7.11)
description: How VTK 9.7.2 reads nanopnp's exported fields, the six-node XDMF and the ten-node VTU, what it interpolates inside a cell and draws at each subdivision level, what meshio writes and refuses, and the three files the author opens in ParaView.
tags:
- software
- library-behaviour
- export
- paraview
sources:
- id: wp7.11-plan
  resource: docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md
  title: WP7.11 plan, D3 and D8, and its Grounding
- id: wp7.11-build
  resource: docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md
  title: WP7.11 build, item 7, the readings made again
generated:
  by: claude-code/0.8.0-alpha.11
  at: '2026-12-04T00:00:00Z'
---

## Exported fields in VTK and ParaView (WP7.11)

nanopnp exports a run's fields in two formats (IF-07 and its NOTE on field export; RUL-7.11-1): a field set on
the six-node cells of a second-order run as XDMF with HDF5 heavy data, topology `Triangle_6`, and a set on the
ten-node cells of a third-order run as VTK's XML unstructured grid, `<stem>.vtu`, of cubic Lagrange triangles,
with the attributes in `<stem>.json`. ParaView is built on VTK, so what VTK reads is what ParaView's readers
start from. The readings below were made with the PyPI wheels of VTK 9.7.2 and meshio 5.3.5 in a throwaway
environment, outside the project's lock: neither is a dependency of nanopnp.

### What meshio writes and refuses [verified][^plan]

- `meshio.xdmf.write` refuses a `VTK_LAGRANGE_TRIANGLE` cell block with a `KeyError`: XDMF names no ten-node
  triangle. That is why a third-order set goes to `.vtu`.
- meshio's VTU writer writes `("VTK_LAGRANGE_TRIANGLE", cells)`, compressed, and reads it back as such, each
  nodal value equal. It writes no `FieldData`, so a VTU's attributes cannot ride in the file as an XDMF's ride in
  its HDF5 root: they go to the `.json` beside it. It warns on two-column points, so the points get a zero third
  column.
- A ten-node cell of `SolutionFields` holds its corners, the two third-points of the edges (0, 1), (1, 2) and
  (2, 0), the one nearer the edge's first corner first, and its centroid: VTK's own order for a cubic Lagrange
  triangle, so the cells are written with no reordering.

### What VTK 9.7.2 reads [verified][^plan][^build]

**A six-node XDMF file.** `vtkXdmfReader` reads example 01's `fields_omega.xdmf` as 392 cells of type 22,
`VTK_QUADRATIC_TRIANGLE`, on 821 points, `phi_V` on the points and `material_id` and `eps_r` on the cells; and
`fields_omega_w.xdmf` as 256 cells of type 22 on 577 points, with the concentrations, the velocity, the pressure
and the wall distance on the points. A probe at 40 random points inside random cells returns the quadratic
interpolant of the cell's six nodal values within 2.2 × 10⁻⁸ of the field's largest magnitude for `phi_V` and
1.4 × 10⁻⁹ for `c_Na+_mol_m3`. The interpolant and the mean of the three corners differ by 3 × 10⁻³ of that
magnitude at the cells' centroids, so the probe reads the quadratic and not a linear field on the corners. The
plan's spike read the same file at 4 × 10⁻¹⁰.

**A ten-node VTU file.** `vtkXMLUnstructuredGridReader` reads meshio's cubic file as cells of type 69,
`VTK_LAGRANGE_TRIANGLE`, with ten points each. A probe at 40 interior points returns a known cubic within
9.3 × 10⁻⁸ of its largest magnitude, the plan's spike within 9 × 10⁻⁸.

**Drawing.** A viewer draws a curved cell as flat triangles, through the surface filter's *nonlinear subdivision
level*. On the quadratic cells, level 0 draws one triangle a cell, the corners alone, and level 1 four; on the
cubic cells, level 0 one, level 1 nine and level 2 thirty-six. At level 0 a map shows a linear field on the
corners, and misses what the midpoints and the third-points hold.

### What is not tried

ParaView itself. Its headless build, 593 MB from paraview.org, was not run: no session was permitted to run it
(RUL-7.11-3). Which of ParaView's XDMF readers a user picks, and what its window shows at its default subdivision
level, are the author's trial; REV-285 stays `accepted` until it is made.

### The three files to open

Each is made with `nanopnp export`, from a run of example 01's case:

1. `fields_omega.xdmf`, the whole domain at second order: `phi_V` on curved cells, `material_id` and `eps_r` on
   the cells.
2. `fields_omega_w.xdmf`, the fluid alone at second order: the concentrations, the velocity, the pressure, each
   ion's current density and the wall distance, with no cell over the membrane.
3. `fields_omega_w.vtu`, the fluid alone of a third-order run: a copy of the case, `quickstart-p3.case.yaml`,
   with `elements: {phi: P3, c: P3}` under `numerics`; on the branch's base it ran in 7 s.

```console
$ nanopnp run quickstart.case.yaml --store store --run-dir p2
$ nanopnp export p2 --store store
$ nanopnp run quickstart-p3.case.yaml --store store --run-dir p3
$ nanopnp export p3 --store store
```

In each, a field should vary smoothly inside a cell once the subdivision level is 1 or more, and the fluid file
should hold no value over the membrane.

---

[^plan]: The WP7.11 plan's Grounding, D3 and D8, 4 December 2026: VTK 9.7.2 and meshio 5.3.5 from PyPI in a
    throwaway environment, on example 01's `fields_omega.xdmf` and a ten-node test file.
[^build]: The WP7.11 build, item 7, 4 December 2026: the readings made again, with the same wheels, on example
    01's `fields_omega.xdmf` and `fields_omega_w.xdmf` as the report stage wrote them on the branch's base, and
    on two cubic Lagrange triangles of `x³ − 2x²y + y³/2 + xy − 1` written by meshio:
    `docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md`, *Outcome*.
