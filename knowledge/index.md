---
okf_version: "0.2"
---

# nanopnp knowledge base

Each entry below explains when to read that directory; `00-orientation/01-files.md` contains the
same map. Every folder's `index.md` lists notes up to the close of the last phase, and the
documentation site appends newer notes automatically from their front matter
(`uv run just listing <folder>`; `SPECIFICATION.md` §8.2.67 BQ9).

* [Orientation](00-orientation/index.md) — Read first for common traps, project conventions, author rulings, open items, and guidance on when to read each note.
* [ePNP-NS — the physics behind §4](01-physics-epnpns/index.md) — Read first for physics work before implementing, testing, or reviewing model behaviour: the concepts behind `SPECIFICATION.md` §4 (which governs), including the weak form, measured Einstein ratio, rationale, and errata. Workflow-only and mechanical tasks do not need to load this directory.
* [Electrokinetics background — double layers, PB, electro-osmosis, selectivity, conductance](02-electrokinetics-background/index.md) — Read for underlying electrokinetics theory: double layers, Poisson–Boltzmann, electro-osmosis, selectivity, and rectification.
* [Nanopore biology and electrophysiology — what the model is a model *of*](03-nanopore-biology/index.md) — Read for domain context: biological nanopores, ClyA, electrophysiology, and the domain glossary.
* [ClyA-AS — geometry, fixed charge, and validation targets](04-clya-geometry-and-charge/index.md) — Read before modifying the structure, geometry, mesh, or charge stages, or working on a ClyA-AS validation target.
* [Analyte bodies and forces: the thesis's trapping work, the PlyAB force reference, and the tests](05-analyte-and-forces/index.md) — Read before working on analyte bodies or forces: thesis trapping work, the 2022 PlyAB continuum force reference, and corresponding tests.
* [Numerics — FEM formulation, solvers, and quantities of interest](06-numerics-fem/index.md) — Read before changing assembly, solvers, or quantities of interest: weak forms, continuation, QoI extraction, and NGSolve traps.
* [Software stack — libraries, versions, licences, gotchas](07-software-stack/index.md) — Read before adding or changing a dependency: library quirks, licences, and the rationale behind accepted and rejected packages.
* [Validation and verification — the benchmark ladder](08-validation-benchmarks/index.md) — Read when writing verification tests or diagnosing a validation discrepancy.
* [COMSOL reference settings — the published model report](09-comsol-reference-settings/index.md) — Read before assuming our discretisation matches the reference: original COMSOL 5.4 mesh, solver, and stabilisation settings. **COMSOL ran with stabilisation ON** in both transport and flow.
