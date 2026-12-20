# nanopnp

**Open-source continuum simulation of biological nanopores in Python.**

`nanopnp` implements the extended Poisson–Nernst–Planck and Navier–Stokes (**ePNP-NS**) framework
of [Willems et al. (2020)][willems2020] (*Nanoscale* **12**, 16775–16795;
[10.1039/D0NR03114C](https://doi.org/10.1039/D0NR03114C)). It replaces a manual COMSOL
Multiphysics workflow with a reproducible, scriptable open-source pipeline.

Starting from a protein structure, an idealised pore geometry, or an external mesh, `nanopnp`
solves the coupled electrostatics, ion transport, and fluid flow equations at steady state on a
2D-axisymmetric finite-element mesh. Each run returns the ionic current and conductance, ion
transport numbers, current rectification, electro-osmotic flow rate, and full 2D spatial fields.

The software is built around three core design principles:

- **Full provenance for every result.** Every run records a manifest containing content hashes of
  all inputs, library versions, mesh quality metrics, solver settings, stabilisation mode, and any
  deviations from the validated model. Every reported result can be reconstructed and verified with
  `nanopnp reproduce`.
- **Fail loudly rather than silently.** Sliver elements, negative ion concentrations, non-conserved
  fixed charge, or disagreements between the two independent current-extraction routes abort the
  run immediately with a clear diagnostic instead of returning a plausible wrong number.
- **Physics as data and configuration.** Fitted electrolyte parameters live in versioned YAML files
  rather than code, and classical PNP-NS is simply ePNP-NS with its corrections switched off—not a
  separate implementation.

!!! warning "Pre-alpha software"
    `nanopnp` is under active development. A preliminary comparison against the published ClyA-AS
    results was recorded in `v0.8.0`, and full gated validation is scheduled for `v0.13`. See the
    [release notes](_generated/project/changelog.md) for what each version delivers.

## Where to start

| If you want to… | Start here |
|---|---|
| Install `nanopnp` and run your first simulation | [Getting started](getting-started.md), then [example 01](_generated/examples/01-quickstart.md) |
| Understand cases, stages, stores, and provenance | [Concepts](guide/concepts.md) |
| Write or customise a simulation case file | [Case files](guide/case-files.md) and the [case-file reference](_generated/reference/case-file.md) |
| Run parameter sweeps on a workstation or HPC cluster | [Sweeps and HPC](guide/sweeps.md) and [example 05](_generated/examples/05-clya-reference.md) |
| Drive `nanopnp` from Python scripts or notebooks | [The Python interface](guide/python.md), [example 04](_generated/examples/04-python-api.md), and the [API reference](_generated/reference/api.md) |
| Build models and explore results interactively | [The workbench](guide/workbench.md) |
| Inspect the exact equations and verification plan | [The model](model/index.md) (normative specification and knowledge base) |
| Browse cited literature and software references, with BibTeX | [Bibliography](reference/bibliography.md) |

## Who nanopnp is built for

`nanopnp` is designed around three overlapping groups of researchers:

- **Method developers**, who script the Python API, test new physics terms or numerical schemes,
  and need complete introspection into every stage.
- **Computational scientists**, who want reproducible, YAML-driven CLI runs and scalable parameter
  sweeps with sensible defaults.
- **Experimental nanopore laboratories**, who want an interactive browser workbench (`nanopnp gui`)
  to load a pore structure, adjust salt concentration and bias, and visualise predicted currents and
  fields without writing Python.

<!-- bibliography-refs:start -->
[willems2020]: reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
