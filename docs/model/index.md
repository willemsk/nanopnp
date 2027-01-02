# The model

To ensure the mathematical description never drifts from the implementation, the physics and
numerical methods of `nanopnp` are published directly from the project's two authoritative records,
rendered here **verbatim**.

![PNP-NS and ePNP-NS side by side: point ions crowding at a charged wall against finite-size ions, with the correction factors of each](../assets/figures/epnpns-vs-pnp-light.svg#only-light)
![PNP-NS and ePNP-NS side by side: point ions crowding at a charged wall against finite-size ions, with the correction factors of each](../assets/figures/epnpns-vs-pnp-dark.svg#only-dark)

Classical PNP-NS treats ions as points in a uniform solvent; ePNP-NS gives them a finite size and makes their transport depend on the local salt concentration and the distance to the wall.
{ .np-caption }

<div class="grid cards" markdown>

-   :material-scale-balance:{ .lg .middle } **[The specification](../_generated/model/specification.md)**

    ---

    Defines the exact requirements, governing equations (§4), numerical methods (§6), and
    verification plan (§7) that the code implements and the test suite checks.

    [:octicons-arrow-right-24: Open specification](../_generated/model/specification.md)

-   :material-library-outline:{ .lg .middle } **[The knowledge base](../_generated/model/knowledge/index.md)**

    ---

    Verified scientific and technical background: electrokinetics theory, nanopore biology, ClyA
    geometry and fixed charge, FEM discretisation notes, the settings of the reference model, and
    documented literature errata.

    [:octicons-arrow-right-24: Browse knowledge base](../_generated/model/knowledge/index.md)

</div>

The specification is where the model equations are stated. Other pages show one only where it helps
you use `nanopnp`, with a link to the part of the specification it comes from; check it there before
relying on it elsewhere. Several third-party summaries of the ePNP-NS framework contain sign errors
(in the wall function and steric flux) or misprinted coefficients. All six known errata in the
original printed sources ([Willems et al. (2020)][willems2020];
[Willems (2021)][willems2021thesis]) are documented with full arithmetic in the
[errata note](../_generated/model/knowledge/01-physics-epnpns/08-errata-in-the-source-with-the-arithmetic.md)
and in [§4.6 of the specification](../_generated/model/specification/04-physics.md#46-errata-in-the-source-material).
Where printed sources and the reference model report ([Willems (2020)][willems2020comsol])
disagree, the model report governs. Full citations, DOIs, and BibTeX exports are collected in the
[Bibliography](../reference/bibliography.md).

## Mapping case-file options to the specification

The [case-file reference](../_generated/reference/case-file.md) lists every option, its accepted
values, and its validated default. The table below maps each major case-file setting to the
specification clause that defines its physics or numerics:

| Case-file path | Normative clause |
|---|---|
| `physics.model` | PHY-21 (named models), PHY-24 (Poisson–Boltzmann as its own model) |
| `electrolyte.corrections.<property>.model` | PHY-22 (independent toggles), PHY-10–PHY-13 (functional forms, coefficients, validity range) |
| `electrolyte.corrections.<property>.concentration`, `.wall` | PHY-10, PHY-11 (bulk concentration vs wall-distance corrections) |
| `electrolyte.corrections.steric.model` | PHY-04, PHY-05 (size-modified steric flux and sign), PHY-06 (packing limit gate, which applies only with the steric flux) |
| `electrolyte.driver` | PHY-01 (mean ion concentration driver rather than ionic strength) |
| `electrolyte.parameters` | PHY-12, §11 (fitted coefficients and provenance) |
| `physics.migration` | PHY-04 (the drift in the ion flux), PHY-22 (opt-out deviation; on in the validated model) |
| `physics.flow`, `physics.variable_density`, `physics.inertia` | PHY-07, PHY-08 (fluid flow and body force), PHY-22 |
| `physics.density_continuity` | PHY-07 (conservation of the water's mass; on by default with the flow and a varying density), PHY-22 |
| `physics.dielectric_gradient_forces` | PHY-23 (opt-in deviation; off in the validated model) |
| `physics.solid_permittivities` | PHY-03, PHY-20 (permittivity by material domain) |
| `boundary_conditions.*` | PHY-09 (boundary conditions), NUM-24 (ionic current sign convention) |
| `inputs.charge`, `inputs.eps_r` | PHY-16–PHY-20 (fixed charge, axis guard, conservation, dielectric field) |
| `numerics.wall_distance.*` | PHY-02 (distance to pore boundary only), NUM-31, NUM-34 |
| `numerics.elements.*` | NUM-01, NUM-03 (finite-element polynomial orders and velocity–pressure pair) |
| `numerics.stabilisation` | NUM-11–NUM-15 (§6.4 stabilisation modes) |
| `numerics.nonlinear.*` | NUM-16, NUM-17 (damped Newton and per-step gates), NUM-20 (fallbacks) |
| `numerics.continuation` | NUM-18 (continuation ladder) |
| `numerics.log_variables` | NUM-02 (log-concentration formulation; on by default with the flow, incompatible with PHY-23) |
| `numerics.linear.solver` | NUM-21 (sparse direct solver), CON-11 (default solver licence) |
| `outputs` | NUM-23–NUM-29 (§6.7 dual current extraction, derived quantities, analyte forces) |

## Verification

Section 7 of the specification describes the four-tier verification and validation strategy (unit
tests, analytic benchmarks, cross-implementation checks, and experimental reproduction). The test
suite also runs the worked examples' commands, most of them nightly.

The page [Validation against published results](../_generated/model/validation.md) plots the latest
comparison with the simulations of [Willems et al. (2020)][willems2020] and with the measured
currents, and lists each result that lies outside its limit.

<!-- bibliography-refs:start -->
[willems2020]: ../reference/bibliography.md#willems2020
[willems2020comsol]: ../reference/bibliography.md#willems2020comsol
[willems2021thesis]: ../reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
