<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-animated-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-animated-light.svg" />
    <img alt="nanopnp — Multiscale nanopore simulation and design in Python" src="docs/assets/banner-animated-light.svg" width="840" />
  </picture>
</h1>

<div align="center">

[![CI](https://github.com/willemsk/nanopnp/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/willemsk/nanopnp/actions/workflows/ci.yml?query=branch%3Amain)
[![Documentation](https://img.shields.io/readthedocs/nanopnp?label=docs)](https://nanopnp.readthedocs.io/)
[![Release](https://img.shields.io/github/v/tag/willemsk/nanopnp?include_prereleases&sort=semver&label=version)](CHANGELOG.md)
[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)](#status-and-roadmap)
[![Python 3.12–3.14](https://img.shields.io/badge/python-3.12%E2%80%933.14-blue)](pyproject.toml)
[![Licence: BSD-3-Clause](https://img.shields.io/badge/licence-BSD--3--Clause-blue)](LICENSE)
[![Paper DOI](https://img.shields.io/badge/paper-10.1039%2FD0NR03114C-b31b1b)](https://doi.org/10.1039/D0NR03114C)
[![Open in GitHub Codespaces](https://img.shields.io/badge/Codespaces-open-181717?logo=github)](https://codespaces.new/willemsk/nanopnp)

</div>

`nanopnp` is a Python package for simulating ion transport and electro-osmotic flow through
biological nanopores. It implements the extended Poisson–Nernst–Planck / Navier–Stokes
(**ePNP-NS**) framework of [Willems et al. (2020)][willems2020] (*Nanoscale* **12**, 16775–16795;
[10.1039/D0NR03114C](https://doi.org/10.1039/D0NR03114C)), as an automated and reproducible
open-source pipeline.

Starting from a protein structure (PDB/mmCIF, optionally with an MD trajectory), an idealised pore
geometry, or an external mesh, `nanopnp` solves the coupled electrostatics, ion transport, and fluid
flow equations at steady state on a 2D-axisymmetric finite-element mesh. From a single run, you
obtain ionic current and conductance, ion selectivity (transport numbers), electro-osmotic flow
rate, and the underlying 2D spatial fields. A voltage sweep adds current rectification.

The interactive pages of [Explore the model](https://nanopnp.readthedocs.io/en/latest/explore/) show results of `nanopnp` for a real
pore, ClyA. [Equations and current](https://nanopnp.readthedocs.io/en/latest/explore/equations/)
shows how the current depends on each part of the model, and
[Voltage and salt](https://nanopnp.readthedocs.io/en/latest/explore/voltage-and-salt/)
shows how it depends on the applied voltage and on the salt concentration. The pages run in the
browser and require neither Python nor an installation.

<p align="center">
  <a href="https://nanopnp.readthedocs.io/en/latest/explore/voltage-and-salt/">
    <picture>
      <source media="(prefers-color-scheme: dark) and (min-width: 768px)" srcset="docs/assets/figures/voltage-sweep-dark.svg" />
      <source media="(prefers-color-scheme: light) and (min-width: 768px)" srcset="docs/assets/figures/voltage-sweep-light.svg" />
      <source media="(prefers-color-scheme: dark)" srcset="docs/assets/figures/voltage-sweep-narrow-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="docs/assets/figures/voltage-sweep-narrow-light.svg" />
      <img alt="Maps of the Na⁺ and Cl⁻ concentrations, the electric potential and the velocity of the water in a section through a ClyA pore, beside its current–voltage curve, on which a marker moves as the voltage goes from −150 to 150 mV and back" src="docs/assets/figures/voltage-sweep-light.svg" />
    </picture>
  </a>
</p>

The ions, the electric potential and the flow of the water in ClyA, at each voltage of a sweep in
0.15 M NaCl. The figure rests at each solved voltage and interpolates between them. The voltage is
applied to the trans side, below the membrane, and the cis side above it is grounded. A negative
current means that positive charge flows towards the trans side.
**Illustration, not a prediction.** The equations were solved on a coarse mesh, once for each voltage
at which the figure rests.
[Voltage and salt](https://nanopnp.readthedocs.io/en/latest/explore/voltage-and-salt/) states the size of the mesh and its effect on the current.

<table>
  <tr>
    <td><img src="docs/guide/img/workbench-continuum.png" alt="Finite-element mesh of a ClyA nanopore in a lipid bilayer, coloured by protein, membrane and electrolyte, in the nanopnp browser workbench" /></td>
    <td><img src="docs/guide/img/workbench-analysis.png" alt="Map of the electrostatic potential around an idealised charged pore in a membrane, with its contours, in the nanopnp browser workbench" /></td>
  </tr>
  <tr>
    <td align="center"><em>2D-axisymmetric mesh of a ClyA pore embedded in a lipid bilayer</em></td>
    <td align="center"><em>Electrostatic potential around an idealised charged pore at 50 mV</em></td>
  </tr>
</table>

## Key capabilities

- **End-to-end structure pipeline.** Turn a PDB/mmCIF structure, optionally with an MD trajectory,
  directly into a charged continuum model: align the pore axis, protonate with PDB2PQR
  ([Dolinsky et al. (2004)][dolinsky2004]) and PROPKA ([Olsson et al. (2011)][olsson2011]), smear
  atomic density and fixed charges onto the axisymmetric plane, extract and condition the pore
  contour, and generate a quality-checked finite-element mesh.
- **The complete ePNP-NS model, with a switch for each correction.** The corrections for the salt
  concentration and for the pore wall (diffusivity, mobility, permittivity, viscosity, and density)
  and the steric flux can be switched off one by one, as can the migration of the ions in the
  electric field, their advection by the water, and the flow itself. All fitted electrolyte
  parameters live in versioned YAML data files rather than hard-coded formulas, and classical
  PNP-NS, PNP, Poisson, and Poisson–Boltzmann models are built in.
- **Built-in numerical safeguards.** Two independent routes extract the ionic current and must agree
  before a result is accepted. Mesh quality, fixed-charge conservation, concentration positivity,
  and steric packing limits are checked automatically, so that an invalid run stops with a
  diagnostic and returns no number.
- **Convergence at high salt and voltage.** A warm-started continuation ladder raises the salt
  concentration and the applied voltage in steps instead of solving from scratch.
- **Reproducible runs.** Every simulation is defined by a self-contained YAML case file.
  Each pipeline stage caches its output under a content hash, and every run records a full
  provenance manifest (input hashes, library versions, mesh quality, solver settings, and any
  deviations from the validated model). `nanopnp reproduce` re-solves an archived run from scratch
  and verifies every reported number.
- **Parameter sweeps and HPC clusters.** Sweep any case field (voltage, salt concentration,
  geometry, or model switches) with automatic warm-starting from converged neighbours, and map
  sweep points cleanly onto cluster job arrays.
- **Three ways to work.** Use the `nanopnp` command-line interface for reproducible file-driven
  runs, the Python API for scripting and custom extensions, or the local browser workbench
  (`nanopnp gui`) for interactive model building and visualisation.

## Installation

`nanopnp` supports Python 3.12–3.14 on Linux, macOS, and Windows. All dependencies—including the
NGSolve/Netgen finite-element engine—ship as prebuilt binary wheels, so no C++ compiler is needed.

The package will be published to PyPI with the validated `v0.11` release. Until then, install the
latest release wheel from [GitHub Releases](https://github.com/willemsk/nanopnp/releases) using
[uv](https://docs.astral.sh/uv/) or `pip`:

```bash
uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.10.0/nanopnp-0.10.0-py3-none-any.whl"
```

To install from source, clone the full git history—do not use `--depth 1`, as the package version is derived from git
tags—and sync with `uv`:

```bash
git clone https://github.com/willemsk/nanopnp.git
cd nanopnp
uv sync --all-extras
uv run just web
```

`uv run just web` builds the workbench's front end and requires [Node.js](https://nodejs.org) 22.12
or later. Without it, the solver and the command line work as usual, but `nanopnp gui` stops with a
message saying that the front end is not built.

The default installation provides the solver core. Optional extras add workflow capabilities:

| Extra | What it adds |
|---|---|
| `gui` | The local browser workbench (`nanopnp gui`); paired with `structure`, `nanopnp gui --selftest` verifies your installation |
| `structure` | Structure-to-mesh and charge pipelines (MDAnalysis, gemmi, scikit-image, Shapely, PDB2PQR, PROPKA) |
| `plot` | Matplotlib plotting via `nanopnp plot` and the Python API |
| `notebook` | Interactive [marimo](https://marimo.io) notebooks in [`notebooks/`](notebooks/), and the workbench's *Open in Marimo* (includes `plot`) |
| `console` | [IPython](https://ipython.org)'s prompt in the workbench's Python console, which otherwise runs a plain prompt |
| `mcp` | The server that lets an [AI assistant](docs/guide/assistants.md) read and change a project (`nanopnp agent serve`) |
| `examples` | Plotting support for the worked examples (includes `plot`) |
| `gmsh` | Optional Gmsh mesher backend (GPL-2+; never imported by default) |

If you prefer not to install anything locally, you can open the repository directly in GitHub
Codespaces or a VS Code Dev Container using [`.devcontainer/`](.devcontainer).

## Quick start

Run the first [worked example](examples/01-quickstart/README.md) to mesh an idealised cylindrical
pore in 0.1 M NaCl at +50 mV, solve the full ePNP-NS model, inspect the provenance manifest, and
verify that the run reproduces:

```bash
cd examples/01-quickstart
uv run nanopnp run quickstart.case.yaml --store store --run-dir run
uv run nanopnp inspect run
uv run nanopnp reproduce run
```

*(If you installed `nanopnp` into your environment rather than working from a git checkout, omit
`uv run`.)*

From there, explore the rest of [`examples/`](examples/)—covering charged pores, I–V sweeps and
rectification, the Python API, the ClyA reference geometry on an HPC cluster, taking a PDB entry
all the way to a charged simulation, and writing a workbench plugin—or launch the interactive
notebooks in [`notebooks/`](notebooks/).

To launch the browser workbench on a new or existing project folder:

```bash
nanopnp gui my-pore-project
```

## Status and roadmap

`nanopnp` is currently in **pre-alpha**. The core solver, structure-to-mesh and fixed-charge
pipelines, YAML case format, Python API, CLI, sweep engine, provenance system, and browser
workbench are all implemented and covered by automated tests.

A preliminary end-to-end comparison against the published ClyA-AS results from
[Willems et al. (2020)][willems2020] was recorded in [`v0.8.0`](CHANGELOG.md#080). Full, gated validation against the published
datasets and experimental measurements is scheduled for `v0.11`. Until `v1.0`, the case schema and
Python API may still evolve. Planned version numbers follow the order in which the work is
completed, so they may shift.

| Version | Focus | Status |
|---|---|---|
| `v0.1` – `v0.4` | Core ePNP-NS solver, continuation ladder, case schema, CLI/API/sweeps, and full PDB-to-mesh and PDB-to-charge pipelines | Released ([`v0.1.0`](CHANGELOG.md#010---2026-09-02) – [`v0.4.0`](CHANGELOG.md#040---2026-10-04)) |
| `v0.5` – `v0.7` | Python `Case`/`Session` interface, plotting, marimo notebooks, initial browser workbench, composable physics kernel, and 3D benchmarks | Released ([`v0.5.0`](CHANGELOG.md#050---2026-11-02) – [`v0.7.0`](CHANGELOG.md#070---2026-11-30)) |
| `v0.8` | Library foundations: open model terms, unequal reservoirs and reversal potential, XDMF/HDF5 exports, verification ledger, mesh-error estimation, solver speed-up, and preliminary paper comparison | Released ([`v0.8.0`](CHANGELOG.md#080)) |
| `v0.9` | Rebuilt browser workbench: results tree, guided workflow, physics composer, and complete workbench guide | Released ([`v0.9.0`](CHANGELOG.md#090)) |
| `v0.10` | Interface for AI agents: project commands, a skill and a server with a budget for solves, a trust summary for each run, and an opt-in assistant in the workbench | Released ([`v0.10.0`](CHANGELOG.md#0100)) |
| `v0.11` | Validated release of the published model: gated reproduction of published results in CI, comparison with measured currents, a validity class for every run, tutorials, PyPI package, and DOI archive | Planned |
| `v0.12` | Customisable plots, extended figure export, and further interactive pages | Planned |
| `v0.13` | Extended electrolyte model: multi-species electrolytes with a composition for each reservoir, chemical reactions and pH buffers, pore charge regulated by the local pH, fractional protonation, and charge sensitivity | Planned |
| `v0.14` – `v0.15` | Axial force calculations on an analyte through the pore lumen, and analyte trajectories for sensing trends | Planned |
| `v0.16` – `v0.17` | Structural mutator and 2D (r, z) domain sketcher, including solid-state pores | Planned |
| `v0.18` | Release candidate: the extended models compared with measurements, file converters, and installers | Planned |
| `v1.0` | Stable release with long-term API and schema compatibility guarantees, and a JOSS paper | Planned |

See [`CHANGELOG.md`](CHANGELOG.md) for detailed release notes and
[`SPECIFICATION.md`](SPECIFICATION.md) for the full technical roadmap.

## Documentation

The documentation site—covering installation, interactive pages on the model, a user guide, worked
examples, auto-generated CLI/API/case-file references, and the normative physics specification—is built from [`docs/`](docs)
and hosted at [nanopnp.readthedocs.io](https://nanopnp.readthedocs.io/).

| Resource | Description |
|---|---|
| [Getting started](docs/getting-started.md) | Installation, environment checks, and your first simulation |
| [Explore the model](https://nanopnp.readthedocs.io/en/latest/explore/) | Interactive pages on the model's equations and on the effect of voltage and salt, for a ClyA pore |
| [User guide](docs/guide/index.md) | Case files, structures, meshes, charges, sweeps, Python API, notebooks, and workbench |
| [Worked examples](examples/) | Eight runnable examples verified by the test suite |
| [Interactive notebooks](notebooks/) | Six marimo notebooks walking through geometry, charge, solving, and sweeps |
| [`SPECIFICATION.md`](SPECIFICATION.md) | Normative physics equations, numerical methods, architecture, and verification plan |
| [`knowledge/`](knowledge/index.md) | Verified technical background: electrokinetics, nanopore biology, FEM numerics, and published errata |
| [Bibliography](docs/reference/bibliography.md) | Unified literature and software references cited across the specification, knowledge base, and docs |
| [`data/corrections/`](data/corrections) | Versioned electrolyte correction parameter files |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Development setup, testing, and how to contribute |

## Citing

If you use `nanopnp` in your research, please cite both this software (GitHub's *Cite this
repository* button reads [`CITATION.cff`](CITATION.cff)) and the paper whose model it implements:

```bibtex
@article{willems2020,
  title   = {Accurate modeling of a biological nanopore with an extended continuum framework},
  author  = {Willems, Kherim and Rui{\'c}, Dino and Lucas, Florian L. R. and Barman, Ujjal and
             Verellen, Niels and Hofkens, Johan and Maglia, Giovanni and Van Dorpe, Pol},
  journal = {Nanoscale},
  volume  = {12},
  number  = {32},
  pages   = {16775--16795},
  year    = {2020},
  doi     = {10.1039/D0NR03114C}
}
```

## Contributing

Contributions, bug reports, and scientific feedback are warmly welcome—see
[`CONTRIBUTING.md`](CONTRIBUTING.md) for setup instructions and guidelines.

Above all, **verification findings are the most valuable contribution you can make**. If you find a
case where `nanopnp` disagrees with an analytic solution, where two current-extraction routes
diverge, or where convergence degrades unexpectedly, please open a **Verification finding** issue.
Participation is governed by our [Code of Conduct](CODE_OF_CONDUCT.md).

## Licence

The `nanopnp` source code is licensed under the **BSD-3-Clause** licence (see [`LICENSE`](LICENSE)).

Note that a **complete installation** used to solve cases carries **GPL-2+** obligations, because
the default direct linear solver (SuiteSparse UMFPACK) is GPL-2+ and is bundled inside the NGSolve
wheel. Full details of every third-party component and its licence are listed in
[`src/nanopnp/THIRD-PARTY-LICENSES.md`](src/nanopnp/THIRD-PARTY-LICENSES.md), which is included in
every installation and reported by `nanopnp --env`.

<!-- bibliography-refs:start -->
[dolinsky2004]: docs/reference/bibliography.md#dolinsky2004
[olsson2011]: docs/reference/bibliography.md#olsson2011
[willems2020]: docs/reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
