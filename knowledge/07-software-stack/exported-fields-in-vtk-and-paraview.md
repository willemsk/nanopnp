---
type: Library Behaviour
title: Exported fields in VTK and ParaView (WP7.11)
description: How VTK 9.7.2 reads nanopnp's exported fields, the six-node XDMF and the ten-node VTU, what it interpolates inside a cell and draws at each subdivision level, what meshio writes and refuses, and what ParaView 5.13.3 reads of three exported files.
tags:
- software
- library-behaviour
- export
- paraview
sources:
- id: wp7.11-plan
  resource: records/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md
  title: WP7.11 plan, D3 and D8, and its Grounding
- id: wp7.11-build
  resource: records/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md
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

### What ParaView 5.13.3 reads [verified][^paraview]

ParaView 5.13.3, the headless OSMesa build from paraview.org, driven by pvpython and pvbatch, on 4 December 2026,
on exports made by `nanopnp export` at the reviewed head `d1216365`: example 01's case at P2; the same with
`elements: {phi: P3, c: P3}` under `numerics`; and example 02's `epnpns.case.yaml` at P2, whose wall shares read
Na⁺ 0.0954 and Cl⁻ 0.0508, as VER-97 has them.

- **Readers.** An `.xdmf` opens by default with Xdmf3ReaderS; Xdmf3ReaderT and the legacy XDMFReader read the same
  values. A `.vtu` opens with XMLUnstructuredGridReader.
- **Cells.** 392 (whole) and 256 (fluid), all VTK type 22 (six-node) for P2 and type 69 (ten-node Lagrange) for
  P3. The default Nonlinear Subdivision Level is 1.
- **Values.** Plot Over Line on 12 lines (axial at r = 0.05, 0.5, 1.0, 1.5 and 1.95 nm; radial at z = -8, -3.5, -2,
  0, 2, 3.5 and 8 nm), 161 points each, against nanopnp's `Located.read` at the same points, for `phi_V`, `c_Na+`,
  `c_Cl-`, `p` and `u_z`: the largest gap is 1.1 × 10⁻⁷ of the field's largest value over 54,628 points, with all
  four readers and in three runs, and no point where ParaView and nanopnp disagree on whether it lies inside the
  field's set. An independent evaluation of the same file nodes with the exact Lagrange basis agrees with nanopnp
  to 3.5 × 10⁻¹³, so the files hold the solve exactly and ParaView's gap is its probe's own.

### What is not tried

The desktop window and its reader-picker dialog: the reading was headless. A field on the logarithmic branch:
every exported field read `logarithmic: false`. A mesh other than the examples' one.

### The files read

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

---

[^plan]: The WP7.11 plan's Grounding, D3 and D8, 4 December 2026: VTK 9.7.2 and meshio 5.3.5 from PyPI in a
    throwaway environment, on example 01's `fields_omega.xdmf` and a ten-node test file.
[^paraview]: RUL-7.11-4, 4 December 2026: the main session's headless ParaView 5.13.3 reading at the author's request,
    published to the author as a page, on `nanopnp export`s of the reviewed head `d1216365`.
[^build]: The WP7.11 build, item 7, 4 December 2026: the readings made again, with the same wheels, on example
    01's `fields_omega.xdmf` and `fields_omega_w.xdmf` as the report stage wrote them on the branch's base, and
    on two cubic Lagrange triangles of `x³ − 2x²y + y³/2 + xy − 1` written by meshio:
    `records/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md`, *Outcome*.
