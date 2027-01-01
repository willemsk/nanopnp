---
type: Specification
title: "5.1 Architectural overview"
description: "The linear pipeline of cacheable stages and the module table: which subpackage owns what."
---

### 5.1 Architectural overview

The product is a linear pipeline of pure, cacheable stages. A stage takes typed inputs and emits a
typed, serialisable artefact carrying a content hash; every stage runs standalone, and every
artefact may be inspected, exported, edited and substituted by hand (FR-27). The Python API, the
CLI and the workbench drive the same stage objects (IF-01, IF-02, IF-09).

```
 case file ──►[9 case]──► feeds every stage below

 [1 structure]──┬──►[7 protonation]──┬──────────────────────────────────────┐
                │                    ▼                                      │
                ├───────────────►[2 density]──►[3 symmetry]──┐              │
                │                                            ▼              │
                └──────────────────────────────────────►[4 contour]         │
                                                             │              │
                                                             ▼              │
                                                         [5 region]──┐      │
                                                             │       │      │
                                                             ▼       ▼      ▼
                                                          [6 mesh]─►[7 charge]
                                                             │          │
                                                             └────┬─────┘
                                                                  │ mesh, charge
                                     [8 materials]──►[10 solve]◄──┤
                                                       │   │      │
                                                       │   ▼      │
                                                       │ [11 qoi]◄┤
                                                       │    │     │
                                                       ▼    ▼     │
                                                     [12 report]◄─┘
```

Each arrow is an input the stage registry declares (`core/stages.py`); the mesh and the charge
each feed stages 10, 11 and 12. Stage 9 reads the case file and resolves it, and every other stage
reads its resolved case. The two stages numbered 7 are told apart by name (§5.2's design note on
stage 7).

| Module | Responsibility |
|---|---|
| `core/` | Units and scaling, constants, content hashing, errors and exit classes, paths, the public-name list, the stage registry (`core/stages.py`) |
| `structure/` | PDB/mmCIF and trajectory IO, alignment, symmetry-axis detection |
| `density/` | Gaussian smearing to grid, ensemble averaging, grid IO |
| `symmetry/` | Cₙ averaging, azimuthal reduction to (r, z), variance diagnostics |
| `geometry/` | Contour extraction, polyline conditioning, CAD assembly, analyte bodies |
| `mesh/` | Mesher adapters (netgen, gmsh), size fields, quality gates; boundary layers are FR-11, after v1.0 |
| `numerics/` | Linear-solver adapters, damped Newton, the state and increment gates, the axisymmetric measure (§8.2.8 H11) |
| `charge/` | PDB2PQR driver, partial charges, smearing, axisymmetric projection, dielectric |
| `materials/` | Electrolyte models and the pluggable correction registry |
| `physics/` | Weak forms: Poisson, Nernst–Planck, Navier–Stokes; the wall-distance field |
| `solve/` | Continuation ladder, warm start, the solve stage |
| `post/` | QoI extraction: current, transport number, EOF, rectification, forces; the solved fields, their read between nodes and the definitions evaluated on them (§3.1's NOTEs; WP7.04, WP7.05); the coefficient a solve deploys, its element means and the data of a 3D scene of it or of a solved field (WP7.06; RUL-7.06-1) |
| `plot/` | Figures of every stage's artefact and of a sweep, drawn from the stored results alone with Matplotlib (the `plot` extra); imports no backend (§8.2.14 P3) |
| `sweep/` | Sweep documents, planning and result collection; the members run through the `Session` (`api/`) |
| `io/` | Case-file schema, artefact and resolved-case types, the solution-field vocabulary, result store, provenance manifests: the base every stage imports, importing only `core` at run time (`MOD-04`; WP38) |
| `pipeline/` | Case resolution and the checks against the registries, the pipeline walk: the assembler, which imports the stages (`MOD-04`; WP38) |
| `api/` | The Python interface: the `Case`, the `Session` that runs, sweeps and reopens it, and reproduction, and the facade that reads one run's record, fields and definitions from its folder (RUL-P7.1-1; WP7.05), and the process that runs a walk apart and is ended with every process it started (WP15.01), and the comparison of two runs and the trust summary of one (WP15.01); the command line, the shell and the sweep runner run through it, above `sweep/` (IF-01; §8.2.23 Y4) |
| `agent/` | The agent interface (FR-56, FR-57): the named actions on a project, which reach the library through `api/` alone; the commands and the workbench import them; the record of actions; the skill that teaches an assistant the commands, which the wheel carries; and the server that offers the actions and the skill to an assistant program, under the `mcp` extra (WP15.02); the budget of an assistant's solves, and the requests that wait in the project for the user (WP15.03); in `agent/chat/`, the assistant in the workbench's page (FR-57), which imports nothing of the workbench: the service that the user named and its switch, the key in memory, the two formats, what is sent, the check of each number, the offered actions, the conversation with its file, which is the list of what was sent, and the request that a solve of its leaves for the user (WP15.04) |
| `cli/` | Command-line entry points |
| `gui/` | The workbench: its view-models in `gui/web/`, and its server and its plugins' Python sides in `gui/workbench/`, among them the assistant's turns, whose edits are steps of the workbench's history (FR-57; WP15.04); the front end's TypeScript sources lie in `web/` (ADR-004) |
| `validation/` | The comparison of a finished run with a COMSOL export and the ladder that attributes a difference (VAL-01 to VAL-04); the data of the documentation's explainers; the charged tube that the workbench's fixture and the tests walk; a pore's validated range, read from `data/validation/` (FR-49, §7.5; WP12.03) |
| `case.py` (top level) | The public case module: `Case` and its blocks, re-exported from `api/` and `io/` |

The accepted import relation between these subpackages, its layer order and the subpackages that
reach the backend are recorded in `docs/project/modularity-layering.yaml` (VER-61, VER-65); read it
before adding an import across subpackages.

NOTE (the module table; §8.2.36 AL6): the site's *Architecture* page is generated from the tree at
each build. VER-79 holds this table's module rows equal to the subpackages; the responsibilities
are written here.

NOTE (the development tools; RUL-0.1151-3): `src/nanopnp_dev/` holds the tools that only this
repository's tests, scripts and documentation use: the measure of the code's structure, the timing
of the solver, and the comparisons with the paper, with APBS and with exact solutions. No wheel or
source distribution carries it; GitHub's download does (§7.6), because the documentation's scripts
import it. No module of `src/nanopnp/` may import it or name it in a string (VER-134 (c)), so it has
no row in the table above and no place in the layer order. The checks of a source file read it as
they read the library (VER-56's walk, VER-61's search for cycles, VER-70, VER-72, VER-88,
VER-89 (c), VER-134 (a)).
