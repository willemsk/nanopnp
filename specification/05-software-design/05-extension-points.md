---
type: Specification
title: "5.5 Extension points"
description: "Specifies the three levels of pluggability, the registries for discretisation backends, and how each extension is added by one registration."
---

### 5.5 Extension points

Pluggability has three levels, matching the kinds of change users make (QR-14; ADR-005). Below them, the
backends of the discretisation are registries as well (§8.2.8 H7): a mesher (`numerics.mesh.backend`,
`mesh/meshers.py`), a linear solver (`numerics.linear.solver`, `numerics/linear.py`) and a
stabilisation mode (`numerics.stabilisation`, `physics/stabilisation.py`) are each added by one
registration, and each key is a string checked against its registry when a case is loaded, as
`physics.model` is. Registering the Gmsh mesher imports nothing (CON-10), and `sparsecholesky`
cannot be registered (NUM-21). An installed package registers through one registrar, below; the
registering functions stay internal (REV-67; §8.2.62 BL8). The outputs a case may select (`outputs:`, `post/outputs.py`) and the steric models
(`electrolyte.corrections.steric.model`, `physics/steric.py`) are registries of the same kind, each added by one
registration and checked against its registry when a case is loaded (MOD-09; §8.2.18 T4); an output states what it needs of a
model's declaration, and a model provides every output whose need it meets (§5.4.3; §8.2.32 AH1). An output that
extracts states the keys it writes in the run's record, and stage 11 SHALL refuse a key it writes beyond them, naming
the output: resolution reserves their symbols from `physics.names` (§5.3.1's NOTE on it; RUL-7.07-2). A pore shape (`geometry.pore.shape`, `geometry/shapes.py`) and a charge form
(`inputs.charge.form.name`, `charge/fields.py`) are registries of the same kind (RUL-7.08-1, RUL-7.08-3). A pipeline stage is extended through one call on a `Session`, below, or by an installed package;
`core.stages.STAGES.register` and `StageDescription` are internal (§8.2.23 Y10). A physics model's
registry, unlike it, serves the whole process: a case names its model and is checked when it is
loaded, before any `Session` exists (§8.2.23 Y9).

NOTE (the steric model; PHY-05; PHY-22): a steric model is a form `(variables, coefficients, species) -> β̃_i`
registered by name. `borukhov` is PHY-05 and the validated default; `none` sets `β_i = 0` and is the off value, offered beside
the registry as a correction's `none` is, and it cannot be registered. Any other registered name is a deviation from the
validated model (FR-25): it is listed among the model's deviations, and its name enters the solve key as
`electrolyte.steric_model`, so a second form never shares a key with `borukhov`. The keys of `borukhov` and of `none` are
those of a release that had no registry, and the case schema's identifier is unchanged.

NOTE (FR-27, a stage of one's own; QR-14; §8.2.23 Y10, UT-10): a stage of one's own is a Python
function registered on a `Session` by `session.register_stage(function, *, name=None)`, its name
the function's own unless given. Each parameter of the function names a stage the Session walks
before it, `case` included, and receives that stage's artefact; the function returns a summary, a mapping the
canonical encoding of §5.3.2 accepts. The call builds and registers the stage: the Session walks it after
every built-in stage and every stage registered on it before, takes no workspace and no store, is checked for cancellation
before the function runs, and emits an artefact of schema `nanopnp/stage/<name>/v0.8` (RUL-7.07-4) whose summary
is what the function returned. Its key is the hashes of the artefacts it reads and a digest of the
function's code object (its bytecode, constants and names, nested code included), so an edited
function misses the cache rather than serving its old result, and registering a function again
on that Session under its name replaces the earlier one; another Session never sees it. What the function reads besides its parameters, a global,
a closure or a file, is not keyed. A name that is a built-in stage's, or not of the form
`[a-z][a-z0-9_-]*`, a parameter naming no registered stage, a keyword-only or variadic parameter,
and a return value that is not such a mapping are each refused naming it.

NOTE (the rebuild forecast, FR-39, FR-27, VER-64; WP5.07; §8.2.31 AG5): a stage MAY provide
`forecast_parameters(inputs) -> Mapping`, the protocol `core.stages.Forecastable`, for the sweep's forecast
(§5.3.4). A stage's key that reads an upstream payload the forecast has not built raises
`core.stages.NotBuilt`. The stage is then identified by a hash of its name and its
`forecast_parameters`, which SHALL include the hash of each upstream artefact the key reads and
nothing of the case the key does not read (the mesh returns its region's hash and its sizing, so a
bias does not move it). A stage without `forecast_parameters` is identified by the case's hash and its
declared inputs' identities, so any change of the case moves it. The forecast never calls `run`.
The method is optional, adds nothing to the key, and a stage of one's own needs none.

NOTE (optional members, FR-27, VER-64; WP5.08; §8.2.18 T2): the optional members of a stage are the
runtime-checkable protocols of `core.stages`, and the walk tests each by `isinstance`, never by
`hasattr`: `ContributesDeviations` (`deviations(inputs)`, which a stage defines to add to the run's
deviations list), `RecordsManifest` (`manifest_record(inputs)`, which a stage defines to state the fields it
records in the manifest's groups, §5.3.3; RUL-p759-1), `SolveReporting` (`with_solve_hook(hook)`) and `Forecastable`
(`forecast_parameters(inputs)`).
A member a stage defines SHALL have its protocol's signature, which VER-64 reads from the syntax tree,
so a stage whose `deviations` takes no `inputs` is found by the test and not skipped by the walk.

| Level | Unit of extension | Requires | Obtained free |
|---|---|---|---|
| 1, correction models | A versioned data file naming a registered model and its coefficients | No code | Recording of the model version on every result; correction-by-correction switching as a configuration sweep |
| 2, terms | One registered term of the kernel (§5.4.4), alone through the door `term` or in a model through `variant`; a term outside electrolyte transport brings its own tests (N1) | One function, which names no backend (§5.4.1) | Every reader of the term: the weak form, the stabilisation, the indicator current, the forces, the displayed equations and the manifest |
| 3, physics models | A registered list of terms with a field set, a boundary vocabulary and a strategy (§5.4.3) | One file | Meshing, geometry, charge assembly, continuation, QoI extraction, sweeps, provenance and the GUI |

NOTE (an installed package; FR-40; §8.2.53 BC5; §8.2.62 BL8; RUL-6.17-1 to RUL-6.17-3; RUL-P7.1-2; RUL-7.08-1 to
RUL-7.08-3): an installed package declares its terms, corrections, shapes, charge forms, stages, solvers or
workbench plugins through
one entry point in the group `nanopnp.extensions`, which resolves to a function that receives one registrar and
registers through it. An installed package alone
takes the registrar: a script registers nothing, and its door is a stage of its own, above (RUL-6.17-1). The
library reads the group at the first use of any registry, once a process, so the command line, the workbench
and the Python interface find the same set. An extension that fails to import or to register SHALL be
refused, naming its package and version, and never skipped: a run that silently lacks a term is a plausible
wrong answer. The registrar carries the version of the extension interface, an integer over its doors, the
records a door takes and the arguments the library passes to a function handed through one. An extension's
function declares the version it was written for before it registers, and an extension that declares another
version, or none, SHALL be refused the same way, the refusal naming both versions: without it, a door that
keeps its name and changes its meaning gives no error. Before v1.0 the version is 0 and stays 0 through every
change, each break listed in `CHANGELOG.md` with its migration, so between pre-releases the `nanopnp` a package
states in its own dependencies, not its declaration, tells a changed door (§2.7's Versioning NOTE; RUL-7.07-3).
From v1.0 the version rises by one with a change that an extension written for it would not survive, any of
these removed, renamed or changed in meaning; an addition raises nothing, and a package that needs a later door
states the `nanopnp` it needs in its own dependencies (RUL-6.17-3). Each registration is recorded with its package and version, and a run's manifest names every
extension whose registration the run used (FR-25).
A correction model may declare `use_wall`, whether it reads the wall distance, which must equal the case's `wall`
switch for its property; one that declares none is taken to read it, so the walk computes the distance and hands
it over, and the electrolyte's record lists the property under `wall_reading_undeclared`, which keys the solve
apart from one that handed such a model a constant (FR-16, FR-25).
A single term comes through the door `term` (FR-40; RUL-8.18-1): a case adds it to a coupled model by naming it in
`physics.terms` (§5.3.1's NOTE on it), beside the terms of any other package. One name is one term. The door SHALL refuse a
term with no display record, a name already registered, and a name that a registered coupled model gives to another
term; and a variant SHALL be refused an added term whose name the door has given to another term. A variant SHALL also be
refused an added term that its base cannot have in force under any setting, as `pnp`, which never solves the flow, cannot a
force, in a refusal that names the term, the base and the reason; a term that one setting alone keeps out, as a force in a
variant of `pnp-ns` with the flow off, is accepted (RUL-8.18-3). Both SHALL refuse a
term whose display record has another name than the term, because a case and the equations name it by one. A package may
register one term singly and in a variant, in either order. The door asks for no statement of where the term fits,
because its slots tell (§5.4.4).
A workbench plugin comes through the door `workbench_plugin` (ADR-004's NOTE on the front end rebuilt, its
*Plugins*; from WP8.03): the package names the plugin, the folder of its prebuilt front-end files, the version of
the plugin interface it was written for, and the named reads and writes of its Python side. From WP8.23 it may also
give its title and add suites (`<plugin>` or `<plugin>-<noun>`, each in the group `build` or `use`; the group `library`
is the workbench's own and refused to a package, and its suite heads the bar on Ctrl+Alt+0, outside the count that
gives the other suites Ctrl+Alt+1 to 9; WP8.32), kinds of item (`<plugin>:<noun>`, §5.3.5's NOTE on
the project), settings, glossary terms and holders of a tool's unsaved values, each named under the plugin's name,
which the door refuses otherwise (RUL-P8.4-1; RUL-8.23-1). The door reads no
disk; a folder or a module that is missing is found when the workbench lists its plugins, which refuses that
plugin alone. A workbench plugin computes no physical number (QR-13) and enters no run, so no manifest names it:
`nanopnp env` prints its registration, and the workbench lists it.
A pore shape comes through either of two doors of the kind `pore_shape`: the wall's outline, a function returning
the lumen wall as `(r, z)` points in nm from the trans mouth to the cis mouth, around which the library draws and
names the region; or the whole drawing, a function returning the region as one glued, named `netgen.occ` shape,
whose names the library checks and whose `wall` the package chooses. Each declares the names of its numbers
(§5.3.1's NOTE on `geometry.pore`). A charge form is a function of the grid's axes and its parameters, selected
only from the case (§5.3.1's NOTE on `inputs.charge`). A stage an installed package registers keeps the rules of
a stage of one's own, above, but its door: every walk of every session walks it after the pipeline's stages and
before a session's own, which may read it and may not take its name, and the manifest names it while the solve
key does not, so installing one moves no stored solve. Registered with `manifest_group`, one of the groups
Geometry and mesh, Charge, Materials, Solver and Stabilisation, a stage of either door has its artefact's summary
filed in that group of the manifest under `stages` and its name (§5.3.3); another group is refused at its
registration (RUL-p759-2). A reproduction compares each extension the manifest
records with the one loaded: another version or digest is reported with the environment's differences and
refused under `strict_environment`; the hashes of the stages whose keys hold its record, and of the stages that
read one, are then not compared, every other stage's is, and the numbers decide; one not installed is refused,
naming its package and version (QR-08;
REV-6.17-3). Every term, the library's own included, states the analytic
case that verifies it: a `VER-` identifier or, for a package's term, its own test against a closed form or a
manufactured solution. A run's manifest lists each term in force with its case, and one that states none is
marked unverified there and beside the displayed equations, which refuses nothing (FR-45; RUL-6.17-2).

Shipped physics models (PHY-21, FR-18, FR-19).

| Model | Fields | Notes |
|---|---|---|
| `epnp-ns` | φ, c_i, u, p | The validated default |
| `pnp-ns` | φ, c_i, u, p | The same model with corrections off; a configuration, not code |
| `pnp` | φ, c_i | No flow coupling |
| `pb` | φ | Nonlinear Poisson–Boltzmann, equilibrium; a separate model, not the PNP solver at zero bias (PHY-14, PHY-24) |
| `pb-linear` | φ | Debye–Hückel; an initialiser |
| `poisson` | φ | Electrostatics only; the APBS cross-check target |

Since ePNP-NS reduces exactly to PNP-NS at β_i = 0 with all f^c = f^w = 1, the PNP-against-ePNP
comparison and the contribution of each individual correction are configuration sweeps, and are the
project's primary differential-testing instrument (§7.4).

Boundary of the framework (N1; RUL-6.17-4; RUL-P7.1-4): the project ships, documents and validates a
nanopore transport solver with swappable physics models. The kernel and the registrar are neutral to
the physics: a model may be swapped, extended or composed of terms (FR-40), and an installed package
may register terms and models of another physics, which bring their own tests (FR-45). The kernel's
interfaces still name species and an electrolyte, and none is generalised before a second domain
brings its own case (REV-6.17-4 lists them). Deriving new correction
parameterisations from MD is a separate later tool (N6).
