# The Python interface

The Python API lets you construct cases, run simulations, inspect artefacts, plot figures, run
sweeps, and define custom post-processing expressions using the exact same artefact store and
provenance manifests as the CLI.

All core names shown below are exported directly from `nanopnp` and documented in the
[API reference](../_generated/reference/api.md). For an executable end-to-end script, see
[example 04](../_generated/examples/04-python-api.md).

The examples below assume your working directory contains a copy of
`examples/01-quickstart/quickstart.case.yaml`.

## Creating and editing a `Case`

A `Case` is an immutable, schema-validated simulation configuration. Load one from a file or YAML
string, build an idealised cylindrical pore, or start from a protein structure:

```python
from nanopnp import Case

case = Case.load("quickstart.case.yaml")
same = Case.loads(open("quickstart.case.yaml").read(), base=".")
small = Case.cylinder(concentration_M=0.1, bias_V=0.05, pore_radius_nm=2.0)
```

For a protein pore (from a local structure file or a shipped structure name), use
`Case.from_structure("2wcd-a-18-26.pdb", point_group="C12", concentration_M=0.1, bias_V=0.05)`.
If the structure is not yet aligned along `z`, pass `orient={...}` with the keyword arguments of
`orient_pore` ([Structures and trajectories](structures.md)).

Inspect fields by attribute (`case.electrolyte`) or dotted path
(`case["boundary_conditions.bias_V"]`). Because cases are immutable, use `with_()` to create a
validated modified copy—passing either leaf names as keyword arguments or dotted paths in a dict:

```python
higher = case.with_(bias_V=0.1)
saltier = case.with_({"electrolyte.concentration_M": 0.2})
no_diffusivity = case.with_({"electrolyte.corrections.diffusivity.model": "none"})
```

Disabling a correction is automatically recorded in the manifest as a deviation from the validated
ePNP-NS run ([Provenance and deviations](provenance.md)). Relative file paths inside a loaded case
(including any paths added via `with_()`) resolve against the original case file's directory. Call
`case.dumps()` to serialise any case back to YAML.

## Running a case with `Session`

A `Session` runs cases against a content-addressed artefact store (defaulting to the store reported
by `nanopnp env` if no path is given):

```python
from nanopnp import Session

session = Session("store")
result = session.run(case)
```

Re-running the same case against the same store serves every stage instantaneously from cache.

`session.run()` accepts optional workflow and progress hooks (none of which affect the physics):

| Option | Behaviour |
|---|---|
| `upto="mesh"` | Stop after the named stage (running only its upstream dependencies) |
| `only=True` | Reuse all upstream stages from the store; raise an error if any is missing |
| `progress=fn` | Call `fn(fraction, message)` with monotonically increasing progress in `[0, 1]` |
| `cancel=flag` | Abort cleanly at the next checkpoint when `flag.cancelled()` becomes `True` (writes no run directory) |
| `on_stage`, `on_solve`, `on_artefact` | Read-only event callbacks for stage lifecycle, Newton/continuation steps, and cache hits |

For example, running with progress reporting and thread-safe cancellation via `CancelFlag`:

```python
from nanopnp import CancelFlag

flag = CancelFlag()
result = session.run(
    case,
    progress=lambda fraction, message: print(f"{fraction:4.0%} {message}"),
    cancel=flag,
    on_stage=lambda name, index, total: print(f"stage {index + 1} of {total}: {name}"),
    on_artefact=lambda name, schema, hash, cached: print(name, hash[:8], cached),
)
```

`on_solve` accepts an observer implementing `rung`, `step`, and `rung_solved`. To inspect the
pipeline structure without importing or running any solver, read `session.stages`.

To prepare the inputs for a single stage and inspect its cache key without writing a run directory:

```python
from nanopnp.core.stages import create

inputs = session.inputs(case, "solve")
solve = create("solve")
print(solve.key(inputs).hash)
```

## Handling errors

All expected rejections—invalid case values, missing files, failed numerical gates, solver
non-convergence, and user cancellation—raise subclasses of `NanopnpError` rather than generic
built-in exceptions:

