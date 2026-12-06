# Extensions

An installed Python package can add to nanopnp without editing it: a physics model, a term of the
equations, a correction model, a steric form, a stabilisation mode, a linear solver, a mesher, an
output, a pore shape, a charge form or a stage. The command line, the workbench and the Python interface find the same additions, and a run
that uses one names the package and its version in its manifest. A script registers nothing: its
door is a stage of its own, `Session.register_stage` ([The Python interface](python.md)).

## A package of two files

The package below adds the model `pnp-half`: `pnp` with half the migration drift added again to each
ion's flux. Make a folder `my-terms` that holds these two files.

`pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=69"]
build-backend = "setuptools.build_meta"

[project]
name = "my-terms"
version = "0.1.0"
dependencies = ["nanopnp"]

[project.entry-points."nanopnp.extensions"]
my_terms = "my_terms:register"

[tool.setuptools]
py-modules = ["my_terms"]
```

`my_terms.py`:

```python
from nanopnp.physics import nernst_planck
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.terms import Term


def _half(context, side, species):
    return 0.5 * nernst_planck.migration_drift(context, side, species)


HALF = KernelTerm(
    "Extra migration",
    "PHY-04",
    Term(
        "Extra migration",
        "PHY-04",
        r"+ \tfrac{1}{2} z_i\, \mu_i\, c_i \nabla \phi",
        joins="Nernst–Planck",
    ),
    drift=_half,
    drift_text="0.5 z_i mu_i grad(phi~)",
    verified_by="my-terms: tests/test_conductance.py",
)


def register(registrar):
    registrar.written_for(0)
    registrar.variant("pnp-half", of="pnp", add=(HALF,))
```

Install it in editable mode into the environment that runs nanopnp, `pip install -e my-terms`, or
`uv pip install -e my-terms` in a uv environment. A case then selects the model by
`physics.model: pnp-half`, and `nanopnp env` lists the registration. An edit of `my_terms.py` takes
effect at the next start of a process, with no install again.

## The registrar

The entry point's function receives one `nanopnp.Registrar` and registers through its doors. Each
door takes a name, which the case key beside it selects:

| Door | Registers | Selected by |
|---|---|---|
| `model(name, builder, declaration)` | A physics model | `physics.model` |
| `variant(name, of, add)` | A coupled model (`pnp`, `pnp-ns`, `epnp-ns` or another variant) with the terms `add` appended | `physics.model` |
| `correction_model(name, builder)` | A correction model | `electrolyte.corrections.<property>.model` |
| `steric_model(name, form)` | A steric form | `electrolyte.corrections.steric.model` |
| `stabilisation(name, builder)` | A stabilisation mode | `numerics.stabilisation` |
| `solver(name, builder)` | A linear solver | `numerics.linear.solver` |
| `mesher(name, builder)` | A mesher | `numerics.mesh.backend` |
| `output(name, *, needs, extract, parameters, export, refusal, keys)` | An output; an output that extracts states in `keys` the record keys it writes | an entry of `outputs` |
| `pore_shape(name, outline, *, parameters)` | A pore shape by its wall, around which the library draws the region | `geometry.pore.shape` |
| `pore_drawing(name, draw, *, parameters)` | A pore shape by its whole region | `geometry.pore.shape` |
| `charge_form(name, builder, *, charge_parameter=None)` | An analytic fixed-charge form | `inputs.charge.form.name` |
| `stage(function, *, name=None, manifest_group=None)` | A stage every walk takes after the pipeline's own | none: every run walks it |
| `workbench_plugin(name, folder, *, api, module="index.js", styles=(), reads=None, writes=None)` | A plugin of the workbench: the folder of its built front end, and its Python side, named functions the page reads and writes through ([Plugins](plugins.md)) | none: the workbench loads every one |

A name already registered is refused. A term added by `variant` needs a display record, its `Term`,
so that the workbench can write it into the equations. A variant runs without the continuation ladder,
so its case sets `numerics.continuation: none`.

Every term states the analytic case that verifies it in `verified_by`: a test of your own against a
closed form, a manufactured solution or a published value, which fails if the term is left out. A
term that states none runs, and is marked `unverified` in the run's manifest and beside the
workbench's equations. The [reference of terms](../_generated/reference/terms.md) lists the cases of
the library's own terms.

## A pore shape, a charge form and a stage

A pore shape names the keys of `geometry.pore` it reads in `parameters`, each a number; a case writes
them beside the name, and a key the shape does not read, or one it reads that is missing, is refused
when the case is resolved:

```yaml
geometry:
  pore: {shape: my-cone, trans_radius_nm: 2.0, cis_radius_nm: 3.0}
  membrane: {thickness_nm: 13.0}
  reservoir: {radius_nm: 50.0}
```

An outline is called as `outline(parameters=..., thickness_nm=...)` and returns the lumen's wall as
`(r, z)` points in nm, from the trans mouth at `z = -h/2` to the cis mouth at `z = +h/2`. The
library closes it with the axis, cuts the membrane and the reservoirs around it and names every edge.
A wall of fewer than two points, a point that is not finite, an end off its mouth, a point off the
axis, the reservoir or the membrane's span, and a wall that crosses itself are refused.

