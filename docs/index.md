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
[Willems et al. (2020)][willems2020]—replacing a manual COMSOL workflow with a reproducible,
scriptable Python pipeline and browser workbench.
{ .np-hero-lead }

<div class="np-hero-actions" markdown>
[Get started](getting-started.md){ .md-button .md-button--primary }
[Launch the workbench](guide/workbench.md){ .md-button }
[Browse worked examples](examples/index.md){ .md-button }
</div>

</div>

!!! info "Pre-alpha software"
    `nanopnp` is under active development. A preliminary comparison against the published ClyA-AS
    results was recorded in `v0.8.0`, the rebuilt browser workbench ships in `v0.9.0`, and full
    gated validation is scheduled for `v0.13`. See the
    [release notes](_generated/project/changelog.md) for what each version delivers.

## Choose your path

Starting from a protein structure (PDB/mmCIF or MD trajectory), an idealised pore geometry, or an
external mesh, `nanopnp` solves coupled electrostatics, ion transport, and fluid flow on a
2D-axisymmetric finite-element mesh to return ionic current, conductance, selectivity,
rectification, electro-osmotic flow, and full 2D spatial fields.

<div class="grid cards" markdown>

-   :material-flask-outline:{ .lg .middle } **Experimental nanopore labs**

    ---

    Load a pore structure, adjust salt concentration and bias, and visualise predicted currents and
    fields interactively—no Python required.

    [:octicons-arrow-right-24: Start the guided workbench route](guide/workbench/route.md)

-   :material-console:{ .lg .middle } **Computational scientists**

    ---

    Run reproducible YAML case files from the command line, warm-start parameter sweeps, and map
    jobs cleanly onto HPC clusters.

    [:octicons-arrow-right-24: Case files & sweeps](guide/case-files.md)

-   :material-code-braces:{ .lg .middle } **Method developers**

    ---

    Drive every pipeline stage from Python or marimo notebooks, plug in custom physics terms or
    workbench views, and inspect the normative model.

    [:octicons-arrow-right-24: Python API & extensions](guide/python.md)

</div>

## See it in action

<div class="np-showcase">
  <figure>
    <img src="guide/img/workbench-continuum.png" alt="Finite-element mesh of a ClyA nanopore in a lipid bilayer, coloured by protein, membrane, and electrolyte, in the nanopnp browser workbench" />
    <figcaption>2D-axisymmetric finite-element mesh of a ClyA pore embedded in a lipid bilayer.</figcaption>
  </figure>
  <figure>
    <img src="guide/img/workbench-analysis.png" alt="Map of the electrostatic potential around an idealised charged pore in a membrane, with its contours, in the nanopnp browser workbench" />
    <figcaption>Electrostatic potential and contours around a charged pore at +50 mV.</figcaption>
  </figure>
</div>

## Quick start

=== "Workbench"

    ```bash
    # Install the release wheel with the workbench and structure extras
    uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.9.0/nanopnp-0.9.0-py3-none-any.whl"

    # Launch the browser workbench on a new or existing project folder
    nanopnp gui my-pore-project
    ```

    Press *From a structure to a conductance…* on the start page to follow
    [the guided route](guide/workbench/route.md).

=== "Command line"

    ```bash
    # Copy examples/01-quickstart/ from the repository, then run:
    nanopnp run quickstart.case.yaml --store store --run-dir run
    nanopnp inspect run
    nanopnp reproduce run
    ```

    See [Example 01](_generated/examples/01-quickstart.md) for the full walkthrough.

=== "Python"

    ```python
    from nanopnp import Case, Session

    case = Case.cylinder(concentration_M=0.1, bias_V=0.05, pore_radius_nm=2.0)
    result = Session("store").run(case)
    print(f"I = {result.current_nA:.3f} nA, G = {result.conductance_nS:.3f} nS")
    ```

    See [The Python interface](guide/python.md) and [Example 04](_generated/examples/04-python-api.md).

## Built for scientific rigour

<div class="grid cards" markdown>

-   :material-fingerprint:{ .lg .middle } **Full provenance for every result**

    ---

    Every run writes a manifest recording input hashes, library versions, mesh quality, solver
    settings, and any deviations from the validated model. Verify any archived result with
    `nanopnp reproduce`.

-   :material-shield-check-outline:{ .lg .middle } **Fail loudly rather than silently**

    ---

    Sliver elements, negative ion concentrations, non-conserved fixed charge, or disagreements
    between the two independent current-extraction routes abort immediately with a clear diagnostic.

-   :material-tune-variant:{ .lg .middle } **Physics as data and configuration**

    ---

    Fitted electrolyte parameters live in versioned YAML files rather than code, and classical
    PNP-NS is simply ePNP-NS with its corrections switched off—never a separate implementation.

</div>

## Explore the documentation

<div class="grid cards np-grid-2" markdown>

-   :material-book-open-variant:{ .lg .middle } **User guide**

    ---

    Workflows for case files, protein structures, meshes, fixed charges, sweeps, Python, plugins,
    and all seven workbench suites.

    [:octicons-arrow-right-24: Read the user guide](guide/index.md)

-   :material-play-circle-outline:{ .lg .middle } **Worked examples**

    ---

    Eight runnable examples tested verbatim in CI—from a 10-second idealised pore to a full PDB
    structure and HPC sweep.

    [:octicons-arrow-right-24: Browse examples](examples/index.md)

-   :material-file-document-outline:{ .lg .middle } **Reference**

    ---

    Auto-generated case schema, field format, CLI options, exit codes, Python API, verification
    ledger, parameter files, and BibTeX bibliography.

    [:octicons-arrow-right-24: Open reference](reference/index.md)

-   :material-function-variant:{ .lg .middle } **The model**

    ---

    Normative physics specification, numerical methods, published errata with full arithmetic, and
    the verified knowledge base.

    [:octicons-arrow-right-24: Inspect the model](model/index.md)

</div>

<!-- bibliography-refs:start -->
[willems2020]: reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