```python
from nanopnp import NanopnpError

try:
    result = session.run(case)
except NanopnpError as error:
    print(error.exit_code, error.case_paths, error.file, error.message)
```

- `error.exit_code` matches the CLI exit code ([Running and exit codes](running.md)).
- `error.case_paths` lists the offending dotted case-file field paths (if any), with the primary
  field to fix first.
- `error.file` identifies the relevant input file (or `<string>` for in-memory cases).

Specific exception classes (`InvalidValueError`, `UnknownNameError`, `MissingFileError`,
`ComputedValueError`, and more) live in `nanopnp.core.errors` and are listed in the
[exit-code reference](../_generated/reference/exit-codes.md).

## Reading results

`RunResult` gives direct access to the run directory, computed quantities, stage artefacts,
exported files, and provenance manifest:

```python
print(result.directory)
print(result.current_nA, result.conductance_nS)
print(result.quantities["transport_number"])
print(result.manifest.case_hash[:12])
print(result.files)
```

- `result.quantities` holds all extracted quantities in SI units (the same mapping shown by
  `nanopnp inspect`).
- `result.current_nA` and `result.conductance_nS` provide convenient nanoampere and nanosiemens
  shorthands (returning `None` if `current` was not requested, or raising `UnknownNameError` if the
  run stopped before stage 11 via `upto=`).
- `result.artefacts["mesh"]` accesses individual stage artefacts, `result.stages` lists stage
  execution records (name, hash, cache hit, duration), `result.files` lists exported file paths,
  and `result.manifest` exposes the full provenance record.

## Plotting figures {#draw-its-figures}

With the `plot` extra installed (`nanopnp[plot]`), render any stage's figure or inspect 2D fields
and cutlines directly in Matplotlib:

```python
figure = result.figure("mesh")
figure.savefig("mesh.png")
```

Call `result.field_choices()` to see the available field names, then plot 2D maps or 1D cutlines:

```python
axes = result.plot_field("potential", zoom_nm="lumen")
axes.figure.savefig("potential.png")

axes = result.plot_cutline("potential", along="z", at_nm=0.0)
axes.figure.savefig("cutline.png")
```

