# Stabilisation modes

`numerics.stabilisation` controls whether numerical stabilisation terms are added to the ion
transport and fluid flow equations. Three modes are available:

| Mode | Formulation | When to use |
|---|---|---|
| `none` | Unstabilised standard Galerkin (equal trial and test spaces, no artificial diffusion) | **Default and recommended for production runs** |
| `supg` | Streamline-upwind Petrov–Galerkin (SUPG; [Brooks & Hughes (1982)][brooks1982]) on transport | Exploratory or coarse continuation meshes only—never for final production currents |
| `reference` | Streamline + crosswind ([Galeão & Dutra do Carmo (1988)][galeao1988]; [Dutra do Carmo & Galeão (1991)][docarmo1991]) transport stabilisation and flow stabilisation matching the published COMSOL model | Like-for-like cross-checks against the published COMSOL results |

## Why unstabilised Galerkin is the default

Numerical stabilisation adds artificial diffusion terms to the governing equations. Those extra
terms can bias the predicted ionic current—the main physical observable of a nanopore simulation—and
break Jacobian symmetry. On a mesh fine enough to resolve the electrical double layer, the cell
Péclet number for electromigration remains small, so plain Galerkin is already stable and accurate
without artificial dissipation. Every run logs the maximum cell Péclet number per species so you
can verify whether your mesh is well resolved.

## Why `reference` mode exists

The original COMSOL Multiphysics model of [Willems et al. (2020)][willems2020]
([Willems (2020)][willems2020comsol]) ran with streamline and crosswind stabilisation enabled in
both transport and fluid flow (see the
[COMSOL reference settings](../_generated/model/knowledge/09-comsol-reference-settings/index.md)).
Its published currents therefore include a small stabilisation contribution. `reference` mode
reproduces those exact stabilisation settings—and is the only mode that allows equal-order
velocity–pressure elements (as used in COMSOL) rather than inf–sup-stable Taylor–Hood pairs
([Taylor & Hood (1973)][taylor1973], which use a higher polynomial order for velocity than pressure
to prevent spurious pressure oscillations)—making it possible to separate discretisation
differences from physics differences during validation.

## Transparency in provenance and sweeps

The manifest's `stabilisation` section always records the active mode, its parameters, and the
stabilisation operator's direct contribution to each species' current. Enabling any mode other than
`none` is flagged as a deviation from the validated default, and sweeps treat `numerics.stabilisation`
as a warm-start barrier so solutions are never transferred across different stabilisation schemes.

<!-- bibliography-refs:start -->
[brooks1982]: ../reference/bibliography.md#brooks1982
[docarmo1991]: ../reference/bibliography.md#docarmo1991
[galeao1988]: ../reference/bibliography.md#galeao1988
[taylor1973]: ../reference/bibliography.md#taylor1973
[willems2020]: ../reference/bibliography.md#willems2020
[willems2020comsol]: ../reference/bibliography.md#willems2020comsol
<!-- bibliography-refs:end -->
