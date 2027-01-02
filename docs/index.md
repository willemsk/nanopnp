---
title: nanopnp — Multiscale nanopore simulation in Python
hide:
  - navigation
  - toc
---

<div class="np-hero" markdown>

![nanopnp — Multiscale nanopore simulation and design in Python](assets/banner-animated-light.svg#only-light)
![nanopnp — Multiscale nanopore simulation and design in Python](assets/banner-animated-dark.svg#only-dark)

Open-source continuum simulation of biological nanopores implementing the extended
Poisson–Nernst–Planck and Navier–Stokes (**ePNP-NS**) framework of
[Willems et al. (2020)][willems2020] (*Nanoscale* **12**, 16775–16795;
[10.1039/D0NR03114C](https://doi.org/10.1039/D0NR03114C))—as a reproducible, scriptable Python
pipeline and browser workbench.
{ .np-hero-lead }

<div class="np-hero-actions" markdown>
[Get started](getting-started.md){ .md-button .md-button--primary }
[Explore the model](explore/index.md){ .md-button }
[Browse worked examples](examples/index.md){ .md-button }
</div>

</div>

!!! info "Pre-alpha software"
    `nanopnp` is under active development. A preliminary comparison against the published ClyA-AS
    results was recorded in `v0.8.0`, the rebuilt browser workbench ships in `v0.9.0`, the interface
    for AI agents ships in `v0.10.0`, and full gated validation is scheduled for `v0.11`. See the
    [release notes](_generated/project/changelog.md) for what each version delivers, and
    [Validation against published results](_generated/model/validation.md) for the latest comparison.

The interactive pages of [Explore the model](explore/index.md) show results of `nanopnp` for a
real pore, ClyA. [Equations and current](explore/equations.md) shows how the current depends on each
part of the model, and [Voltage and salt](explore/voltage-and-salt.md) shows how it depends on the
applied voltage and on the salt concentration. The pages run in the browser and require neither
Python nor an installation.

<div class="np-sweep">
  <a href="explore/voltage-and-salt/">
    <picture>
      <source media="(max-width: 767.98px)" srcset="assets/figures/voltage-sweep-narrow-light.svg" />
      <img loading="lazy" src="assets/figures/voltage-sweep-light.svg#only-light" alt="Maps of the Na⁺ and Cl⁻ concentrations, the electric potential and the velocity of the water in a section through a ClyA pore, beside its current–voltage curve, on which a marker moves as the voltage goes from −150 to 150 mV and back" />
    </picture>
    <picture>
      <source media="(max-width: 767.98px)" srcset="assets/figures/voltage-sweep-narrow-dark.svg" />
      <img loading="lazy" src="assets/figures/voltage-sweep-dark.svg#only-dark" alt="Maps of the Na⁺ and Cl⁻ concentrations, the electric potential and the velocity of the water in a section through a ClyA pore, beside its current–voltage curve, on which a marker moves as the voltage goes from −150 to 150 mV and back" />
    </picture>
  </a>
</div>

The ions, the electric potential and the flow of the water in ClyA, at each voltage of a sweep in 0.15 M NaCl. The figure rests at each solved voltage and interpolates between them. The voltage is applied to the trans side, below the membrane, and the cis side above it is grounded. A negative current means that positive charge flows towards the trans side. **Illustration, not a prediction.** The equations were solved on a coarse mesh, once for each voltage at which the figure rests. [Voltage and salt](explore/voltage-and-salt.md) states the size of the mesh and its effect on the current.
{ .np-caption }

<div class="np-showcase">
  <figure>
    <img src="guide/img/workbench-continuum.png" alt="Finite-element mesh of a ClyA nanopore in a lipid bilayer, coloured by protein, membrane and electrolyte, in the nanopnp browser workbench" />
    <figcaption>2D-axisymmetric mesh of a ClyA pore embedded in a lipid bilayer</figcaption>
  </figure>
  <figure>
    <img src="guide/img/workbench-analysis.png" alt="Map of the electrostatic potential around an idealised charged pore in a membrane, with its contours, in the nanopnp browser workbench" />
    <figcaption>Electrostatic potential around an idealised charged pore at 50 mV</figcaption>
  </figure>
</div>

## Where to start

Starting from a protein structure (PDB/mmCIF, optionally with an MD trajectory), an idealised pore
geometry, or an external mesh, `nanopnp` solves coupled electrostatics, ion transport, and fluid
flow on a 2D-axisymmetric finite-element mesh to return ionic current, conductance, transport
numbers, electro-osmotic flow, and full 2D spatial fields. A voltage sweep adds current
rectification.

<div class="grid cards" markdown>

-   :material-flask-outline:{ .lg .middle } **Experimentalists**

    ---

    Load a pore structure, adjust salt concentration and bias, and visualise predicted currents and
    fields interactively—no Python required.

    [:octicons-arrow-right-24: Start the step-by-step workbench guide](guide/workbench/route.md)

-   :material-console:{ .lg .middle } **Modellers**

    ---

    Run reproducible YAML case files from the command line, warm-start parameter sweeps, and map
    jobs onto HPC clusters.

    [:octicons-arrow-right-24: Case files & sweeps](guide/case-files.md)

-   :material-code-braces:{ .lg .middle } **Developers**

    ---

    Run every pipeline stage from Python or marimo notebooks, plug in custom physics terms or
    workbench views, and inspect the normative model.

    [:octicons-arrow-right-24: Python API & extensions](guide/python.md)

</div>

## Design principles

<div class="grid cards" markdown>

-   :material-fingerprint:{ .lg .middle } **Full provenance for every result**

    ---

    Every run writes a manifest recording input hashes, library versions, mesh quality, solver
    settings, and any deviations from the validated model. Verify any archived result with
    `nanopnp reproduce`.

-   :material-shield-check-outline:{ .lg .middle } **Checks that stop a run**

    ---

    Sliver elements, negative ion concentrations, non-conserved fixed charge, or disagreements
    between the two current-extraction routes stop the run with a diagnostic.

-   :material-tune-variant:{ .lg .middle } **Physics as data and configuration**

    ---

    Fitted electrolyte parameters live in versioned YAML files rather than code, and classical
    PNP-NS is simply ePNP-NS with its corrections switched off—never a separate implementation.

</div>

<!-- bibliography-refs:start -->
[willems2020]: reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
