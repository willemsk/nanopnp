---
type: Specification
title: "2. Product overview"
description: "Places nanopnp beside COMSOL in the source work, and describes the reference implementation, product functions, users, environment and release scope."
---

## 2. Product overview

### 2.1 Product context

`nanopnp` occupies the position held by COMSOL Multiphysics in the source work and additionally
automates the manual steps preceding the solve. The source Methods section records "manual removal
of overlapping and superfluous vertices to improve the quality of the final computational mesh",
and the COMSOL model report tabulates the conditioned ClyA boundary as a 190-vertex polygon (§5.2.1). COMSOL is
retained during development as a differential-testing oracle (§7.4), not as a runtime dependency.

### 2.2 Reference implementation

The geometry and conditions of the COMSOL model being replaced, as recorded in the model report and the
ESI; Appendix B gives its solver, mesh and sweep settings. The model is 2D axisymmetric, exploiting
ClyA's C₁₂ symmetry.

| Aspect | Value |
|---|---|
| Domains | Pore dielectric body, DPhPC bilayer, two electrolyte reservoirs |
| Reservoirs | Hemispherical half-discs, R = 250 nm, one either side of the membrane |
| Membrane | 2.8 nm thick; quadrilateral with vertices (r = 2, z = −1.4), (3.5, +1.4), (250, +1.4), (250, −1.4) nm; the slanted inner edge lies *inside* the pore body over its whole length, so the assembled membrane meets the pore on the pore's own outer surface (§5.2.1) |
| Pore extent | z from −1.85 nm (`z_trans`) to +12.25 nm (`z_cis`); r ≈ 1.65–5.66 nm |
| Pore boundary | Closed polygon; the delivered 185-vertex table is the geometry of record, the model report tabulates 190 after its import conditioning (§5.2.1) |
| Geometry vertices | 196 for the assembled region (3 domains, 198 boundaries): the 190 polygon vertices, the two points where the membrane planes z = ±1.4 cut the pore's outer surface, the membrane's two outer corners on the reservoir arc, and the arc's two endpoints on the axis (§5.2.1) |
| Structure | PDB 2WCD (Mueller et al., *Nature* **459**, 726, 2009), as the ClyA-AS variant, not wild type |
| Electrolyte | Aqueous NaCl, binary monovalent |
| Bias range | −200 to +200 mV; 0.05–3 M experimentally, 0.005–5 M simulated |
| Temperature | 298.15 K (experiments at 25 ± 1 °C) |
| Pore treatment | Dielectric body, impermeable to ions and to water |

### 2.3 Product functions

| ID | Function |
|---|---|
| S1 | Sweep over salt concentration × bias × pore mutant as independent steady solves, dispatched as an HPC job array, warm-started from neighbouring points, collected into one dataset. |
| S2 | Axial force profile on an analyte at a series of positions through the lumen, integrated to an electro-osmotic PMF. |
| S3 | Desktop run: load a PDB, accept defaults, run, obtain an I–V curve and a field map, export figure and case file. |
| S4 | Regeneration of the published ClyA figure set from one command, as a CI regression test. |

### 2.4 User classes

| ID | Persona | Environment | Primary need |
|---|---|---|---|
| P1 | Method developers | Linux workstation and HPC, Python | Scriptable API, sweeps, ability to change the physics, full introspection |
| P2 | Collaborating computational scientists | Linux/macOS, Python-literate | Config-file-driven CLI runs, reproducible cases, sensible defaults |
| P3 | Experimental nanopore laboratories | Windows/macOS laptop, no Python | The workbench, installed with one documented command and opened in the browser: select a PDB, set salt and voltage, obtain a prediction and a visualisation |

### 2.5 Operating environment

| Aspect | Value |
|---|---|
| Operating systems | Windows, macOS, Linux |
| Python | 3.12 to 3.14 (§8.2.2 B4; §8.2.53 BC22) |
| Execution modes | Headless library and CLI; HPC job arrays; the browser workbench |
| Solver hardware | Single node, serial per solve; parallelism at the job level |
| Direct-solve ceiling | About 2–5 × 10⁶ DOF for a sparse direct factorisation |
| Reference problem size | About 1.2 × 10⁵ cells, five fields, factorisable on a laptop |