In `plot_field()`, pass `zoom_nm="lumen"` to focus on the pore interior, a `(r_max, z_half)` tuple
in nanometres for a custom window, or `relative=True` to plot concentrations normalised to bulk on
a logarithmic scale. Both plotting methods return Matplotlib `Axes` and accept an `ax=` parameter
for multi-panel layouts. See [Figures](outputs.md#figures) for the equivalent CLI command.

## Running sweeps

`session.sweep()` plans, executes, and collects a 1D parameter sweep using the same wave-based
warm-starting and multi-process workers as `nanopnp sweep`:

```python
swept = session.sweep(case, axis="bias_V", values=[0.05, 0.1, 0.15])
print(len(swept.rows), swept.rows[1]["quantities"]["current_A"])
swept.plot_iv().figure.savefig("iv.png")
```

Pass `origin=` to pick the starting index in `values` and `workers=` to parallelise independent
wave points across processes (each pinned to one BLAS thread; see [Sweeps and HPC](sweeps.md)).
Each row in `swept.rows` records its parameter assignments, status, exit class, quantities, and run
directory. For bias sweeps, `swept.plot_iv()` plots ionic current, conductance, and rectification.

`session.sweep()` and `session.mesh_error()` also accept `progress=` and `cancel=`, as
`session.run()` does. A cancelled sweep raises `Cancelled` and keeps the points that finished in its
dataset.

## Registering a custom stage

You can append custom Python post-processing stages to a `Session`. Parameter names declare which
upstream artefacts your function receives, and the returned dictionary becomes the stage's cached
summary:

```python
from nanopnp import Artefact


def pore_current(qoi: Artefact) -> dict[str, float]:
    return {"current_pA": 1e12 * qoi.summary["current_A"]}


session.register_stage(pore_current)
again = session.run(case)
print(again.artefacts["pore_current"].summary)
```

Custom stages are cached by the hashes of their input artefacts plus the function's bytecode, so
editing the function triggers recomputation while unchanged calls hit the store. (External files or
globals read inside the function are not tracked in the key.) Custom stages belong only to the
session that registered them and cannot be used with multi-process sweeps (`workers > 1`).

Pass `manifest_group="solver"` (or another manifest section name; see [Extensions](extensions.md))
to include the custom stage's summary in `manifest.json`.

## Reopening and inspecting previous runs

Reload any completed run from disk into a `RunResult` (provided its artefacts are still in the
session's store):

```python
reopened = session.open(result.directory)
print(reopened.current_nA == result.current_nA)
```

Two lightweight helpers inspect cases or runs without solving anything:

```python
# Validate the case and input files (pass files=False to skip file I/O)
checked = session.check(case)
print(checked.stages)

# Read the manifest and stage record without opening the store
print([stage.name for stage in session.read(result.directory).stages])
```

### Trust summary and comparison of runs

`trust_summary()` gathers what a run's files record on how far to trust it: the same seven entries
as the command line's [trust summary](running.md#trust-summary). `compare_runs()` compares two runs:

```python
from nanopnp import RunData, compare_runs, trust_summary

run = RunData.open(result.directory)
for entry in trust_summary(run).entries:
    print(entry.name, entry.measured, entry.words)

other = RunData.open(swept.rows[1]["directory"])
compared = compare_runs(run, other)
print(compared.case)
for row in compared.quantities:
    print(row.key, row.first, row.second, row.share)
```

- `entry.values` holds the recorded values unchanged, and `entry.source` names the file and the path
  that they come from. Both are `None` where the run recorded nothing.
- `compared.case` lists each path at which the two cases differ, `compared.deviations` each run's
  switches away from the validated defaults, and `compared.quantities` one row per quantity.
  `row.share` is the difference relative to the first run.

## Custom field expressions (`RunData`)

To evaluate unit-checked algebraic formulas across a solved run's 2D spatial fields, use `RunData`
(currently imported from `nanopnp.api.results` while the results API settles):

```python
import numpy as np

from nanopnp.api.results import RunData
from nanopnp.io.variables import Variable

run = RunData.open(result.directory)
fields = run.fields(write=True)
definitions = run.definitions(
    {
        "L": Variable(value=1.0, unit="nm"),
        "scaled": Variable(expression="phi*r/L", unit="mV"),
        "axial_Na": Variable(expression="j_Na_z", unit="A/m^2"),
    }
)
located = fields.locate(np.linspace(0.0, 2.0, 50), np.zeros(50))
print(definitions.at("scaled", located))
print(definitions.at("speed", located))
print(definitions.hidden)
```

`run.fields()` reads `<run>/fields.npz` and returns `None` if the file has not been written yet or
was generated from a different solve; pass `write=True` to build it from the store first.
`definitions.at(name, located)` then evaluates any defined quantity at the located `(r, z)` points
in its declared units.

Inside expressions:

- Scalar fields and run quantities drop their unit suffixes (`phi`, `p`, `c_Na`, `c_Cl`, `bias`,
  `current`); vector fields use `_r` and `_z` (`u_r`, `u_z`, `j_Na_r`, `j_Na_z`); coordinates are
  `r` and `z` (in nm).
- Built-in constants and derived fields are always available: `F` (Faraday constant), `speed` (flow
  velocity magnitude), `space_charge` (`F Σ zᵢ cᵢ` in C/m³), and per-species current-density
  magnitudes (`j_Na` in A/m²). Call `definitions.description(name)` for a short explanation of any
  built-in name.
- Study variables are available under their own names unless shadowed by a field or definition
  (shadowed variables are listed in `definitions.hidden`).
- If a model defines custom field names via `physics.names`
  ([Case files](case-files.md#the-names-of-the-solved-fields)), `run.definitions()` uses them
  automatically; pass `names=other.names()` to evaluate a single formula consistently across runs
  with different naming tables.

Dimensional consistency, cycles, and unknown names are checked up front (raising
`DefinitionError`), while points outside a field's domain (such as ion concentrations inside the
membrane) evaluate cleanly to `NaN`.

### Species current density {#a-species-current-density}

The vector components `j_Na_r` and `j_Na_z` give the pointwise local ionic current density (excluding
stabilisation terms) for maps, quiver plots, and cutlines—reported scalar currents never use these
sampled fields. Check wall-mesh flux resolution with `run.wall_current_shares()`:

```python
run.write_fields()
print(run.wall_current_shares())
```

See [Wall-normal current diagnostic](outputs.md#the-current-into-the-wall) for how this metric is
computed and interpreted.

## Exporting a run's fields {#export-a-runs-fields}

Call `run.export()` to write the same XDMF/HDF5 (or `.vtu`) field files, `case.yaml` copy, and
custom correction files as `nanopnp export`:

```python
for path in run.export():
    print(path)
```

Files are written to `<run>/export` by default (pass a target directory to write elsewhere, and
`store=` if the run used a non-default store). See [Exported fields](outputs.md#exported-fields)
for format details.

## Running a project's studies

`Project.studies.run()` solves a study of a workbench project in a process of its own, so that a
[time limit](running.md#projects-from-a-terminal) can stop it at any moment. Keep the call under
`if __name__ == "__main__":` in a script, because the new process imports the script again:

```python
from nanopnp import Project

if __name__ == "__main__":
    project = Project.open("my-project")
    print(project.studies.preflight("charged-tube").builds)
    outcome = project.studies.run("charged-tube", time_limit_s=1800.0, on_event=print)
    print(outcome.state, outcome.directory, outcome.limit_reached)
```

- `outcome.state` is `finished`, `failed`, or `cancelled`. A rejected study or a failed solve does
  not raise an error: `outcome.refusal` holds the reason and `outcome.exit_code` the matching
  [exit code](running.md#exit-codes).
- `what="sweep"` runs the study's sweep and `what="mesh-check"` its
  [mesh check](sweeps.md#the-mesh-error), one point at a time. `outcome.directory` is then the
  sweep's folder, whose dataset keeps the finished points of a cancelled or failed run.
- `cancel=` takes a `CancelFlag`, and `on_event=` is called with each stage and solver step.
- `studies.plan_sweep()` and `studies.plan_mesh_check()` return the plan without writing a file, and
  `studies.sweep_estimate()` estimates the time of a planned sweep. Its `seconds` is `None` where a
  stage has no recorded time, as for the finer meshes of a mesh check that are still to be built.

## Working with a project's results file {#a-projects-results-file}

A workbench project stores its analysis configuration—selected runs, sweeps, comparisons, 3D
revolutions, custom expressions, probes, cuts, quantities, and plot groups—in `results.yaml` beside
the project file. It contains no physics. Read and update it through `Project.results`:

```python
import numpy as np

from nanopnp import Project
from nanopnp.io.results import ComparisonNode, MapGroup, ResultsFile, RunNode
from nanopnp.io.variables import Variable

project = Project.open("my-project")
newer, older = project.runs.newest_first("charged-tube")[:2]
pair = tuple(run.relative_to(project.root).as_posix() for run in (newer, older))
project.results.write(
    ResultsFile(
        data=[
            RunNode(id="shown", study="charged-tube"),
            ComparisonNode(id="two-biases", runs=pair),
        ],
        plot_groups=[MapGroup(id="two-biases", data="two-biases", view="mirrored")],
    )
)
project.results.set_definition("k", Variable(value=2.0, unit="1/nm"))
project.results.set_definition("scaled", Variable(expression="c_Na*k*r", unit="mol/m^3"))

r_nm, z_nm = np.linspace(0.0, 2.0, 50), np.zeros(50)
[shown] = project.results.values("shown", "scaled", r_nm, z_nm)
at_newer, at_older = project.results.values("two-biases", "scaled", r_nm, z_nm)
print(project.results.problems())
```

- `RunNode` without `run=` automatically tracks the study's newest completed run (ignoring partial
  runs stopped before the solve); pass a project-relative run directory to pin a specific run.
- `set_definition()` validates the name, unit, and expression syntax before saving; pass `None` to
  delete a definition. Expressions follow the rules in
  [Custom field expressions](#custom-field-expressions-rundata).
- `values()` evaluates a definition at `(r_nm, z_nm)` for each run in an entry, returning one array
  per run (for a comparison, the second run is evaluated under the first run's field names).
- `definitions(run)` returns both the valid definitions for a run and any that cannot be evaluated
  (for example, referencing a species absent from that run), each with its diagnostic reason.
- `problems()` reports unreadable runs, missing sweep directories, and references to unknown
  studies without preventing the project from opening. A `RunNode` tracking a study with no runs
  yet is valid and not reported as a problem.

Exporting or moving a project folder updates sweep run paths automatically so sweeps always read
from the project's own runs. If an AI assistant has worked on the project through the server, an
exported copy also carries the [record of its actions](assistants.md#the-record-of-actions). A
`results.yaml` written by an incompatible schema version is never overwritten; reading it raises an
error while leaving the rest of the project openable.

`Project.open()` refuses a project made with version 0.10.0-alpha.1 or earlier and names the lines
to edit; see [Files from earlier versions](case-files.md#files-from-earlier-versions). A data entry
that is not a `RunNode` cannot keep the ID `shown`, which is reserved for the active run in
**Analysis**: reading the results renames it to `shown-comparison` and logs the change.

### Reading plot-group data, figures, and scripts {#a-plot-groups-numbers-and-figure}

Read any plot group defined in `results.yaml` by its ID:

```python
from pathlib import Path

from nanopnp import Project

project = Project.open("my-project")
data = project.results.data("two-biases")  # SI arrays; positions in nm
figure = project.results.figure("two-biases")  # Matplotlib figure
project.results.export_figure("two-biases", Path("two-biases.pdf"))
print(project.results.script("two-biases"))  # Copy Python script
notebooks = project.root / "notebooks"
notebooks.mkdir(exist_ok=True)
source = project.results.notebook("two-biases")  # marimo notebook
(notebooks / "two-biases.py").write_text(source, encoding="utf-8")
```

- `data(group, point=0)` returns the SI arrays written by `export_data` (`point` selects the sweep
  point for a map over a sweep).
- `figure(group, width_mm=None, point=0, positive="blue")` renders a Matplotlib figure (requires
  the `plot` extra), and `export_figure()` saves it to PDF, SVG, or PNG
  ([A project's plot groups](outputs.md#a-projects-plot-groups)). `positive` sets the colour for
  positive values on diverging maps (`"blue"` or `"red"`).
- `script(group, point=0, positive="blue")` and `notebook(group, point=0, positive="blue")` return
  the same code generated by the workbench's *Copy Python* and *Open in Marimo* actions (see
  [Python beside the workbench](workbench/python.md#copy-python-and-open-in-marimo)). The notebook
  opens its project two folders above its own file, so keep it in the project's `notebooks/`
  folder, where the workbench saves it.

To gather chosen runs in a notebook, name them by their folders:

```python
runs = ["runs/tube/0ae439f2320a", "runs/tube/7c1d5b90e4f8"]
project.results.write_notebook("two-runs", runs)  # notebooks/two-runs.py
```

The notebook tables the quantities that each run recorded, says how far to trust each run, compares
the first two runs, and opens the fields of the first. Open it with
`marimo edit notebooks/two-runs.py`, which requires the `notebook` extra. `write_notebook()` never
overwrites a file, and it refuses the name of a plot group or of a Python module.

Changes made by a script or notebook appear in an open workbench within about a second
([Changes outside the workbench](workbench/python.md#changes-from-outside)). Because `results.write()`
replaces `results.yaml` as a whole, wrap read-modify-write sequences in `changing()` to prevent
overwriting concurrent edits:

```python
with project.results.changing():
    results = project.results.read()
    project.results.write(results.model_copy(update={"quantities": ["current_A"]}))
```

Without `changing()`, `write()` fails if `results.yaml` changed since your last `read()` or
`write()`. Always re-read inside the `with` block.

## Managing a project's library of models {#a-projects-library-of-models}

A project organises simulations into reusable molecular, continuum, and physics models, which
studies combine in threes. You can copy models into a project from the built-in `presets` library
or from your personal `user` library (see [Library](workbench/library.md) for the conceptual
overview):

```python
from nanopnp import Project

project = Project.create("my-project")
library = project.library
for model in library.models("presets"):
    print(model.kind, model.name, model.version)

library.take("presets", "molecular", "no-structure")
library.take("presets", "continuum", "cylinder-2nm")
library.take("presets", "physics", "epnp-ns-nacl")
project.studies.new("first", "no-structure", "cylinder-2nm", "epnp-ns-nacl")
result = project.session().run(project.studies.case("first"))
```

| Built-in preset | Kind | Contents |
|---|---|---|
| `epnp-ns-nacl` | physics | ePNP-NS for NaCl with all validated corrections enabled |
| `pnp-ns-nacl` | physics | Classical PNP-NS for NaCl with no corrections |
| `pnp-nacl` | physics | Classical PNP for NaCl with neither corrections nor fluid flow |
| `no-structure` | molecular | Empty molecular model for idealised pores without a protein structure |
| `cylinder-2nm` | continuum | Toy cylindrical pore of 2 nm radius through a 6 nm membrane (for quick tests only—replace with your own pore before drawing scientific conclusions) |

The three physics presets default to 0.15 M NaCl and 0 V bias, so set your own concentration and
bias before running.

### Checking impact and out-of-date runs {#find-what-a-model-affects}

Before editing a shared model, inspect which studies and finished runs it affects:

```python
from nanopnp import Project

project = Project.open("my-project")
models = project.models
print(models.used_by("physics", "epnp-ns-nacl"))  # studies, sweeps, forks, and pairings
edit = {"boundary_conditions.bias_V": 0.1}
print(models.impact("physics", "epnp-ns-nacl", edit).runs)  # runs that would become stale
models.set_values("physics", "epnp-ns-nacl", edit)

for run in project.runs.stale("first"):
    print(run, project.runs.staleness(run).changes)
```

A finished run is marked out of date whenever its models would now generate a different case from
the one it recorded (renaming a model or editing a field overridden by the study leaves the run
current). Call `models.unused()` to list unreferenced models and `models.tidy(models.unused())` to
remove them.

### Forking a model {#fork-a-model}

A fork stores only the fields it overrides and inherits all other values from its source model:

```python
from nanopnp import Project

project = Project.open("my-project")
models = project.models
salt = {"electrolyte.concentration_M": 1.0}
models.fork("physics", "epnp-ns-nacl", "nacl-1m", salt)

sent = models.send_back("physics", "nacl-1m", check=True)  # preview without writing
print(sent.values, sent.studies, sent.runs)
```

Edits to the source propagate to every fork that has not overridden the same field. Use
`models.fork_for_study(study, kind, name)` to fork a model for one study without affecting others,
and `send_back()` (without `check=True`) to merge a fork's overrides back into its source.

### Sharing models across projects {#share-models-between-projects}

Save models to your personal library (`library/` in your configuration directory, or
`$NANOPNP_LIBRARY`, shown by `nanopnp env`) and pull updates into other projects:

```python
from nanopnp import Project

project = Project.open("my-project")
library = project.library
library.save("physics", "nacl-1m")  # copies model and its input files to user library

update = library.update("physics", "epnp-ns-nacl")
if update is not None:
    for path, taken, here, there in update.rows:
        print(path, taken, here, there)
    library.take_update("physics", "epnp-ns-nacl")
```

- `take()` copies a model and its input files into the project (choosing a unique name such as
  `epnp-ns-nacl-2` if a different model already uses that name, and returning the name used).
- `save()` writes a self-contained snapshot including inherited fork values (pass `replace=True` to
  overwrite an existing library entry).
- `update()` lists the values the library has changed since `take()`, without modifying the
  project. `take_update()` writes all of those rows (or the paths you name), overwriting your own
  edit of any of those values. A value that you alone edited stays as it is. Input file contents
  are not diffed—if a library input file changes under the same name, copy it into `inputs/`
  manually.
- `updates()` lists every model of the project whose library source has changed, and says why any
  library or model could not be read, so that a source it could not check is not mistaken for an
  unchanged one.

The same operations are available from the CLI (`send-back`, `tidy`, and `update` preview changes
until you pass `--yes`):

```console
$ nanopnp model list my-project
$ nanopnp model users my-project physics epnp-ns-nacl
$ nanopnp model stale my-project
$ nanopnp model updates my-project
$ nanopnp model tidy my-project --yes
```