A drawing is called as `draw(parameters=..., thickness_nm=..., reservoir_radius_nm=...)` and returns
one glued `netgen.occ` shape. Its faces are one each of `electrolyte`, `membrane`, `cis` and `trans`,
and the package names every edge; the library checks only that each name fits the faces the edge
bounds:

| The edge bounds | Its name |
|---|---|
| The axis | `axis` |
| The membrane and a fluid face | `wall` or `membrane`; one edge at least is `wall` |
| Two fluid faces, a mouth | `interface` |
| The membrane alone | `membrane_outer` |
| `cis` or `trans` alone | `cis` or `trans` |

The package decides which surface is the pore's wall: the library cannot tell a wall named `membrane`
from a membrane face. `netgen.occ` is imported inside the function, as the library's own code does.

A charge form is called as `builder(r_nm, z_nm, parameters)` with the grid's two axes in nm and
returns the SI density as an array indexed `[i_z, i_r]`. A case writes it at `inputs.charge.form`,
with its grid and its parameters ([Case files](case-files.md)); `charge_parameter` names the
parameter that states the form's charge in e, which must take the sign of `q_net_e`. A field
document that names an installed form is refused: the case names it.

A stage is a function whose parameters are named for the stages it reads, each handed that stage's
artefact, and which returns a mapping of numbers, text, lists and mappings that becomes its own
artefact. It keeps the rules of `Session.register_stage`: its name is the function's, or `name`, and
neither one of the pipeline's stages nor an installed one's. Every walk of every session walks it
after the pipeline's stages and before a session's own, which may read it:

```python
def resistance(qoi):
    return {"resistance_ohm": 1.0 / qoi.summary["conductance_S"]}


def register(registrar):
    registrar.written_for(0)
    registrar.stage(resistance)
```

With `manifest_group`, a run's manifest records the stage's artefact: its summary is filed in that
group under `stages` and the stage's name. The group is one of `geometry_and_mesh`, `charge`,
`materials`, `solver` and `stabilisation`; another is refused when the stage is registered.
`registrar.stage(resistance, manifest_group="solver")` writes, in `manifest.json`:

```json
"solver": {"...": "...", "stages": {"resistance": {"resistance_ohm": 8.3e8}}}
```

The stage cannot write the pipeline's own fields, such as the solver's warm start: those are the
pipeline stages' own records. `Session.register_stage` takes the same keyword.

## The interface's version

`Registrar.API_VERSION` is the version of the extension interface: its doors, the records a door
takes, such as `KernelTerm` and `Term`, and the arguments the library passes to a function handed
through one, such as `_half`'s. It is 0, and stays 0 through every change before nanopnp's v1.0: a
change that breaks an extension is listed in the release notes with its migration, and the `nanopnp`
your package states in its own `dependencies` tells which doors it was written for. From v1.0 the
version rises by one with a change that an extension written for it would not survive, any of these
removed, renamed or changed in meaning; an addition raises nothing. Your function declares the
version it was written for, `registrar.written_for(0)`, before any door. A package that needs a door
added later states the `nanopnp` it needs in its own `dependencies`.

## The refusal

The library reads the group `nanopnp.extensions` at the first use of any registry, once a process.
An extension that fails to import, that raises, that registers a taken name, that declares another
version or none, or that calls a door before it declares, is refused and never skipped: a run that
silently lacked a term would be a plausible wrong answer. The refusal names the package, its
version, the entry point and the cause:

```text
The extension my-terms 0.1.0 (my_terms = my_terms:register) was refused: InvalidValueError: The extension is written for extension interface 1, and this nanopnp provides 0.
```

Every command then exits `3` ([Running and exit codes](running.md)), and `nanopnp env` prints the
environment before it does, until the package is removed or updated.

## The record

Each registration is recorded with its package, its version and a digest of the code handed over.
A run's manifest names every registration the run used under `inputs.extensions`, and lists each
term in force with its case under `solver.terms`. A result's key holds the same record, so a stored
result is never served to a run whose extension differs in version or in its code.

The digest covers, for each function handed over, its bytecode, its constants, the names it uses,
the code nested in it and its defaults, keyword-only ones included. For a class it covers each
method, each property's accessors and each data attribute of the class and of its bases in the same
package; a data attribute is keyed where it is plain data, numbers, text, lists and mappings of them.
It does not cover what a function reads besides its arguments: a global, a closure, or the body of a
function it calls, such as `nernst_planck.migration_drift` above. After an edit there, raise the
package's version, or the store may serve a result computed before it: the version keys the solve,
the generated mesh and the run's directory as the digest does.

A shape and a charge form key the solve as a model does. A stage keys its own artefact, by its code's
digest and the artefacts it reads, and the manifest names it, while the solve key does not: installing
one moves no stored solve.

`nanopnp reproduce` compares each extension the manifest records with the one loaded. Another
version or digest is listed with the environment's differences, and `--strict-environment` refuses it;
the stages whose keys hold the record, and those that read them, then have other hashes than the
record's, which it does not compare, every other stage's hash is compared, and its numbers decide. A
registration that is not installed is refused, naming its package and its version.