### 2.6 Assumptions and dependencies

| Dependency | Licence | Role |
|---|---|---|
| NGSolve / Netgen 6.2.2608+ | LGPL-2.1 | FEM backend and default mesher (ADR-001) |
| Gmsh 4.15.2+ | GPLv2+ | Optional mesher backend (ADR-002) |
| MDAnalysis 2.11+ | LGPLv3 | Structure and trajectory input, alignment |
| gemmi 0.7.5+ | MPL-2.0 | mmCIF structure input, read with gemmi itself (WP18); MDAnalysis reads mmCIF only from 2.11, and through gemmi. Reading CCP4/MRC maps (IF-05) |
| PDB2PQR 3.8.0+ | BSD-3 | Protonation states and partial charges |
| PROPKA 3.5.1+ | LGPL-2.1 | pKa prediction, installed as a PDB2PQR dependency. Licensed LGPL-2.1 (its package metadata), acceptable under CON-09 |
| APBS 3.4.1 | BSD-3 | Poisson-only cross-check (VAL-06), run from the `apbs-binary` wheels (Apache-2.0 packaging; Linux x86_64 and macOS) in a test-only dependency group, never on the end-user path (§8.2.4 D3) |
| scikit-image 0.26+, Shapely 2.2+ | BSD-3 | Contour extraction, polyline conditioning |
| meshio 5.3.5+ (MIT), GridDataFormats 1.2+ (LGPL) | as noted | Mesh interchange; reading and writing OpenDX grids and writing CCP4 maps |
| SuiteSparse UMFPACK | GPL-2+ | Direct linear solver, default (built into the NGSolve wheel; CON-11) |
| SciPy 1.18.1+ SuperLU | BSD | Direct linear solver, selectable fallback |
| threadpoolctl 3.8.0+ | BSD-3 | The solve's BLAS held to one thread inside NGSolve's task manager (RUL-7.16-5) |
| FastAPI 0.165+, Uvicorn 0.55+ | BSD-3, BSD-3 | The workbench's server, the `gui` extra (ADR-004) |
| IPython 9.19.1+ | BSD-3 | The workbench console's prompt, the `console` extra (WB-123) |
| mcp 2.4.1+, below 3 | MIT | The Model Context Protocol's library, on which the server of FR-56 is built, the `mcp` extra |

