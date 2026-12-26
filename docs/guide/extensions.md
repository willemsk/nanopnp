# Extensions

Any installed Python package can extend `nanopnp` without modifying its source code. Using standard
Python entry points, an extension can register custom physics models, individual equation terms,
electrolyte corrections, steric forms, stabilisation modes, linear solvers, meshers, outputs,
idealised pore shapes, analytic fixed-charge forms, pipeline stages, or workbench plugins.

Registered extensions are discovered automatically by the CLI, the Python API, and the browser
workbench, and every run records the packages and versions it used in its provenance manifest.
*(For ad-hoc post-processing inside a single script without creating a package, use
`Session.register_stage()` instead—see [The Python interface](python.md).)*

## A minimal two-file extension

The example below packages a new physics model, `pnp-half`, which starts from `pnp` and adds an
extra half-strength migration drift term to each ion's flux. Create a directory `my-terms/`
containing two files:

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

Install it in editable mode (`pip install -e my-terms` or `uv pip install -e my-terms`). Cases can
now select `physics.model: pnp-half`, and `nanopnp env` will list the registered extension. Changes
to `my_terms.py` take effect on the next process launch without reinstalling.

## The `Registrar` interface

Your entry point receives a `nanopnp.Registrar` object exposing one registration method per
extension point:

| Method | What it registers | Case-file selector |
|---|---|---|
| `model(name, builder, declaration)` | Complete physics model | `physics.model` |
| `variant(name, of, add)` | Coupled model (`pnp`, `pnp-ns`, `epnp-ns`, or another variant) with extra terms appended | `physics.model` |
| `term(term)` | Single equation term, which a case adds to a coupled model | `physics.terms` list entry |
| `correction_model(name, builder)` | Electrolyte property correction | `electrolyte.corrections.<property>.model` |
| `steric_model(name, form)` | Steric exclusion flux model | `electrolyte.corrections.steric.model` |
| `stabilisation(name, builder)` | Stabilisation scheme | `numerics.stabilisation` |
| `solver(name, builder)` | Linear solver backend | `numerics.linear.solver` |
| `mesher(name, builder)` | Mesh generator backend | `numerics.mesh.backend` |
| `output(name, *, needs, extract, parameters, export, refusal, keys)` | Custom scalar or file output (declaring written record keys in `keys`) | `outputs` list entry |
| `pore_shape(name, outline, *, parameters)` | Idealised pore wall profile (membrane and reservoirs added automatically) | `geometry.pore.shape` |
| `pore_drawing(name, draw, *, parameters)` | Custom pore supplying the entire `netgen.occ` region | `geometry.pore.shape` |
| `charge_form(name, builder, *, charge_parameter=None)` | Analytic fixed-charge distribution | `inputs.charge.form.name` |
| `stage(function, *, name=None, manifest_group=None)` | Global post-pipeline stage run on every session walk | Always runs |
| `workbench_plugin(name, folder, *, api, module="index.js", styles=(), reads=None, writes=None, title="", suites=(), kinds=(), settings=(), terms=(), holders=())` | Workbench front-end + Python plugin, with its own suites, kinds of item, settings, glossary terms and held values ([Plugins](plugins.md)) | Loaded by workbench |

Duplicate names are rejected. Every `KernelTerm` added via `variant()` or `term()` includes a `Term`
display record so the workbench can render it in the equations view. Cases using a custom variant or
an added term must set `numerics.continuation: none`—otherwise validation rejects the case (the
built-in continuation ladder applies only to the standard models).

Set `verified_by` on each `KernelTerm` to point to an analytic test (closed form, manufactured
solution, or published benchmark) that fails if the term is omitted. Terms without `verified_by`
still run, but are flagged as `unverified` in the manifest and beside the workbench equations. See
the [terms and verification ledger](../_generated/reference/terms.md) for how built-in terms are
verified.

### A single term {#a-single-term}

