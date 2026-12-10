# nanopnp

**Continuum simulation of biological nanopores, in open-source Python.**

[![CI](https://github.com/willemsk/nanopnp/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/willemsk/nanopnp/actions/workflows/ci.yml?query=branch%3Amain)
[![Documentation](https://img.shields.io/readthedocs/nanopnp?label=docs)](https://nanopnp.readthedocs.io/)
[![Version](https://img.shields.io/github/v/tag/willemsk/nanopnp?include_prereleases&sort=semver&label=version)](CHANGELOG.md)
[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)](#status-and-roadmap)
[![Python 3.12–3.14](https://img.shields.io/badge/python-3.12%E2%80%933.14-blue)](pyproject.toml)
[![Licence: BSD-3-Clause](https://img.shields.io/badge/licence-BSD--3--Clause-blue)](LICENSE)
<br>
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![mypy: strict](https://img.shields.io/badge/mypy-strict-2a6db2)](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict)
[![Paper DOI](https://img.shields.io/badge/paper-10.1039%2FD0NR03114C-b31b1b)](https://doi.org/10.1039/D0NR03114C)
[![Open in GitHub Codespaces](https://img.shields.io/badge/Codespaces-open-181717?logo=github)](https://codespaces.new/willemsk/nanopnp)

`nanopnp` implements the **ePNP-NS** framework of Willems et al., *Nanoscale* **12**, 16775–16795
(2020) ([10.1039/D0NR03114C](https://doi.org/10.1039/D0NR03114C)), and replaces a COMSOL
Multiphysics workflow. Given a pore geometry, an electrolyte and an applied bias, it solves the
extended Poisson–Nernst–Planck / Navier–Stokes equations at steady state on a 2D-axisymmetric
finite-element mesh and returns the ionic current and conductance, the transport numbers, the
current rectification and the electro-osmotic flow rate. Every result carries a provenance manifest
that can reconstruct the run.

## Highlights

- **The validated model, and its ablations.** Each ePNP-NS correction (diffusivity, mobility,
  permittivity, viscosity, density) switches independently; its fitted parameters are versioned
  data, not code. Classical PNP-NS is a configuration, and `pnp`, `poisson`, `pb` and `pb-linear`
  are named models.
- **Numbers you can trust or none at all.** Two independent routes extract the ionic current, and
  must agree before a value is returned. Concentration positivity, packing fraction and element
  quality are gated; a failed gate aborts with the gate, the quantity and its location, never with a
  plausible wrong answer.
- **Hard cases by continuation.** A ladder, warm-started from rung to rung, reaches high salt and
  bias rather than relying on a cold solve.
- **Reproducible by construction.** A case file (`nanopnp/case/v0.8`) is the unit of work. Every
  stage emits a content-hashed artefact; every run records its inputs, library versions, solver
  settings, stabilisation mode and every switch set away from the validated default.
  `nanopnp reproduce` re-solves a run and checks every number.
- **Sweeps and clusters.** Any case field can be swept; each point is an independent job started
  from a converged neighbour, so a sweep maps onto an HPC job array.
- **Three ways in.** The `nanopnp` command line, a Python API of twenty stable names, and the
  browser workbench (`nanopnp gui`): six suites over a project folder, a run queue, live
  convergence plots and a field viewer.
- **Comparable with the reference.** A reference-matching stabilised mode, and a Tier-3 comparison
  with the paper's published current–voltage curves and in-pore averages.

## Status and roadmap

**Pre-alpha.** The solver core, the case file, the command line, sweeps, provenance, the browser
workbench and the user documentation with seven worked examples are implemented and tested. A mesh
is supplied from outside, generated for an idealised pore or the ClyA reference geometry, or built
from a PDB structure by the geometry pipeline. Fixed charge is supplied as a field, or protonated
with PDB2PQR and PROPKA and deposited on the mesh by the charge pipeline. Nothing is a validated
release yet: the comparison against the paper's published results gates v0.13. The case schema and
the Python API may change until the stable v1.0 (`SPECIFICATION.md` §8.2.6 F4).

| Release | Phase | Scope | State |
|---|---|---|---|
| v0.1 | 0 | Spike: the coupled model on an analytic pore, the continuation ladder, analytic benchmarks | **released**, [`v0.1.0`](CHANGELOG.md#010---2026-09-02) |
| v0.2 | 1 | Solver core: external meshes and fields, QoI extraction, frozen case schema, API, CLI, sweeps | **released**, [`v0.2.0`](CHANGELOG.md#020---2026-09-24) |
| v0.3 | 2 | Geometry pipeline: a PDB structure aligned, smeared, symmetry-reduced, contoured and meshed | **released**, [`v0.3.0`](CHANGELOG.md#030---2026-09-30) |
| v0.4 | 3 | Charge pipeline: PDB2PQR charges, smeared fixed charge and dielectric; the paper's pipeline end to end | **released**, [`v0.4.0`](CHANGELOG.md#040---2026-10-04) |
| v0.5 | 4 | Polish and user testing: the Python interface (a case and its session), figures, notebooks; the architecture's modularity explored, then the physics, numerics, API and CLI tested by a user | **released**, [`v0.5.0`](CHANGELOG.md#050---2026-11-02) |
| v0.6 | 5 | Graphical interface: a design and requirements document with mockups, then the browser workbench, which replaced the Qt shell | **released**, [`v0.6.0`](CHANGELOG.md#060---2026-11-22) |
| v0.7 | 6 | The cleanup and the kernel: a ground-up review; a physics model of registered terms an installed package can add to; 3D benchmarks | **released**, [`v0.7.0`](CHANGELOG.md#070---2026-11-30) |
| v0.8 | 7 | The library's foundations: results and registries restructured, the model's open terms, exports, a verification ledger, mesh-error estimates, the speed-up | next |
| v0.9 | 8 | The workbench rebuilt: the results tree, the guided route, the physics composer, the full guide | planned |
| v0.10, v0.11 | 9, 10 | The workbench's structural mutator and 2D sketcher, each a library capability first | planned |
| v0.12 | 11 | Forces on an analyte on the pore's axis, a library capability first | planned |
| v0.13 | 12 | Validated release: the published results reproduced, V&V in CI, tutorials, JOSS submission, DOI archive | planned |
| v1.0 | — | Stable release: the API stability promise; its content is the author's to define | planned |

From v0.8, a phase's close takes the next minor version in the order the phases close, so a planned
number can move. Each merged work package is tagged `vX.Y.Z-alpha.N` toward the next release, in
merge order, and the package version is derived from the tag. The history is in
[`CHANGELOG.md`](CHANGELOG.md); the release plan is in [`SPECIFICATION.md`](SPECIFICATION.md) §2.7
and §8.

## Installation

`nanopnp` reaches PyPI with the validated release, v0.13. Until then, install a release's wheel,
which carries the built workbench, with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.9.0-alpha.2/nanopnp-0.9.0a2-py3-none-any.whl"
```

Where the release's page lists no wheel, install from the source, cloning the full history (not
`--depth 1`: the version is read from the nearest git tag):

```bash
git clone https://github.com/willemsk/nanopnp.git
cd nanopnp
uv sync --all-extras
uv run just web
```

`uv run just web` builds the workbench's front end and needs [Node](https://nodejs.org) 22.12 or later;
without it, the workbench opens with `nanopnp gui --classic` alone. The default install is the
solver core, from binary wheels only. The extras add:

| Extra | Adds |
|---|---|
| `gui` | The browser workbench (`nanopnp gui`); with the `structure` extra, `nanopnp gui --selftest` checks an installation |
| `plot` | Matplotlib, for the figures of a run (`nanopnp plot`) |
| `notebook` | The `plot` extra and marimo, for the [notebooks](notebooks/) |
| `examples` | The `plot` extra, for the worked examples' plots |
| `structure` | The structure-to-mesh pipeline's dependencies (v0.3), and PDB2PQR for the charge pipeline (v0.4) |
| `gmsh` | The optional gmsh mesher backend (GPL-2+, never on the default path) |

To install nothing locally, use the VS Code Dev Container or GitHub Codespace configuration in
[`.devcontainer/`](.devcontainer).

## Quick start

This is [example 01](examples/01-quickstart/README.md):

```bash
cd examples/01-quickstart
uv run nanopnp run quickstart.case.yaml --store store --run-dir run
uv run nanopnp inspect run
uv run nanopnp reproduce run
```

It meshes an idealised pore, solves the validated ePNP-NS model on it, reads the run's provenance
back, and re-solves it to check that every number reproduces. The [worked examples](examples/) go
on to a charged pore, an I–V sweep, the Python API, the ClyA reference geometry on a cluster, and a
PDB entry taken to a mesh and then to a charged run.

`uv run pytest` runs the test suite and `uv run just docs` builds the documentation;
[`CONTRIBUTING.md`](CONTRIBUTING.md) gives the rest of the development set-up.

## Documentation

The documentation holds a user guide, the seven worked examples, and generated case-file,
command-line and API references, built from [`docs/`](docs) with MkDocs; the model pages render
the specification and the knowledge base verbatim. It will be hosted at
[nanopnp.readthedocs.io](https://nanopnp.readthedocs.io/) once that project is connected.

| Path | Content |
|---|---|
| [`SPECIFICATION.md`](SPECIFICATION.md) | Requirements, physics, design, numerics and V&V plan |
| [`CHANGELOG.md`](CHANGELOG.md) | Every tagged version, and what each work package delivered |
| [`knowledge/`](knowledge/index.md) | Verified knowledge base: physics, numerics, biology, tooling |
| [`examples/`](examples) | Seven worked examples, each executed by a test |
| [`docs/`](docs) | The documentation site's sources (`mkdocs.yml` at the root) |
| [`data/corrections/`](data/corrections) | Fitted correction parameters, one file per electrolyte |
| [`docs/validation/`](docs/validation) | The COMSOL field comparison, kept but not required: frozen cases, probe grid, export contract |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to report a finding, set up, and get a change accepted |
| [`CLAUDE.md`](CLAUDE.md) | Instructions for coding agents and contributors; its workflow commands are the maintainer's |

## Citing

If you use `nanopnp`, please cite both the software (GitHub's *Cite this repository* reads
[`CITATION.cff`](CITATION.cff)) and the paper it implements:

```bibtex
@article{willems2020accurate,
  title   = {Accurate modeling of a biological nanopore with an extended continuum framework},
  author  = {Willems, Kherim and Rui{\'c}, Dino and Lucas, Florian L. R. and Barman, Ujjal and
             Verellen, Niels and Hofkens, Johan and Maglia, Giovanni and Van Dorpe, Pol},
  journal = {Nanoscale},
  volume  = {12},
  pages   = {16775--16795},
  year    = {2020},
  doi     = {10.1039/D0NR03114C}
}
```

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). A pull request is code, its tests and one note; the
maintainer's sessions add the plans, the review records and the rulings, and review an outside pull
request without running it. Findings are more welcome than fixes: if a benchmark disagrees with a
known answer, or two extraction routes disagree, please open a **Verification finding** issue. That
evidence is worth more than a green test suite. Participation is under the
[Code of Conduct](CODE_OF_CONDUCT.md).

## Licence

BSD-3-Clause. See [`LICENSE`](LICENSE) and [`CITATION.cff`](CITATION.cff).

An **installation** that runs a case is used under GPL-2+, while the library stays BSD-3: its
default direct solver, SuiteSparse UMFPACK, is GPL-2+ and ships inside the NGSolve wheel. See
[`src/nanopnp/THIRD-PARTY-LICENSES.md`](src/nanopnp/THIRD-PARTY-LICENSES.md), which travels with
every installation; `nanopnp --env` states the obligation and names that file.