NOTE (§2.6, the workbench, v0.6). The `gui` extra takes Matplotlib (its own permissive licence), whose
registered colour maps the workbench offers by name (§8.2.45 AU2). The front end draws every (r, z) view and 3D view with vtk.js (BSD-3-Clause) and every plot of y
against x with Plotly (plotly.js, MIT), each from its own release, from its shared views' package, WP8.05
(the tree of results' package before RUL-P8.3-4; WP5.22 before §8.2.47 AW1; WB-57; RUL-8.02-3; CON-09). Neither
uPlot nor NGSolve's `webgui` ships with it, and the `gui` extra takes no NiceGUI (RUL-P8.3-1).

NOTE (§2.6, Python beside the workbench, v0.9; RUL-8.25-3). Two extras serve the workbench's Python and
neither is needed to run it. The `console` extra takes IPython (`ipython>=9.19.1`, BSD-3-Clause), vetted under
CON-09 with the fifteen packages it brings, each under a BSD, MIT, ISC or Apache-2.0 licence; where it is
installed the console of the bottom panel runs IPython's prompt, and otherwise a plain prompt. The `notebook`
extra takes Marimo (`marimo>=0.26.0`, Apache-2.0), which *Open in Marimo* needs and without which it is refused,
naming the extra. The self-test runs one source in the console's shell where IPython is installed.

NOTE (§2.6, the assistant's server; FR-56). The `mcp` extra takes `mcp` (`mcp>=2.4.1,<3`, MIT), vetted under CON-07
and CON-09 with the twenty-seven packages it brings, each under an MIT, MIT-0, BSD, Apache-2.0 or PSF licence, and on
Windows with pywin32 (PSF), of whose files `adodbapi` alone is under the LGPL-2.1 and is imported by nothing here.
Without the extra the server is refused, naming it, and everything else works. A release of `cryptography`, one of
those packages, from 49.0 on has no wheel for macOS on an Intel processor, so the extra SHALL hold it below 49 there
(CON-07). `mcp` installs the packages of a web server and of a sign-in, which the server of FR-56 loads and never uses.

NOTE (§2.6, the front end rebuilt, v0.9; RUL-P8.2-10). From Phase 8's rebuild the workbench's front end
is prebuilt from React (MIT), React Aria Components (Apache-2.0), Lumino's `@lumino/widgets` and
`@lumino/commands` (BSD-3), plotly.js (MIT), vtk.js (BSD-3), Mol* (MIT) and KaTeX (MIT), each at a pinned release and shipped inside
the wheel with its licence text (CON-07; CON-09; ADR-004's NOTE on the front end rebuilt). Plotly comes
from its own release, keeping every plot of y against x, while vtk.js draws the (r, z) views and the 3D views
(WB-57; RUL-8.02-3). Each package is vetted and its release pinned by the package that first ships it.
It ships its fonts too, Inter for text, JetBrains Mono for numbers and labels and Newsreader for names and
titles, each under the OFL-1.1, as CON-09's NOTE on a font says (WB-21).

NOTE (§2.6, the documentation's scripts; RUL-0.1127-2, RUL-0.1127-4). The scripts that the documentation site serves
to a reader SHALL take only what CON-09 admits for the workbench's front end, each vetted, pinned and kept in the
repository with its licence text, and SHALL fetch nothing from another host. The explainers' figures take KaTeX (MIT) as
the workbench keeps it, and Inter (OFL-1.1) as the static figures do; `docs/scripts/generate.py` copies both into the site.

Assumptions: the published physics, parameters and COMSOL implementation details are CC-BY-4.0 and
suffice for reimplementation; a COMSOL licence remains available during development for
reference-solution generation; MD trajectories are supplied as input.

### 2.7 Release scope

| Release | Phase | Content |
|---|---|---|
| v0.1 | 0 | Spike. Analytic cylindrical/conical pore, coupled steady axisymmetric ePNP-NS, continuation ladder, analytic benchmarks, one COMSOL comparison. No structure pipeline, no GUI. |
| v0.2 | 1 | Solver core on an externally supplied mesh and material/charge fields; full QoI extraction; pluggable correction models; a versioned case-file schema; the Python API (stable from v1.0, IF-01); CLI; sweep runner. |
| v0.3 | 2 | Geometry pipeline: structure and trajectory ingestion, density, symmetry reduction, contour, CAD, mesh. |
| v0.4 | 3 | Charge pipeline: PDB2PQR to smeared ρ_fixed and dielectric field; the physics-model interface (FR-20). Runs the paper's pipeline end to end, from structure to current; the reproduction of the published results is measured at v0.11, Phase 12's release (VAL-16, VAL-17; §8.2.4 D6; §8.2.51 BA5; RUL-p1150-3). |
| v0.5 | 4 | Polish and user testing (§8.2.6 F3): an exploration of the modularity of the implementation architecture, then a user-testing pass over the physics, the numerics, the Python API and the command line. No GUI increment. |
| v0.6 | 5 | Graphical interface (§8.2.6 F5): a design and requirements document with mockups, a visual-feedback workflow, then the browser workbench its plan sets (FR-31 to FR-35, FR-37 to FR-39): six suites over a project folder and a run queue, replacing the Qt shell. |
| v0.7 | 6 | The cleanup and the kernel (§8.2.49 AY1; §8.2.53 BC1, BC7): the records and instructions cleaned up; a review of the program from the ground up (§8.2.51 BA10 to BA13), whose proposals the author ruled (§8.2.53); an orchestrator that carries a work package (BC10); the channel axis's fault at a ragged rim fixed (REV-279; §8.2.51 BA8); then the kernel: a physics model composed of registered terms (FR-40), designed in a package of its own (BC2) and ruled (§8.2.62), with benchmarks solved in 3D, the flow among them (CON-01's NOTE; BL4; RUL-P6.19-1), and a term found in any installed package (BC5). It moves the axis of a structure with a ragged rim (§8.2.51 BA8); the kernel prefers the more modular structure to holding a number, and re-pins a stored number it moves once the move is explained (VER-62; §8.2.62 BL1, BL2); the stabilised modes under PHY-23's switch read the decrement's drift (NUM-12; BL5). |
| v0.8 | 7 | The library's foundations (§8.2.49 AY1; §8.2.51 BA4; §8.2.53 BC7): the library's error base, results side and registries restructured, with the numbers the shell computed, the results file left to v0.9's tree (RUL-P7.1-1); a solved field's name set in its physics model, with a new version of the case file's format (RUL-7.05-4; RUL-P7.2-1); a pore shape, a charge form and a stage from an installed package (RUL-P7.1-2); the model's open terms, the tolerances argued, the exports (FR-28) and the speed-up (AY3, AY6); a verification ledger (FR-45) and a mesh-error estimate (FR-46) (BC9); unequal reservoirs with the reversal potential, a switch away from the validated default (FR-48; BC21); Python 3.12 the minimum, with every dependency updated, a stored number that an update moves recorded again within 10⁻³ of its pin (BC22; RUL-P7.1-9; RUL-7.01-4); one comparison with the published results, recorded at the close and gating nothing (BC8). It changes no number a user sees but those a dependency update moves, each within 10⁻³ (VER-62), those the equations package re-pins, those a new continuation path re-pins on a full pass of its trial (BC24), and the values a map, a cut or a probe reads between a field's nodes, which become the solved field's own (REV-270; §8.2.50 AZ2). A project of v0.7 or earlier opens without its runs: a run record of v0.7 or earlier is refused, not converted, and its study is run again (§8.2.6 F4; §8.2.50 AZ5). |
| v0.9 | 8 | The workbench rebuilt on its foundations, after a trial of its kit (BC13), with the packages Phase 5's early close moved: the tree of results (FR-32) with the project's results file (§5.3.5; RUL-P7.1-1), the structure's layers, the performance package, the polish pass and the guided route (FR-36), and the full guide; the physics composer's tool over the kernel (FR-40); and a library of models with the project tree by study and its map (FR-50) (§8.2.47 AW1; §8.2.49 AY1; REV-272; §8.2.53 BC6, BC7; RUL-P8.6-2). |
| v0.10 | 15 | The agent interface, in the side lane (RUL-p1150-4, RUL-p1150-8): a command-line skill and `nanopnp[mcp]` over `nanopnp.api`, which edit a project as the console does and start a solve only on confirmation and within a budget (FR-56); commands on a project folder, which the skill uses (IF-02; RUL-P15.1-1); with each run a summary of how far to trust it, and a notebook of chosen runs (RUL-P15.1-2); an assistant inside the workbench, off until enabled for a project (FR-57); nothing reaches another host unasked (CON-15) (RUL-p1150-16). |
| v0.11 | 12 | The published model validated, built first (RUL-p1150-3): V&V suite in CI, the published current–voltage relationships and in-pore averages compared within registered tolerances, with each accepted miss on record (VAL-16, VAL-17; RUL-12.03-5), the measured currents compared point by point, which sets the validated range (§7.5; RUL-P12.1-7), each run classed against it (FR-49; §8.2.53 BC19), PlyAB compared as a second pore, gating nothing (RUL-P12.1-4), the water's false flow at rest fixed (REV-0.1127-3; RUL-p1150-13), documentation, tutorials, on PyPI and DOI-archived (§8.2.51 BA5; RUL-P12.1-5). The first of two validations: it gates ePNP-NS as published. |
| v0.12 | 16 | Figures and explainers, in the side lane (RUL-p1150-9): the explainers' five later views (RUL-0.1127-7), every aspect of a plot settable, a fuller export of figures with the 3D revolution, and a project's own sweep published as a page (FR-58). |
| v0.13 | 13 | The electrolyte, the pH and the reactions (RUL-p1150-2, RUL-p1150-11, RUL-p1150-12): any number of species with each reservoir's composition (FR-53); a model whose fluxes and forces derive from one free energy, and the friction between the ions, beside ePNP-NS, which stays the validated default (FR-54); the reactions a case declares, fixed sites among their species (FR-51); the pore's charge regulated by the local pH, a switch away from the validated default (FR-52), on fractional protonation (FR-43), with the sensitivity to each atomic charge (FR-47); one comparison with the measured ClyA currents, recorded at the close and gating nothing (RUL-p1150-15). It takes charge regulation and multi-species electrolytes out of the backlog. |
| v0.14 | 11 | The analyte forces (FR-21, FR-22): a rigid body of revolution on the pore's axis and the forces on it, with the ionic current at each position, library first, the analyte's groups regulated by the local pH as the pore's are (§8.2.51 BA5; §8.2.53 BC18; RUL-p1150-12). |
| v0.15 | 14 | Sensing: an analyte's trajectories from the forces and currents a series of steady solves tabulates, with trends and a band on every dwell time (FR-55). It lifts N3 for a sensing trajectory alone (RUL-p1150-5). |
| v0.16 | 9 | The structural mutator (FR-41), library first, with the structure pipeline's loose ends (§8.2.17 S4; §8.2.49 AY6; RUL-p1150-7). |
| v0.17 | 10 | The 2D sketcher of the (r, z) domain (FR-42), library first (§8.2.17 S5); whether registered parametric shapes come before it or in its place is ruled at its round (§8.2.53 BC14); a pore that no structure defines, with a wall charge that varies along the wall (FR-59; RUL-p1150-20). |
| v0.18 | 17 | The last validation, and v1.0's release candidate (RUL-p1150-6, RUL-p1150-21): the models, reactions and regulated charge of v0.13 measured against every dataset that exists by then, each class of FR-49 set from what was measured, and what has no data recorded as unmeasured; the conversion of the case file, the run record and the project folder; installers for the three platforms (FR-60). |
| v1.0 | — | Stable release, taken by a release package after Phase 17's close and by no phase's close (RUL-p1150-21): the stability promise of IF-01 over the Python API of its NOTE on the public surface, the case file, the run record and the project folder (§5.3.5), each converted and never refused from v1.0 (§8.2.53 BC20; RUL-p1150-17). The extension interface (§5.5) and the workbench's plugin interface stay at version 0 and are outside the promise. Its gate (OPN-08; RUL-p1150-6): v0.18 released; QR-10 observed on it (§8.2.47 AW2) and the trial's findings fixed or ruled by the author; Tiers 1 and 2 green on the three platforms; the three conversions in place with their tests; every run of a model that validation did not measure classed by FR-49 and recorded as unmeasured, and each term with no analytic case marked unverified (FR-45); and no review item that Phases 9 to 17 raised left open without the author's ruling. It waits for no data. The JOSS paper is submitted with it (QR-15; RUL-P12.1-5). |
| post-1.0 | — | Backlog, in the author's order of 28 December 2026 and with no phase, release or estimate until the project round after v1.0 (RUL-p1150-10, which amends the order of §8.2.53 BC12): reverse design, a search over a model's exposed values against an objective, with a parametric pore shape and charge, the one-dimensional pre-filter and the adjoint gradient, and the mutagenesis funnel over FR-47's map; then the companion packages, installed beside nanopnp, for fitting corrections from molecular simulation, relaxing variants, charges from quantum chemistry and the ranking of generated pores, which lift N2 and N6 when they are planned; then 3D in production, beyond the benchmarks of CON-01's NOTE (N4), with asymmetric and mixed-chain pores and off-axis and flexible analytes (N5). Unordered after these: the full matrix of transport coefficients for a mixture of several abundant salts; several buffers at once; calcium beyond mean-field theory; the closures a confined simulation would have to vet first; a transient field solution and a current trace computed from one (N3); solved fields on a 3D lattice for another simulation to read; property models driven by each ion's own concentration rather than the mean (CON-05); boundary-layer meshes (FR-11) and goal-oriented adaptivity (FR-29); in-application tutorials. |

A requirement's release in §3 is a release of the table above, or "a later phase", which takes a number when a
round places it (§8.2.48 AX1; §8.2.49 AY2; §8.2.51 BA9).

NOTE (Versioning; §8.2.4 D1; §8.2.67 BQ4): the
releases above are git tags `vX.Y.Z` on the commit that merges a phase's close (§8.1). Up to v0.7 one
minor version is one phase: `v0.1.0` for Phase 0, `v0.2.0` for Phase 1, `v0.3.0` for
Phase 2, `v0.4.0` for Phase 3, `v0.5.0` for Phase 4, `v0.6.0` for Phase 5 and `v0.7.0` for Phase 6
(§8.2.5 E2, §8.2.6 F1 and F2; §8.2.49 AY1, AY2; §8.2.51 BA5; §8.2.53 BC7). From then a version counts
releases in the order they merge, since up to three phases are built side by side: a phase's close
takes the next minor version, whichever phase it is, so the versions from v0.8 in the table above are
the order the plan expects, and a requirement's release in §3 is its phase's, whatever number that
release takes. From v0.10 the table's order is the two lanes' of §8.1's NOTE on the order, each phase
at Phase 8's rate; a side lane's phase that closes earlier or later than expected moves the later
numbers by one (RUL-p1150-4). v1.0 alone is no phase's close: a release package after Phase 17's
close takes it (RUL-p1150-21). Each merged work package is tagged `vX.Y.Z-alpha.N` on its last commit on `main` by
the repository itself, where N counts the merged packages of the open series in merge order; a phase's
close takes its release tag alone (§8.4.1; §8.2.67 BQ11). The tag names are SemVer, and PEP 440 reads them as
`X.Y.ZaN` (`0.2.0a10`). The package version is derived from the tag (hatch-vcs), so a commit between
tags installs as a development version naming that commit, and the provenance manifest's recorded
`nanopnp` version identifies the code that produced a result (FR-25). An sdist carries it in `PKG-INFO`.
GitHub's "Source code" download holds no git history, so `git archive` writes the commit's `git describe`
into `.git_archival.txt`, from which a build of the download takes the same version (RUL-p1132-3). The version enters no artefact
key: the environment is recorded beside an artefact, never hashed into it (§5.3.2). `CHANGELOG.md`
records every tag, its sections folded from the changes' notes at a phase's close; a milestone tag
publishes a GitHub Release with its section as the notes, and a work-package tag a pre-release whose
notes are the changes' notes added since the tag before it. A tag name is never moved to another commit
once published and never reused for another release. A manifest that records a version from before the renumbering of 30 September 2026 is
decoded in `CHANGELOG.md`'s head; `v0.9.0-alpha.1` to `v0.9.0-alpha.9` were Phase 2's names then and are Phase 8's
now, told apart by the manifest's `created_at` (§8.2.49 AY2). A milestone tag's
release workflow enforces that `CITATION.cff` names its version only for the highest milestone
tag, the release that *Cite this repository* shows; an older milestone's citation metadata is
fixed in its commit and a re-release cannot change it. Before v1.0 each version nanopnp declares of its own,
a schema's identifier (§5.3.1's NOTE on the case schema; §8.2.7 G6), the extension interface's (§5.5) and the
workbench's plugin interface's (ADR-004's NOTE on the front end rebuilt) among
them, is 0 or 0.x, and a change moves as few numbers as it can, even one that breaks compatibility: a pre-release
promises none (RUL-7.07-3). An identifier of another project's format, such as a pinned dependency's, keeps its
own number. A revision counter that moves a stage's key, such as `SOLVE_ALGORITHM_REVISION` (§5.3.2), is no
version: it SHALL still move with its change. A stage of one's own's schema, written at `v1` before the rule, is
`nanopnp/stage/<name>/v0.8` from WP7.07 (§5.5). A label that only a content hash reads, which no user reads or
writes, is no version either and keeps its number, since moving it moves every stored key it covers: the hash's
prefix `nanopnp/hash/v1` and the charge stage's three algorithm tags stay at `v1` (RUL-7.07-4).

---
