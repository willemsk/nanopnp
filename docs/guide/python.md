# The Python interface

The Python interface builds a case, runs it, reads the result and draws its figures, in the same
store and with the same manifest as the command line. Every name on this page is exported by
`nanopnp`, and the [API reference](../_generated/reference/api.md) lists each of them with its
parameters. [Example 04](../_generated/examples/04-python-api.md) is the runnable tour.

The snippets run from a directory that holds a copy of `examples/01-quickstart/quickstart.case.yaml`.

## Build a case

A `Case` is a validated case document. Read one from a file or from text, or build a cylindrical
pore from its three sizes:

```python
from nanopnp import Case

case = Case.load("quickstart.case.yaml")
same = Case.loads(open("quickstart.case.yaml").read(), base=".")
small = Case.cylinder(concentration_M=0.1, bias_V=0.05, pore_radius_nm=2.0)
```

`Case.from_structure("2wcd-a-18-26.pdb", point_group="C12", concentration_M=0.1, bias_V=0.05)`
builds the case of a protein pore from a structure file, or from the name of a shipped structure,
whose pore axis is `z`; `orient=` takes the keywords of `orient_pore` for one that is not
([Structures and trajectories](structures.md)).

`case["boundary_conditions.bias_V"]` reads a field by its dotted path, and `case.electrolyte` reads
a section as an attribute. A case is never edited in place. `with_` returns a copy with some fields
set, and refuses a value the schema refuses:

```python
higher = case.with_(bias_V=0.1)
saltier = case.with_({"electrolyte.concentration_M": 0.2})
```

A field is named by its dotted path or by the leaf name it ends in; a mapping names a path that is
not a Python identifier. Switching one correction off is an edit of its model, for example the diffusivity's:

```python
no_diffusivity = case.with_({"electrolyte.corrections.diffusivity.model": "none"})
```

Its manifest lists the switch as a deviation from the validated run, which names
`willems2020_nacl` for each correction ([Provenance and deviations](provenance.md)).

The copy keeps no file of its own, so a run of it records the case as text.
A path in a case file is read beside that file ([Case files](case-files.md)); a path that an edit
sets is made absolute against the same directory. `case.dumps()` writes the case back as text.

## Run it

A `Session` runs cases into one store. Without an argument it uses the default store of
`nanopnp env`; a directory names another:

```python
from nanopnp import Session

session = Session("store")
result = session.run(case)
```

The first run of a case solves it. A second run of the same case, in the same store, serves every
stage from the store.

`run` takes five options that choose what is walked and reported, none of which changes what is
solved:

| Option | Does |
|---|---|
| `upto="mesh"` | Stops after that stage, having run the stages it reads |
| `only=True` | Takes every upstream stage from the store, and refuses naming one that is absent |
| `progress=f` | Calls `f(fraction, message)` with a fraction that only rises, from 0 to 1 |
| `cancel=flag` | Stops at the next check when `flag.cancelled()` turns true; no run directory is written |
| `on_stage`, `on_solve`, `on_artefact` | Report; they never decide |

A `CancelFlag` is a flag to set from another thread, and a stopped run raises `Cancelled`:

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

`on_stage` is called before each stage with its name and its place in the walk. `on_artefact` is
called after each stage with the artefact's hash and whether the store already held it. `on_solve`
takes an object with three methods, `rung`, `step` and `rung_solved`, which report each rung of the
continuation ladder and each accepted Newton step. `session.stages` lists the stages without
running one: their number, name, the artefacts they read and the schema they write.

`session.inputs(case, "solve")` hands one stage what a run hands it, building the stages it reads
into the store and writing no run directory. A stage invoked on them keys and runs as it does in the
walk; handed less, it refuses naming the artefact it lacks:

```python
from nanopnp.core.stages import create

inputs = session.inputs(case, "solve")
solve = create("solve")
print(solve.key(inputs).hash)
```

## Catch a refusal

Every refusal nanopnp makes is a `NanopnpError`: a case value or a file it refuses, a numerical gate
that aborts, a solve that does not converge, a cancelled run. None is one of Python's general kinds,
such as `ValueError` or `KeyError`, so a script catches the family:

```python
from nanopnp import NanopnpError

try:
    result = session.run(case)
except NanopnpError as error:
    print(error.exit_code, error.case_paths, error.file, error.message)
```

