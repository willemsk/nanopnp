# User guide

This guide explains how `nanopnp` works and how to use it day to day—from writing case files and
preparing protein structures to running sweeps on a cluster, scripting in Python, or using the
browser workbench.

For the exact mathematical formulation and literature derivations, see
[The model](../model/index.md). The guide focuses on practical usage. Where an equation helps you
read an output or set a parameter, it is shown with a link to the part of the specification it comes
from.

| Page | What you'll learn |
|---|---|
| [Concepts](concepts.md) | Cases, pipeline stages, content-hashed artefacts, the store, and provenance manifests |
| [Case files](case-files.md) | Structure of `nanopnp/case/v0.8` YAML files, sections, and dotted field paths |
| [Meshes](meshes.md) | Supplying external meshes, region/boundary naming, quality gates, and built-in meshers |
| [Structures and trajectories](structures.md) | Loading PDB/mmCIF files and MD trajectories, selecting chains, aligning the pore axis, and preparation |
| [From a structure to a mesh](geometry.md) | Density smearing, symmetry reduction, contour extraction, membrane registration, and mesh export |
| [From a structure to a charge](charge.md) | Protonation with PDB2PQR/PROPKA, fixed-charge deposition, conservation checks, and custom PQR files |
| [Charge and permittivity fields](fields.md) | Supplying external charge and dielectric fields and verifying charge conservation |
| [Running and exit codes](running.md) | Using `run`, `stage`, `inspect`, `reproduce`, logging options, and CLI exit codes |
| [Sweeps and HPC](sweeps.md) | Defining parameter sweeps, warm-start waves, SLURM job arrays, and current rectification |
| [Outputs and quantities](outputs.md) | Reported quantities, sign conventions, dual current extraction, field exports, and figures |
| [Provenance and deviations](provenance.md) | Manifest sections and how deviations from the validated model are tracked |
| [Stabilisation modes](stabilisation.md) | Choosing between `none`, `supg`, and `reference`, and why unstabilised is the default |
| [The Python interface](python.md) | Working with `Case`, `Session`, results, plots, sweeps, and custom stage execution |
| [Extensions](extensions.md) | Packaging custom physics terms, pore shapes, charge forms, and stages via entry points |
| [Plugins](plugins.md) | Adding custom views and commands to the browser workbench |
| [Notebooks](notebooks.md) | Running and editing the six interactive marimo notebooks, and the notebooks the workbench writes |
| [The workbench](workbench.md) | Installing, launching, and remote SSH forwarding; the window, the project, the settings, and undo |
| [The guided route](workbench/route.md) | Going from a structure to a conductance in the workbench, one step at a time |
| Its suites: [Library](workbench/library.md), [Molecular](workbench/molecular.md), [Meso](workbench/meso.md), [Continuum](workbench/continuum.md), [Physics](workbench/physics.md), [Study](workbench/study.md), [Analysis](workbench/analysis.md) | What each suite of the workbench does, and how to use its tools |
| [Python beside the workbench](workbench/python.md) | Carrying on from a view in a script, a marimo notebook, or the console |
