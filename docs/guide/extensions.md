# Extensions

An installed Python package can add to nanopnp without editing it: a physics model, a term of the
equations, a correction model, a steric form, a stabilisation mode, a linear solver, a mesher or an
output. The command line, the workbench and the Python interface find the same additions, and a run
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

A name already registered is refused. A term added by `variant` needs a display record, its `Term`,
so that the workbench can write it into the equations. A variant runs without the continuation ladder,
so its case sets `numerics.continuation: none`.

Every term states the analytic case that verifies it in `verified_by`: a test of your own against a
closed form, a manufactured solution or a published value, which fails if the term is left out. A
term that states none runs, and is marked `unverified` in the run's manifest and beside the
workbench's equations. The [reference of terms](../_generated/reference/terms.md) lists the cases of
the library's own terms.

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
extension my-terms 0.1.0 (my_terms = my_terms:register) was refused: InvalidValueError: written for extension interface 1; this nanopnp provides 0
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