Use `registrar.term` to offer a term by itself instead of building a whole model around it. A user
can then add your term to `pnp`, `pnp-ns` or `epnp-ns`, and combine it with the single terms of
other packages. To offer the term of the example above alone, replace its `register` function with:

```python
def register(registrar):
    registrar.written_for(0)
    registrar.term(HALF)
```

A case adds the term by listing it in `physics.terms`, beside the terms that the model keeps:

```yaml
physics:
  model: pnp
  flow: false
  variable_density: false
  inertia: false
  terms:
    - Poisson
    - Nernst–Planck
    - Steric flux
    - Corrections
    - Extra migration
numerics:
  continuation: none
```

[Composing a model from its terms](case-files.md#composing-a-model) describes the list and the
terms that a user can leave out.

- **Names:** The name of a term identifies it, so `nanopnp` refuses a term whose name a coupled model
  or another package already gives to a different term. You can register the same `KernelTerm` through
  both `term` and `variant`, in either order. Give the `KernelTerm` and its `Term` the same name.
- **Where a term fits:** `nanopnp` works this out from the parts of the equations that your term
  adds to, so you declare nothing. Every coupled model accepts a term that adds to an ion's flux. A
  term that adds a force needs the flow: `pnp`, which never solves the flow, refuses it, and
  `pnp-ns` and `epnp-ns` leave it out completely while `physics.flow` is `false`. The same holds for
  a term that `variant` adds: `nanopnp` refuses to register a variant of `pnp` that adds a force, so
  build such a model from `pnp-ns` or `epnp-ns`.
- **How the equations show a force:** For a term that adds a force, set `joins="Body force"` in its
  `Term`, and write its equation as the part to add, such as `r"+ \varrho\, \mathbf{g}"`. The
  *Equations* screen then writes your force into the equation of the force, also where a user leaves
  out *Body force*. However you write it, a sentence under the momentum equation names every force
  that the solve applies there, yours included.
- **What a run records:** The manifest names the terms that the case left out and added under
  `deviations`, and your package, its version and the term's digest under `inputs.extensions`. No
  reference verifies a composed model as a whole, even where each of its terms has a test.

### Correction models and the wall distance

The function passed to `correction_model` is called as
`builder(property_kind, species, concentration, wall)`, where the last two are the case's switches
for that property. It returns an object with `name`, `parameters`, `provenance`, and
`evaluate(c_avg_M, wall_distance_nm, ops)`, as the `CorrectionModel` protocol in
`nanopnp.materials.models` describes. The object may also declare a boolean `use_wall`:

- **`use_wall = True`, or not declared:** `nanopnp` computes the wall-distance field and passes it
  to `evaluate`.
- **`use_wall = False`:** the model does not read the distance. If no other correction reads it,
  `nanopnp` skips the field and passes a constant distance far from the wall.

Set `use_wall` from the builder's `wall` argument: `nanopnp` rejects a case whose `wall` switch
differs from it. Cases that use a model which never reads the distance must therefore set
`wall: false` for that property, unless the model leaves `use_wall` out.

## Pore shapes, charge forms, and stages {#a-pore-shape-a-charge-form-and-a-stage}

### Idealised pore shapes

A registered pore shape declares its numeric parameter names in `parameters`; users specify those
keys beside `shape` in `geometry.pore` (unknown or missing parameters are rejected during
validation):

```yaml
geometry:
  pore: {shape: my-cone, trans_radius_nm: 2.0, cis_radius_nm: 3.0}
  membrane: {thickness_nm: 13.0}
  reservoir: {radius_nm: 50.0}
```

- **`pore_shape` (wall outline):** `outline(parameters=..., thickness_nm=...)` returns `(r, z)` wall
  coordinates in nm running from the *trans* mouth (`z = -h/2`) to the *cis* mouth (`z = +h/2`).
  `nanopnp` closes the lumen against `r = 0`, builds the membrane and reservoirs, and tags all
  boundaries. Degenerate, non-finite, out-of-bounds, or self-intersecting outlines are rejected.
- **`pore_drawing` (full CAD region):** `draw(parameters=..., thickness_nm=..., reservoir_radius_nm=...)`
  returns a single glued `netgen.occ` shape (import `netgen.occ` lazily inside the function) with
  faces named `electrolyte`, `membrane`, `cis`, and `trans`, and every edge named consistently with
  the faces it bounds:

| Edge separates / bounds | Required edge name |
|---|---|
| Symmetry axis (`r = 0`) | `axis` |
| Membrane and a fluid face | `wall` or `membrane` (at least one edge must be `wall`) |
| Two fluid faces (pore mouth) | `interface` |
| Membrane exterior | `membrane_outer` |
| `cis` or `trans` exterior | `cis` or `trans` |

The extension is responsible for distinguishing `wall` from `membrane` edges—`nanopnp` validates
that names match adjacent faces, but cannot detect a pore wall mislabelled as `membrane`.

### Analytic charge forms

`charge_form` registers `builder(r_nm, z_nm, parameters)` returning an SI charge-density array
indexed `[i_z, i_r]`, selected via `inputs.charge.form` ([Case files](case-files.md)). Passing
`charge_parameter` names the parameter carrying total charge in elementary charges (checked for
sign consistency with `q_net_e`). Extension charge forms must be declared directly inside a case
file; a standalone field document naming an installed extension form is rejected.

### Global pipeline stages

`registrar.stage()` registers a Python function whose parameter names match upstream stage names
and which returns a JSON-serialisable dictionary as its artefact summary:

```python
def resistance(qoi):
    return {"resistance_ohm": 1.0 / qoi.summary["conductance_S"]}


def register(registrar):
    registrar.written_for(0)
    registrar.stage(resistance)
```

Extension stages run automatically on every session walk after built-in stages and before
session-local stages. Passing `manifest_group` (`geometry_and_mesh`, `charge`, `materials`,
`solver`, or `stabilisation`) records the stage summary inside `manifest.json` under
`<group>.stages.<name>` without overwriting built-in pipeline fields:

```json
"solver": {"...": "...", "stages": {"resistance": {"resistance_ohm": 8.3e8}}}
```

## Interface versioning

`Registrar.API_VERSION` tracks the extension interface version (currently `0`). It stays at `0`
prior to `nanopnp` `v1.0`; any breaking pre-1.0 changes are documented in the release notes with
migration instructions, so pin the compatible `nanopnp` version in your package's `dependencies`.
Starting from `v1.0`, `API_VERSION` increments on breaking changes and remains unchanged for
additive updates. Always call `registrar.written_for(0)` before calling any other registrar method.

## Strict loading and refusals

Extensions in the `nanopnp.extensions` entry-point group are loaded once per process on first
registry access. If an extension fails to import, raises an exception, collides with an existing
name, or targets the wrong API version, `nanopnp` refuses to run (exit code `3`) rather than
silently skipping it—ensuring a simulation never runs with a missing physics term:

```text
The extension my-terms 0.1.0 (my_terms = my_terms:register) was refused: InvalidValueError: The extension is written for extension interface 1, and this nanopnp provides 0.
```

`nanopnp env` still prints diagnostic environment details before exiting so you can identify and
fix or uninstall the broken extension.

## Provenance and cache keys

Every registered extension is tracked by package name, package version, and a bytecode/data digest
of its registered callables and classes. Runs record all active extensions under
`inputs.extensions` and active physics terms under `solver.terms`, and include extension digests in
cache keys so cached artefacts are never reused across modified extension code.

Because bytecode digests do not inspect external helper functions or module globals called by your
callable, **bump your extension's package version** whenever you modify shared helper code so
cached solves and meshes invalidate cleanly.

During `nanopnp reproduce`, missing extensions cause an immediate refusal; version or digest
differences are flagged alongside environment differences (and treated as failures under
`--strict-environment`), while the reproduced numerical outputs decide agreement.