`error.case_paths` holds the case fields the refusal is about, as the case file writes them, the
one to correct first; it is empty where the refusal is about no field. `error.file` names the file
read, or a label such as `<string>` for a case given as text, and is `None` where no file is read.
`str(error)` is the message `nanopnp run` prints after its name, and `error.exit_code` the status
it exits with ([Running and exit codes](running.md)). An error of another class is no refusal: a
library's own, or a call the code does not take, such as an argument of the wrong type.
The kinds are classes of their own: the general ones, `InvalidValueError`, `UnknownNameError`,
`MissingFileError` and `ComputedValueError`, are imported from `nanopnp.core.errors`, and the
[exit-code reference](../_generated/reference/exit-codes.md) lists every class.

## Read the result

A `RunResult` holds the run directory, the manifest, each stage's artefact and the quantities the
case asked for:

```python
print(result.directory)
print(result.current_nA, result.conductance_nS)
print(result.quantities["transport_number"])
print(result.manifest.case_hash[:12])
print(result.files)
```

`result.quantities` is the whole mapping that `nanopnp inspect` prints, in SI; `current_nA` and
`conductance_nS` are the two most asked for, in nanoamperes and nanosiemens, and are `None` when the
case asks for none; a run stopped with `upto=` before the quantities has no quantities, and the two
properties raise `UnknownNameError`. `result.artefacts["mesh"]` is the artefact of a stage, `result.stages`
its records in walk order (name, hash, whether it was cached, seconds), and `result.files` the files
that the file-writing stages exported ([Outputs and quantities](outputs.md)). `result.manifest` is
the record that `nanopnp reproduce` reads ([Provenance and deviations](provenance.md)).

## Draw its figures

Drawing needs the `plot` extra (`nanopnp[plot]`). Every stage with a figure draws it:

```python
figure = result.figure("mesh")
figure.savefig("mesh.png")
```

`result.field_choices()` maps each solved field's label to the name that the field plots take:

```python
axes = result.plot_field("potential", zoom_nm="lumen")
axes.figure.savefig("potential.png")

axes = result.plot_cutline("potential", along="z", at_nm=0.0)
axes.figure.savefig("cutline.png")
```

