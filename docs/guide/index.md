# User guide

This guide explains how `nanopnp` works and how to use it day to day—from writing case files and
preparing protein structures to running sweeps on a cluster, scripting in Python, or using the
browser workbench.

For the exact mathematical formulation and literature derivations, see
[The model](../model/index.md). The guide focuses on practical usage; where an equation helps you
interpret an output or choose a parameter, it is shown with a link to its normative section in the
specification.

## Core workflow

<div class="grid cards" markdown>

-   :material-sitemap-outline:{ .lg .middle } **[Concepts](concepts.md)**

    ---

    Cases, pipeline stages, content-hashed artefacts, the store, and provenance manifests.

-   :material-file-code-outline:{ .lg .middle } **[Case files](case-files.md)**

    ---

    Structure of `nanopnp/case/v0.10` YAML files, sections, model composition, and dotted paths.

-   :material-play-box-outline:{ .lg .middle } **[Running and exit codes](running.md)**

    ---

    Using `run`, `stage`, `inspect`, `reproduce`, logging options, and CLI exit codes.

-   :material-chart-line:{ .lg .middle } **[Outputs and quantities](outputs.md)**

    ---

    Reported quantities, sign conventions, dual current extraction, field exports, and figures.

-   :material-fingerprint:{ .lg .middle } **[Provenance and deviations](provenance.md)**

    ---

    Manifest sections and how deviations from the validated model are tracked and verified.

-   :material-robot-outline:{ .lg .middle } **[AI assistants](assistants.md)**

    ---

    Letting an assistant such as Claude Code or Codex read and change a project, and the record of
    what it did.

</div>

## Structures, meshes and fields

<div class="grid cards" markdown>

-   :material-molecule:{ .lg .middle } **[Structures and trajectories](structures.md)**

    ---

    Loading PDB/mmCIF files and MD trajectories, selecting chains, aligning the pore axis, and
    preparation.

-   :material-vector-polygon:{ .lg .middle } **[From a structure to a mesh](geometry.md)**

    ---

    Density smearing, symmetry reduction, contour extraction, membrane registration, and mesh
    export.

-   :material-flash-outline:{ .lg .middle } **[From a structure to a charge](charge.md)**

    ---

    Protonation with PDB2PQR/PROPKA, fixed-charge deposition, conservation checks, and custom PQR
    files.

-   :material-grid:{ .lg .middle } **[Meshes](meshes.md)**

    ---

    Supplying external meshes, region and boundary naming, quality checks, and built-in meshers.

-   :material-gradient-horizontal:{ .lg .middle } **[Charge and permittivity fields](fields.md)**

    ---

    Supplying external charge and dielectric fields and verifying charge conservation.

</div>

## Solving and scaling

<div class="grid cards" markdown>

-   :material-tune:{ .lg .middle } **[Stabilisation modes](stabilisation.md)**

    ---

    Choosing between `none`, `supg`, and `willems2020`, and why unstabilised is the default.

-   :material-server-network:{ .lg .middle } **[Sweeps and HPC](sweeps.md)**

    ---

    Defining parameter sweeps, warm-start waves, SLURM job arrays, and current rectification.

</div>

## Python and extensibility

<div class="grid cards" markdown>

-   :material-language-python:{ .lg .middle } **[The Python interface](python.md)**

    ---

    Working with `Case`, `Session`, results, plots, sweeps, and custom stage execution.

-   :material-notebook-outline:{ .lg .middle } **[Notebooks](notebooks.md)**

    ---

    Running and editing the six interactive marimo notebooks, and notebooks written by the
    workbench.

-   :material-puzzle-outline:{ .lg .middle } **[Extensions](extensions.md)**

    ---

    Packaging custom physics terms, pore shapes, charge forms, and stages via entry points.

-   :material-toy-brick-plus-outline:{ .lg .middle } **[Plugins](plugins.md)**

    ---

    Building and packaging custom suites, tools, and commands for the browser workbench.

-   :material-api:{ .lg .middle } **[Plugin API and scenes](plugins-api.md)**

    ---

    Front-end workbench API, declarative property forms, suite trees, and shared scientific views.

</div>

## The workbench

<div class="grid cards" markdown>

-   :material-monitor-dashboard:{ .lg .middle } **[Workbench overview](workbench.md)**

    ---

    Self-test, launching, remote SSH forwarding, workspace layout, projects, settings, and undo.

-   :material-compass-outline:{ .lg .middle } **[The step-by-step guide](workbench/route.md)**

    ---

    Going from a structure to a conductance in the workbench, one step at a time.

-   :material-view-grid-outline:{ .lg .middle } **The seven suites**

    ---

    [Library](workbench/library.md) · [Molecular](workbench/molecular.md) ·
    [Meso](workbench/meso.md) · [Continuum](workbench/continuum.md) ·
    [Physics](workbench/physics.md) · [Study](workbench/study.md) ·
    [Analysis](workbench/analysis.md)

-   :material-console-line:{ .lg .middle } **[Python beside the workbench](workbench/python.md)**

    ---

    Carrying on from any workbench view in a script, a marimo notebook, or the embedded console.

</div>
