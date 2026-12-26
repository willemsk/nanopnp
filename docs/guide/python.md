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

The vector components `j_Na_r` and `j_Na_z` represent the pointwise local ionic current density
computed from the solved fields (excluding stabilisation terms) for maps, quiver plots, and
cutlines. Reported scalar currents never read these sampled fields—they come from the dual-route
domain/reaction functionals.

Because discrete flux evaluation right next to a charged wall suffers from cancellation error on
coarse meshes, check how well your wall mesh resolves local flux arrows with
`run.wall_current_shares()`:

```python
run.write_fields()
print(run.wall_current_shares())
```

This reports the spurious integrated flux entering the impermeable `wall` boundary divided by each
species' total current (see [Wall-normal current diagnostic](outputs.md#the-current-into-the-wall)
and
[the sampled current density note](../_generated/model/knowledge/06-numerics-fem/the-sampled-current-density-at-a-wall.md)).
Refining `wall_h_nm` reduces this artefact cleanly without altering bulk cross-section accuracy.

## Exporting a run's fields {#export-a-runs-fields}

Call `run.export()` to write the same XDMF/HDF5 (or `.vtu`) field files, `case.yaml` copy, and custom
correction files as `nanopnp export`:

```python
for path in run.export():
    print(path)
```

By default files are written to `<run>/export` (pass a target directory to write elsewhere, and
`store=` if the run used a non-default store). See [Exported fields](outputs.md#exported-fields)
for details on formats and attributes.

## A project's results file {#a-projects-results-file}

A workbench project keeps what you look at in its results in one readable file, `results.yaml`, beside
the project file. It lists the data you show (a run, which can follow its study's newest run, a sweep's
runs, two runs compared, or a run revolved about the axis), your own constants and expressions, probes,
cuts, the quantities listed in order, and the map groups drawn. It holds no physics. Read and write it
through `Project.results`:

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

- `RunNode` without `run=` follows the study's newest run that reached its results, passing over a
  walk you stopped before its solve; name a run's folder, relative to the project, to keep one.
- `set_definition` checks the name, the unit and the expression's grammar before it writes the file;
  pass `None` to remove a definition. Expressions follow the rules of
  [custom field expressions](#custom-field-expressions-rundata).
- `values` evaluates a definition at your points for each run of an entry, one array per run. Over two
  runs compared, the second run is read under the first run's field names.
- `definitions(run)` returns the checked definitions over one run and the definitions that run cannot
  evaluate, each with its reason. One a run refuses, such as an expression naming a species the run
  does not hold, is reported by name while the others still evaluate.
- `problems()` lists each entry whose run cannot be read by this version, each sweep entry whose
  folder is gone, and each run entry naming a study the project does not hold; these never stop the
  project from opening. An entry following a study you have not run yet is not a problem: it shows
  no run until you run the study.

The first time a project's results are read, any comparisons saved by an earlier release's
workbench move into the file, each as a comparison entry and a map group with its runs,
quantity, view, colour map and range, and their files are removed. Opening a project moves nothing,
and writing the file moves nothing either, so a file you build whole never drops a comparison waiting
to move. The id `shown` belongs to the run Analysis shows, so a comparison saved as `shown` moves in
as `shown-comparison`, and an entry `shown` that is no run is renamed the same way when the file is
read, each rename written to the log. A results file of another version is never written over: each
call raises an error naming the file, and the project still opens. Exporting a project copies
`results.yaml` unchanged and names each sweep's runs at their place in the copy, so the copy's sweeps
read the copy's own runs; a project folder you move reads its sweeps' runs from its new place too.

### A plot group's numbers and figure {#a-plot-groups-numbers-and-figure}

Each plot group of `results.yaml` can be read from Python by its id, as the workbench draws it:

```python
from pathlib import Path

from nanopnp import Project

project = Project.open("my-project")
data = project.results.data("potential")  # numbers by name, in SI; positions in nm
figure = project.results.figure("potential")  # a Matplotlib figure, as Export saves it
project.results.export_figure("potential", Path("potential.pdf"))
print(project.results.script("potential"))  # the script Copy Python puts on the clipboard
Path("potential.py").write_text(project.results.notebook("potential"))  # a marimo notebook
```

- `data(group, point=0)` returns the arrays that `export_data` writes as NPZ: one per column of a
  plot, a row per sample, or a map's nodes, cells, and values. `point` chooses the point of a sweep
  that a map draws.
- `figure(group, width_mm=None, point=0, positive="blue")` draws the group with Matplotlib (the
  `plot` extra) at the group's saved width unless you give one; `export_figure` saves the same figure
  ([A project's plot groups](outputs.md#a-projects-plot-groups)). `positive` is the colour of a
  positive value on a map that crosses zero, `"blue"` or `"red"`.
- `script(group, point=0, positive="blue")` returns the short script of the workbench's *Copy
  Python*, and `notebook(group, point=0, positive="blue")` the notebook of *Open in Marimo*. The notebook finds its project two
  folders above its own file, so keep it in the project's `notebooks/` folder, where the workbench
  saves it; exporting a project copies that folder. Each refuses a group the results do not hold.

A script or a notebook that changes the project's files while the workbench has it open is followed:
the workbench shows the change within about a second ([Python beside the
workbench](workbench.md#python-beside-the-workbench)). Both can change the project: `nanopnp` reads
the project again just before each change, so neither undoes what the other saved.

The results file is the exception that needs a line from you, because `write` replaces it whole. Hold
the project while you read, change, and write it:

```python
with project.results.changing():
    results = project.results.read()
    project.results.write(results.model_copy(update={"quantities": ["current_A"]}))
```

Without `changing()`, a `write` is refused with a message if the results have changed since you last
called `read` or `write`, whether another program changed them or a call such as `set_definition` did.
Read them again inside the block: results you read before it can be out of date.

## A project's library of models {#a-projects-library-of-models}

A project keeps its models in files of three kinds: molecular (the structure and its charges),
continuum (the pore, the membrane, and the mesh), and physics (the electrolyte, the bias, and the
equations). A study names one of each. A project can also take models from two libraries outside it:
the models shipped with `nanopnp`, called `presets`, and your own, called `user`, which all your
projects share. This example builds a first study from shipped models alone:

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

| Shipped model | Kind | Contents |
|---|---|---|
| `epnp-ns-nacl` | physics | ePNP-NS for NaCl, with every correction switched on |
| `pnp-ns-nacl` | physics | PNP-NS for NaCl, with no corrections |
| `pnp-nacl` | physics | PNP for NaCl, with neither corrections nor flow |
| `no-structure` | molecular | An empty model, for a pore without a protein structure |
| `cylinder-2nm` | continuum | A cylindrical pore of 2 nm radius through a 6 nm membrane |

The three physics models are set to 0.15 M and zero bias, so set your own concentration and bias
before you compare currents.

- **The starter pore is a toy geometry.** `cylinder-2nm` lets you try `nanopnp` without a structure.
  It represents no real nanopore, and it is not a recommended starting point for one. Replace it with
  your own pore before you draw any conclusion from a result.
- **A study over `pnp-nacl` needs one more setting.** The default solver path passes through models
  with flow, which PNP lacks. Set
  `project.studies.set_value("my-study", "numerics.continuation", "none")` for each such study;
  otherwise, its run is rejected.

### Find what a model affects {#find-what-a-model-affects}

Several studies can share a model, so check what an edit reaches before you make it:

```python
from nanopnp import Project

project = Project.open("my-project")
models = project.models
print(models.used_by("physics", "epnp-ns-nacl"))  # studies, sweeps, forks, and pairings
edit = {"boundary_conditions.bias_V": 0.1}
print(models.impact("physics", "epnp-ns-nacl", edit).runs)  # the runs this edit makes out of date
models.set_values("physics", "epnp-ns-nacl", edit)

for run in project.runs.stale("first"):
    print(run, project.runs.staleness(run).changes)
```

A finished run is out of date when its models would now produce a different case from the one it
recorded. Renaming a model, or changing a value that the study sets itself, leaves a run current. An
out-of-date run keeps its results. Run the study again to bring them up to date.

`models.unused()` lists the models that nothing uses, and `models.tidy(models.unused())` deletes
them.

### Fork a model {#fork-a-model}

A fork holds only the values it changes and reads all others from the model it follows, its source:

```python
from nanopnp import Project

project = Project.open("my-project")
models = project.models
salt = {"electrolyte.concentration_M": 1.0}
models.fork("physics", "epnp-ns-nacl", "nacl-1m", salt)

sent = models.send_back("physics", "nacl-1m", check=True)  # check=True writes nothing
print(sent.values, sent.studies, sent.runs)
```

An edit of the source reaches every fork that does not set the same value itself.
`models.fork_for_study(study, kind, name)` forks the model a study names and switches that study to
the fork, leaving every other study as it was. `send_back` without `check` moves the fork's values
into its source, which changes each study listed in `sent.studies`.

### Share models between projects {#share-models-between-projects}

```python
from nanopnp import Project

project = Project.open("my-project")
library = project.library
library.save("physics", "nacl-1m")  # to your own library, with its input files

update = library.update("physics", "epnp-ns-nacl")
if update is not None:
    for path, taken, here, there in update.rows:
        print(path, taken, here, there)
    library.take_update("physics", "epnp-ns-nacl")
```

- `take` copies the model and its input files into the project, so the project stays complete if the
  library later changes or disappears. If the project already holds a different model of that name,
  the copy gets the next free name, such as `epnp-ns-nacl-2`; `take` returns the name used.
- `save` writes every value of the model, including those a fork reads from its source. Pass
  `replace=True` to replace a model already saved under that name.
- `update` lists only the values that changed in the library since you took the model: each value when
  you took it, in your project now, and in the library now. Nothing changes until you call
  `take_update`, which writes every row, or only the paths you name. A value that you alone edited
  stays as it is.
- An update compares values, not the contents of input files. If a file changes in the library but
  keeps its name, `update` does not list it; copy the new file into your project's `inputs/` folder
  yourself.

Your own library is the `library/` folder in your `nanopnp` configuration folder. To keep it
elsewhere, choose a folder in the workbench's Settings or set `$NANOPNP_LIBRARY`, which takes
precedence; `nanopnp env` prints the location in use.

The same actions are available on the command line. `send-back`, `tidy`, and `update` show what they
would change, and write it only with `--yes`:

```console
$ nanopnp model list my-project
$ nanopnp model users my-project physics epnp-ns-nacl
$ nanopnp model stale my-project
$ nanopnp model tidy my-project --yes
```