`plot_field` draws one field over (r, z); `zoom_nm="lumen"` closes in on the pore, a pair of
(r, |z|) limits in nanometres chooses another window, and `relative=True` draws a concentration
against the bulk on a logarithmic scale. `plot_cutline` draws a field along `z` at a radius or along
`r` at a height. Both return Matplotlib axes, so a figure can be placed in a panel of one's own with
`ax=`. The same figures from a terminal are `nanopnp plot`
([Outputs and quantities](outputs.md#figures)).

## Sweep

`session.sweep` plans, runs and collects a sweep over one field, into the session's store:

```python
swept = session.sweep(case, axis="bias_V", values=[0.05, 0.1, 0.15])
print(len(swept.rows), swept.rows[1]["quantities"]["current_A"])
swept.plot_iv().figure.savefig("iv.png")
```

A point warm-starts from its parent, a point one step nearer the origin, as the command-line sweep
does, and `origin=` chooses the origin by its index in `values`. `workers=` spreads the points of a
wave over processes, each pinned to one thread ([Sweeps and HPC](sweeps.md)). Each row holds the
point's assignments, its status and exit class, its quantities, and the directory of its run. `plot_iv` draws the current against the bias with the
rectification and the conductance, and refuses a sweep that is not over the bias.

## A stage of one's own

A function that reads the artefacts of earlier stages is a stage of its own. Each parameter is named
for the stage it reads, and the function returns a mapping:

```python
from nanopnp import Artefact


def pore_current(qoi: Artefact) -> dict[str, float]:
    return {"current_pA": 1e12 * qoi.summary["current_A"]}


session.register_stage(pore_current)
again = session.run(case)
print(again.artefacts["pore_current"].summary)
```

The stage runs after the stages of the pipeline and is stored like them. Its key is the hashes of
the artefacts it reads and the function's code, so an edited function is computed again and an
unedited one is served from the store. What the function reads besides its parameters, a global or a
file, is not part of the key. Only the session that registered the stage walks it, and a sweep with
`workers` above 1 refuses to start while the session holds one, because the other processes do not
hold it.

`session.register_stage(pore_current, manifest_group="solver")` also files the stage's summary in
the run's manifest, in that group under `stages` and the stage's name; the groups are those of
[Extensions](extensions.md).

## Reopen a recorded run

`session.open` reads a run directory back into a `RunResult`, with its artefacts from the store:

```python
reopened = session.open(result.directory)
print(reopened.current_nA == result.current_nA)
```

The store must hold the run's artefacts. To compare the run with a fresh solve, use
`nanopnp reproduce`, which re-solves in a store of its own.

Two methods answer a question without a solve. `session.check(case)` checks the files the case names, resolves it and
lists the stages a run of it would walk (`files=False` skips the file check); `session.read(directory)` reads a
finished run's case, manifest and stage record, without opening the store. `nanopnp validate case` and
`nanopnp inspect` call them.

```python
checked = session.check(case)
print(checked.stages)
print([stage.name for stage in session.read(result.directory).stages])
```

## Define a quantity over a solved run

A **definition** is a formula over a finished run's solved fields, written in the grammar of a study's
variables and given the unit of its result. `RunData` reads one run's folder: its record, its fields
file and the definitions over them. It is imported from `nanopnp.api.results`, not `nanopnp`, until the
results side of the interface is named.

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

`run.fields()` reads `<run>/fields.npz`, and is `None` while the file is not written or was written from
another solve; `write=True` writes it first, from the store. `definitions.at` returns the definition's
values at the located points, in its declared unit.

A formula names a field, and a number of the run's record, by its stored key less its unit suffix, the
characters a name cannot hold dropped: `phi`, `p`, `c_Na`, `c_Cl`, `bias`, `current`. A vector's two
components take `_r` and `_z`: `u_r`, `u_z`, `j_Na_r`, `j_Na_z`. The point is `r` and `z`, in nm. A
variable of the run's study is read by its own name, at the value and in the unit the run recorded;
where a field, `r`, `z`, a number of the record or a definition has that name, that one is read, and
`definitions.hidden` lists the variable.

A model that names its fields (`physics.names`, see [Case files](case-files.md#the-names-of-the-solved-fields))
is read in its own names: `run.names()` returns the run's table, and `run.definitions()` reads each field by it.
`run.definitions(entries, names=other.names())` reads the run in another run's names instead, so that one formula,
written in the first run's names, reads a second run whose names differ. `definitions.unused` lists each key of
the table that is no field of the run.

The library's list comes with every run: `F`, the Faraday constant; `speed`, the size of the flow
velocity; `space_charge`, `F Σ zᵢ cᵢ` in C/m³; and for each species its current density's size,
`j_Na` in A/m². `definitions.description(name)` gives each one's sentence.

The definitions are checked once, from each name's unit and before any value is read. An unknown or
reserved name, a cycle, a sum of unlike dimensions, a declared unit of another dimension and a quantity
with a unit raised to a power that varies are refused, as a `DefinitionError` that names the definition.
The evaluation refuses nothing: a point where an operation has no finite value, or where a field it reads
has none, as in the membrane for a concentration, reads NaN.

### A species' current density

`j_Na_r` and `j_Na_z` are the current density the solver's flux gives, `zᵢ F` times the flux bracket the
residual assembles, every term in force in it and no stabilisation term. They are for a map, an arrow
and a cut: the run's currents come from the indicator route and read none of them.

Near a wall the sampled density is only as accurate as the wall's mesh. On a coarse wall mesh it shows a
current into a charged wall, where the model's is zero: on example 02, a charged pore under ePNP-NS,
sodium's wall-normal density at the wall is 42% of the fluid's largest at the shipped wall size of
0.35 nm, 3% at 0.1 nm and 0.5% at 0.05 nm. Arrows pointing into a wall are the sign; a finer wall mesh,
`wall_h_nm`, cures it. Away from the walls it holds: summed over a cross-section of the pore, it is the
recorded current within 3 × 10⁻³ on example 02 and within 2 × 10⁻⁴ on a 2 nm test pore
([the sampled current density at a wall](../_generated/model/knowledge/06-numerics-fem/the-sampled-current-density-at-a-wall.md)).

Each run measures it. `run.wall_current_shares()` returns, for each species whose recorded current is not
zero, the current its density carries into the boundary `wall`, which the model holds at zero, over that
recorded current. It reads the run's fields file, which `run.write_fields()` writes, or with
`export=<folder>` the files `run.export()` wrote there, and refuses a run that holds neither:

```python
run.write_fields()
print(run.wall_current_shares())
```

On example 02 it is 9.5% for sodium and 5.1% for chloride at the shipped wall size. It gates nothing and
moves no reported number ([Outputs and quantities](outputs.md#the-current-into-the-wall)).

## Export a run's fields

`run.export()` writes a finished run's fields, as `nanopnp export` writes them, and the run's case file,
byte for byte, into `<run>/export`, or into the folder it is given, and returns the files it wrote:

```python
for path in run.export():
    print(path)
```

It restores the solve from the store, `store=` where the run's is not the default one, and refuses a
run whose store holds no solve, naming the stages the run's record reached. What the files hold, and
how a viewer reads them, is in [Outputs and quantities](outputs.md#exported-fields).
