# WP6.17 — The installed packages

**Status: delivered, 30 November 2026.** An installed package registers through `nanopnp.Registrar`, found once
a process by the entry-point group `nanopnp.extensions`, its function declaring the interface's version 1 before
its eight doors; a failed or mismatched extension is refused by package and version, exit 3 (QR-12; QR-14). A run
names each registration it selects under the manifest's `inputs.extensions`, whose digest keys the solve, and lists
each term in force with its case under `solver.terms`; the workbench and the reference of terms mark the three
unverified ones (FR-25; FR-45). VER-85 holds at 0.155 % from 1.5 times VER-17's closed form, in fresh processes
([the test](../../../tests/tier2/test_installed_package.py)). `nanopnp.PUBLIC` trades `register_model` and
`registered_models` for `Registrar`. REV-67 is fixed; REV-6.17-1 to REV-6.17-4 stay deferred to Phase 7. Live: a
break of the extension interface raises `Registrar.API_VERSION` (`.claude/rules/python.md`). Written 30 November
2026 by Fable 5.2 at high effort, on the code at `b274836`. Inherits §5.5's NOTE on an installed package,
[WP6.12](wp6.12-a-model-as-a-list-of-terms.md)'s registered lists of terms and the test scope (§8.2.13 N1). Its
last commit on `main` takes `v0.7.0-alpha.17` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.17 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** Somebody else's Python package can add to the program without editing it. The program hands
the package one object, through which it adds a physics model, a term of the equations, a solver or a mesher.
The command line, the workbench and a script then offer the same additions, and a run that uses one records
the package and its version. As you ruled, the package says which version of that object it was written for;
another version is refused by name. A script alone adds nothing; the guide gives two files to copy. Every term
of the equations, the program's own too, says which test against a known answer proves it; one with none is
marked unverified in the run's record and beside the equations. Three of the program's own have none, one
of them on by default, so every standard run carries one mark.

**Cost.** About 1 session carried, 3 to 4 agent hours and 5 times you act. Every push's checks grow by about
20 seconds.

**What could go wrong.** A broken package, or one written for another version, blocks every command until
removed or updated; the message names it. That version protects only if it is raised whenever the object
changes: review holds that, no test. An edited package could be served an old stored result, so results are
keyed by its code too. The mark on a standard run may read as a fault; it stops nothing.

**Your call.** Should a package also add a pore shape now? Your earlier ruling lists shapes; the program keeps
no list of them. *Recommendation:* not now; it is an open item.

## Execution brief

Scope: D1 to D8.

It discharges §8.2.53 BC5's package, §8.2.62 BL8, RUL-6.17-1 to RUL-6.17-3, RUL-6.17-4's check, REV-67, Phase
6's criterion 6 and open decision 24.
It claims **VER-85**, new in §7.3, and builds FR-45's mark; the build amends QR-14 and §5.3.3's Inputs and
Solver rows. FR-40, FR-25, FR-20 and QR-12 bind it; ADR-005 and CON-07 constrain it. No `IF-`, no open `OPN-`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The registrar's doors** | `pipeline/registrar.py:Registrar`, one object per extension, eight doors: `model`, `variant`, `correction_model`, `steric_model`, `stabilisation`, `solver`, `mesher`, `output`. Each digests what it is handed, calls its registry's own function and records the registration. `nanopnp.PUBLIC` gains `Registrar` and loses `register_model` and `registered_models`. **Not** a door for a shape, a charge form or a stage (REV-6.17-1). Its own signatures name no ion or species; a registry's or the kernel's assumptions of an electrolyte stay, listed in REV-6.17-4 | BL8; REV-67; F4. Each door's key is a case key, so a run's use is read from its case. The signatures: ruled by the author, RUL-6.17-4; the rest decided by the plan |
| **D2 Discovery and refusal** | `core/extensions.py:load()` reads the group once a process; every read of a registry calls it first. A failure to import, to call or to register raises `ExtensionLoadError` naming package, version, entry point and cause. The failure is kept: every later read raises it, `nanopnp env` prints it, every command exits 3 | §5.5's NOTE; QR-12. Decided by the plan |
| **D3 How a term reaches a case** | `registrar.variant(name, of=<a coupled model>, add=<terms>)` registers a model: the named model's list with the terms appended, `strategies=("none",)`. A case selects it by `physics.model`. A term with no display record is refused. **Not** a case key that adds a term | §5.4.4; §6.5; composing in a case is Phase 8's (BC6). Decided by the plan |
| **D4 A script** | An installed package alone registers; `docs/guide/extensions.md` carries a package of two files to copy, installed in editable mode | Open decision 24. Ruled by the author, RUL-6.17-1 |
| **D5 The record and the keys** | A registration is recorded with a digest of the code handed over. `resolve` lists those a case selects in `ResolvedCase.extensions`; `provenance` and the manifest's Inputs group name them under `extensions` only where there is one, and a generated mesh's recipe takes its mesher's digest, so no key of a run without an extension moves | §5.5's NOTE; FR-25; QR-08: the version alone would serve a stored result to an edited editable install. Decided by the plan |
| **D6 Each term's case** | `KernelTerm.verified_by`, text, on every record: the shipped ones as *Implementation details* lists them, three blank. The manifest's Solver group lists each term in force with its case, `unverified` where blank; the workbench's equations and the reference of terms show the same. The mark refuses nothing | §5.5's NOTE; FR-45. Ruled by the author, RUL-6.17-2; a shipped term's case decided by the plan, by *Grounding*'s rule |
| **D7 The benchmark** | VER-85, Tier 2: a fixture distribution found by a fresh process. Its term adds half the migration drift again to `pnp`; on VER-17's pore the conductance is within **2 %** of 1.5 times VER-17's closed form | Criterion 6. A term left out is a 33 % miss. VER-17's tolerance and sizes. Decided by the plan |
| **D8 The interface's version** | `Registrar.API_VERSION`, 1. An extension's function declares it first, `registrar.written_for(1)`; another version, or none, is refused as D2 refuses, both versions named. §5.5's NOTE says what raises it; review holds that, **not** a test | Ruled by the author, RUL-6.17-3. The call, and no pin of the doors: decided by the plan |

### Grounding

Verified at `b274836`.

**D1**

- Eight process-wide registries take a registration: `physics/registry.py:register_model`,
  `materials/models.py:register`, `physics/steric.py:register_steric_model`, `physics/stabilisation.py:register`,
  `numerics/linear.py:register_solver`, `mesh/meshers.py:register_mesher`, `post/outputs.py:register_output`,
  `charge/fields.py:register_form`. `core/stages.py:register` is internal (Y10).
- `pipeline/checks.py:check_document` checks `physics.model`, `numerics.mesh.backend`, `numerics.stabilisation`,
  `numerics.linear.solver`, the steric model and `outputs` against their registries. `registry_options` offers a
  correction path `none` and the parameter files alone; `materials/models.py:_resolve` takes a registered name
  first, so the door's model resolves, and item 1 adds the registered names to the offer.
  > **Outcome — the schema admits a registered correction model.** `io/case.py:CaseDocument._check_installed`
  refused a correction model that names no file; item 1 admits one an extension registered
  (`_extension_correction`), and the door refuses a name a file already holds.
- `io/case.py` types a pore's `shape` as `Literal["cylinder"]`: a shape is a schema value, with no registry. No
  case key names a charge form, which a field document does; a script's stage is `Session.register_stage`'s.
- `pipeline/` imports each of the seven's subpackages (`docs/project/modularity-layering.yaml`), and each of them
  imports `core` statically, so no row is added. `pipeline/extension.py:code_digest` digests a function's
  bytecode, constants, names, nested code and defaults, and raises `TypeError` for an object with no code. The
  shipped meshers are registered as classes.
- `core/public.py:PUBLIC` names the two functions; `src/nanopnp/__init__.py` repeats them under `TYPE_CHECKING`;
  `cli/reference.py:API_SECTIONS` maps a public name's module to its section. No test names
  `nanopnp.register_model`; `tests/tier1/test_model_interface.py` calls `registry.register_model`.
- The seven functions' parameters are `name` with `builder`, `declaration` or `form`, and `register_output`'s
  keywords `needs`, `extract`, `parameters`, `export` and `refusal`: none names an ion or a species.
  `numerics/linear.py:SolverBuilder` and `mesh/meshers.py:MesherBuilder` take no argument.
- What the doors hand on assumes an electrolyte in these, which REV-6.17-4 lists by `path:symbol`: the
  correction builder's and `StericForm`'s species; `ModelDeclaration`'s `switches`, `coefficients` and
  `transport`; `PhysicsModel.species`; an output's `needs` and `Extraction`; `StabilisationModel`'s two methods;
  and in `physics/kernel.py` `Drift`'s species, `FLUX`, `FORCE` and fields of `Context`, `Side` and `Inputs`.
  `Contribution` and `Build` name none. The six models and D7's fixture read them, so none is removed here.

**D2**

- Nothing in `src/` reads an entry point; `pyproject.toml` declares `[project.scripts]` alone.
- A folder on `PYTHONPATH` holding `fixture_ext.py` and `nanopnp_fixture_ext-1.2.3.dist-info/` with `METADATA`
  and `entry_points.txt` is found by `importlib.metadata.entry_points(group="nanopnp.extensions")` in a fresh
  process: `entry.dist.name` is `nanopnp-fixture-ext`, `entry.dist.version` `1.2.3`, `entry.load()` the function.
  Planning ran it.
- The registries' reads: `physics/registry.py` `registered_models`, `_registration` and `solves_transport`;
  `materials/models.py` `registered_models` and `_resolve`; `physics/steric.py` `registered_steric_models` and
  `steric_form`; `physics/stabilisation.py` `registered_stabilisations` and `create`; `numerics/linear.py`
  `registered_solvers` and `create_solver`; `mesh/meshers.py` `registered_meshers` and `create_mesher`;
  `post/outputs.py` `registered_outputs`, `output` and `provided`. No module outside `gui/` calls one at import,
  and `import nanopnp.cli` imports none of the seven modules; planning ran both.
- `core` names `nanopnp.pipeline` in a string today (`PUBLIC`), a `string` edge the layering record holds.
- `registrar.variant` reads a registry while the load is in flight: the guard returns at once on re-entry.
- `core/errors.py:EXIT_CODES` maps a class by `module:name`; `MissingExtraError`, a wrong installation, is 3.
  `tests/tier1/test_cli.py:test_ver32_classifying_imports_no_exception_module` holds that `import nanopnp.cli`
  imports no module the table names, so `cli/workbench.py` imports `core.extensions` inside `_env` and `_gui`.
- `api/sweep.py:_pool` starts its workers with `spawn`: each loads the group itself.

**D3**

- `physics/registry.py:coupled_builder(name, terms, flow=, classical=)` builds `CoupledModel` from a list; the
  three coupled registrations differ in those two arguments alone. The single-field builders take no list.
- `register_model` refuses a repeated term name and `default_ladder` for a name outside `LADDER_TARGETS`.
- `CoupledModel._in_force` raises for a term with no display record, and holds a term in force when no switch
  record governs its name. `kernel.wind` and `force_density` sum over `context.terms`, so the stabilisation, the
  indicator current, the forces and the manifest's Péclet expression read a new drift with no change.
- `tests/tier1/test_model_interface.py` forbids a model's name as a literal outside `physics/` (VER-56), so the
  coupled models' arguments are kept in `physics/registry.py`.

**D4**

- A script that calls `nanopnp.register_model` today has its model accepted by `resolve` in that process;
  `ResolvedCase.provenance` names the model by name alone. No file under `examples/` or `docs/guide/` calls it.
- `api/session.py:Session.register_stage` records a script's stage by its code digest, for one session.

**D5**

- `io/resolved.py:ResolvedCase.provenance` names the model, the solver, the stabilisation and the outputs, and a
  wall charge only where one is set, the pattern `extensions` follows; `solve_provenance` drops `name`,
  `outputs` and `schema`, and `solve/stage.py` keys on it. `pipeline/case.py:resolve` builds the `ResolvedCase`.
- `mesh/generate.py:sizing_parameters` is a generated mesh's recipe: the backend's name and its `settings()`.
  The mesher's version is recorded beside the mesh and keys nothing.
- `io/manifest.py:input_group` adds `overrides` and `variables` only where a case has them; `solver_group` holds
  the model's name; `pipeline/run.py:_manifest` calls `build` with `walk.resolved`. `Manifest.from_document`
  passes each group through, so a manifest written before reads back and `MANIFEST_SCHEMA` stays.
  `api/reproduce.py` compares the Environment group, the mesh and the input files, and nothing of an extension
  (REV-6.17-3).
- `physics.model`, `numerics.stabilisation`, `numerics.linear.solver` and the steric model are in
  `io/defaults.py:SWITCH_PATHS`: a case that selects an extension's model lists it among the deviations today.
- `cli/workbench.py:_env` prints the environment's lines through `_emit`, which takes `--json`.

**D6**

- `physics/kernel.py:KernelTerm` is a frozen dataclass of `name`, `clause`, `display`, `contributions`, `drift`,
  `drift_text` and `force`; `coupled.variant` rebuilds a record by `replace`, which keeps a new field.
- The six models hold 18 records: 15 in `physics/coupled.py:COUPLED_TERMS` and one each in
  `physics/poisson.py` `PB`, `PB_LINEAR` and `POISSON`, built by `_single`. `terms.py:CLASSICAL` writes
  `Corrections` as `No corrections` for `pnp-ns`.
- The rule: a term's case is a test whose reference is a closed form, a manufactured solution or a published
  value, which assembles the term's own function and fails if the term is left out. `tests/tier2/test_mms.py`
  (VER-18) solves a classical electrolyte with the Borukhov steric flux, the flow, the inertia and the pressure
  constraint; `validation/mms.py:constant_coefficients` refuses a coefficient that varies, so its density is
  constant and it holds neither of PHY-23's terms. `tests/tier2/test_electroosmosis.py` (VER-14) writes its own
  body force. No Tier 2 test with a reference sets `dielectric_gradient_forces`.
- `CoupledModel.terms_in_force` returns the records a built coupled model assembles; a single-field model
  assembles all of `terms`. `registry.case_model(resolved)` builds a model and imports no backend.
- `gui/web/physics_tools.py:draw_equations` writes each term's name and clauses from `declaration(name).terms`.
- `docs/scripts/generate.py:main` writes each generated reference page from a renderer of `cli/reference.py`
  into `rendered`; `mkdocs.yml` lists them under *Reference*. `cli/reference.py` imports `pipeline.checks`.

**D7**

- `tests/tier2/test_access_conductance.py` solves VER-17 by `create("pnp", classical=True, ...)` and holds
  `maxwell_hall_conductance_S` and `bulk_conductivity_S_m`.
- Planning ran VER-17's pore at `R` 50 nm from a case file, its mesh written by `write_msh41(from_ngsolve(...))`
  and named with `groups: {default: interface}`: `pnp` gives 0.154 % from the closed form in 0.7 s, and a
  prototype of the fixture's term 0.155 % from 1.5 times it, the two routes agreeing to 2 × 10⁻¹².
- `nanopnp run <case> --store <dir> --run-dir <dir>` writes `manifest.json` and `run.json`, whose `quantities`
  holds `conductance_S`. The package has no `__main__`: a fresh process calls `nanopnp.cli.main`, which returns
  the exit status.
  > **Outcome — VER-85 measured.** `fixture-pnp`'s conductance, from a fresh process's `run.json`, is 0.155 % from
  1.5 times the Maxwell–Hall form on the plan's mesh, as the prototype gave; the file's four tests, five fresh
  processes, take 6 s ([the test](../../../tests/tier2/test_installed_package.py)). `run.json`'s numbers are the
  canonical encoding's, read through `core/hashing.py:decode_floats`. The two fixture variants share one digest:
  a term's `verified_by` is data, not code, and the model's name keys them apart.

**D8**

- Nothing under `src/` names an interface version, and no registry's function takes one.
- A door removed or renamed fails at the extension's own call, which D2 refuses by name; a pin of the doors'
  signatures catches that alone, so it guards no silent answer and is outside §8.2.13 N1. A door's argument that
  keeps its name and changes its meaning raises nothing: the refusal's test is inside it.
- An extension whose module fails to import, a name it imports having moved, is refused by D2 with the import's
  error before its function can declare: the version's message needs the import to succeed.
- `io/manifest.py:environment` names `nanopnp`'s version among `DISTRIBUTIONS`, which fixes the interface's
  version: a registration's record takes no field for it, and no key moves.
- `.claude/rules/python.md`'s *Restructuring* sends a break of a public name to `CHANGELOG.md`; `Registrar` becomes
  one (D1), read as `nanopnp.Registrar` through `src/nanopnp/__init__.py:__getattr__`.

### Implementation details

**Item 1.** `core/extensions.py` holds `GROUP`, `ExtensionLoadError`, the frozen `Registration` (`kind`, `name`,
`package`, `version`, `entry_point`, `digest`; `summary()` its mapping without `entry_point`) and one state
object under a `threading.RLock`: `load()`, `record(registration)`, `registrations()`, `used(kind, name)` and
`failure()`. `load()` returns at once when loaded or in flight, raises the kept failure, and otherwise takes the
entry points sorted by distribution and name, imports `nanopnp.pipeline.registrar` by name only when there is
one, and calls `entry.load()(Registrar(package, version, entry_point))`. Any exception of an entry becomes the
kept `ExtensionLoadError`: `extension <package> <version> (<name> = <value>) was refused: <cause>`. The state
takes its entry points from a function, so a test builds one with its own. A second record of one kind and name
is refused. `EXIT_CODES` maps the error to 3.

`Registrar.API_VERSION: ClassVar[int] = 1`; the class's docstring says what raises it, as §5.5's NOTE does.
`written_for(version)` raises `ValueError`, `written for extension interface <version>; this nanopnp provides
<API_VERSION>`, unless the two are equal, and then sets `declared`. Each door raises first where `declared` is false: `<door> called before
registrar.written_for(<API_VERSION>)`. `load()` raises after an entry's function returns with `declared` false:
`declared no interface version; its function calls registrar.written_for(<API_VERSION>) first`. Each becomes
the kept error, as any exception of an entry does.

A door's parameters are its registry function's, by name; `variant`'s are `name`, `of` and `add`.

A door's digest is the sha256 of the `code_digest` of each object handed over, in order: a function by itself, a
class by each function of its own `__dict__` in name order, anything else refused. `model` digests the builder,
then each listed term's contribution builds, drift and force; the others their builder, form or `extract` and
`parameters`. Kinds, by the case key that selects them: `model` (`physics.model`), `correction_model` (the five
`electrolyte.corrections.<property>.model`), `steric_model`, `stabilisation`, `solver`, `mesher` and `output`
(each of `outputs`).

**Item 2.** `physics/registry.py` keeps each coupled registration's `flow` and `classical` arguments by name and
gains `coupled_variant(name, of, add)`, which returns `coupled_builder(name, terms, **arguments)` and
`replace(declaration(of), kernel_terms=terms, strategies=("none",))`, refuses another `of` naming the coupled
models, refuses an added term with no display, and keeps the new name's arguments. `KernelTerm.verified_by: str
= ""` is the last field. `coupled.variant` gains `cases`, a mapping of a term's name to its case, applied with
`displays`. The shipped cases:

| Record | Case |
|---|---|
| Poisson; Steric flux; Advection; Momentum; Inertia; Velocity continuity; Body force; Pressure constraint; Sources | VER-18 |
| Nernst–Planck | VER-16 |
| Corrections | VER-03 |
| `No corrections` (`PNP_NS`, by `cases`) | VER-17 |
| Stabilisation | VER-42 |
| Poisson–Boltzmann; Linearised Poisson–Boltzmann; `poisson`'s Poisson | VER-12; VER-13; VER-56 |
| Dielectric decrement; Dielectric-gradient force; Variable density | blank |

`registry.terms_in_force(model)` returns the coupled model's, else `model.terms`.

**Item 3.** `resolve` sets `ResolvedCase.extensions` to `used(kind, name)` over the seven kinds' case values,
sorted by kind and name. `provenance` adds `extensions`, each record's `summary()`, where the tuple is not
empty; `input_group(extensions=)` the same list. `sizing_parameters` adds `extension`, the digest, where
`used("mesher", backend)` is a record. `solver_group(terms=)` adds `terms`, in the model's order, each
`{name, clause, verified_by}` with `unverified` for a blank; `not_run` where none is given. `_manifest` passes
`registry.terms_in_force(case_model(walk.resolved))`. `pipeline/checks.py:registered_terms()` returns each
registered model's `(name, clause, case)` rows. `_env` adds `extensions` to its payload, one mapping a package
with its `registrations`, a model's with `unverified`, the names of its blank terms; one line each,
`extension <package> <version>: <kind> <name>`; then raises a kept failure. `_gui` calls `load()` first.

**Item 5.** The fixture, written by a factory fixture in `tests/conftest.py`:

```python
def _half(context, side, species):
    drift = nernst_planck.migration_drift(context, side, species)
    return None if drift is None else 0.5 * drift


def _term(case):
    shown = Term(
        "Extra migration",
        "PHY-04",
        r"+ \tfrac{1}{2} z_i\, \mu_i\, c_i \nabla \phi",
        joins="Nernst–Planck",
    )
    return KernelTerm(
        "Extra migration",
        "PHY-04",
        shown,
        drift=_half,
        drift_text="0.5 z_i mu_i grad(phi~)",
        verified_by=case,
    )


def register(registrar):
    registrar.written_for(1)
    registrar.variant("fixture-pnp", of="pnp", add=(_term("VER-85"),))
    registrar.variant("fixture-pnp-unverified", of="pnp", add=(_term(""),))
```

The case: `tests/tier1/test_model_interface.py:case_text`'s layout at `concentration_M: 1.0` and `bias_V: 0.025`,
with `corrections:` setting `diffusivity`, `mobility`, `permittivity` and `steric` to `{model: none}`, `physics:
{model: fixture-pnp, flow: false, variable_density: false, inertia: false, solid_permittivities: {membrane:
2.0}}`, `outputs: [current]`, and the mesh of `mesh_cylinder_pore(CylinderPore(2.0, 13.0, 50.0), maxh_nm=50/12,
wall_h_nm=0.5)`. The process: `[sys.executable, "-c", "import sys; from nanopnp.cli import main;
sys.exit(main())", "run", ...]` with `PYTHONPATH` set to the fixture's folder.

**Item 6.** `draw_equations` writes each shown term's case after its clauses, and `unverified` in a label of
class `term-unverified`, by name from `declared.kernel_terms`. `cli/reference.py:render_terms_reference()`
writes `reference/terms.md` from `registered_terms()`, one table a model; `mkdocs.yml` lists it after *Python
API*. `docs/guide/extensions.md`, listed after *The Python interface*, holds the two files, whose function
declares the version first, the doors, the interface's version and what raises it, the refusal, the record and
the digest's limits: a global, a closure and a called function are not keyed. A package that needs a door added
later states the `nanopnp` it needs in its own dependencies.

**Item 7.** `.claude/rules/python.md`'s *Restructuring* gains: a break of the extension interface raises
`Registrar.API_VERSION` (§5.5) and the guide's call.

The check of RUL-6.17-4: read `Registrar`'s signatures and `Registration` as built against REV-6.17-4. Rename a
parameter or a field of theirs that names an ion, a species or an electrolyte. Add to the item's list, by
`path:symbol`, whatever else of an electrolyte an extension is handed and the list lacks. The item stays
`deferred`: Phase 7's plan reads it. The review holds the check, no test.

### Work items

- [x] 1. `core/extensions.py`, `pipeline/registrar.py` without `variant`, the reads of the seven registries,
  `core/errors.py`, `registry_options` (D1, D2, D8); done when `tests/tier1/test_extensions.py`,
  `tests/tier1/test_layering.py` and `tests/tier1/test_cli.py` pass. **Executor:** main
- [x] 2. `coupled_variant`, `registrar.variant`, `KernelTerm.verified_by` and the shipped cases,
  `terms_in_force` (D3, D6); done when `tests/tier1/test_extensions.py`, `tests/tier1/test_kernel.py` and
  `tests/tier1/test_model_interface.py` pass. **Executor:** main
- [x] 3. `ResolvedCase.extensions`, the keys, the manifest's two groups, `registered_terms`, `nanopnp env`,
  `_gui` (D5, D6); done when `tests/tier1/test_extensions.py` and `tests/tier1/test_manifest.py` pass.
  **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. VER-85 and the fixture's factory (D7); done when `tests/tier2/test_installed_package.py` passes.
  **Executor:** main
- [x] 6. The workbench's mark, the reference of terms, the guide's page, `nanopnp.PUBLIC` and
  `src/nanopnp/__init__.py`, `docs/project/physics-models.md` (D1, D4, D6, D8); done when the code and review say
  so and `uv run just docs` passes. **Executor:** main
- [x] 7. QR-14, §5.5's NOTE without its last sentence, §5.3.3's Inputs and Solver rows, Appendix A's FR-25,
  FR-40, FR-45 and QR-14 rows, `docs/design/kernel.md`'s section, `changelog.d/wp6.17.md` with the break of
  `PUBLIC`, the knowledge note and its log note, `.claude/rules/python.md` (D8), REV-67 `fixed`, REV-6.17-4's list
  (D1); done when the land's push gate passes. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Asserts, and how it gets its object | Oracle and tolerance |
|---|---|---|---|---|
| `tests/tier1/test_extensions.py` | 1 | QR-14, QR-12 | On a state built with the test's own entry points, each raises `ExtensionLoadError` naming package, version and entry point, again at a second `load()`: an entry that fails to import; a function that raises, registers a taken name, hands over an object with no code, declares `API_VERSION + 1` (both versions named), calls a door before declaring, or returns with none declared. With the module's state replaced by a failed one, each of D2's sixteen reads raises it. Two reads read the entry points once, and a registrar that reads a registry returns | Exceptions and counts |
| the same | 1 | FR-25, QR-08 | With a record of kind `model` for `pnp` put into the state: `resolve` of `case_text` lists it, `provenance` holds it, and another digest gives another `solve_provenance`; a record the case does not select is not listed; with none `provenance` has no `extensions`. An edited function body or method changes a door's digest; a `functools.partial` is refused | Equalities |
| the same | 1 | FR-45 | Every registered model's `{term: verified_by}` equals the test's table. Example 01 walked to `case` lists `epnp-ns`'s terms in force in `solver.terms`, `Variable density` as `unverified`, neither of PHY-23's terms present | Equalities |
| `tests/tier1/test_model_interface.py`, `tests/tier1/test_exclusion_shell.py`, kept | 1 | VER-56, VER-59 | The six models' stage-ten keys and the golden mesh key: no key moves without an extension | Their pins |
| `tests/tier2/test_installed_package.py` | 2 | VER-85, FR-40 | In fresh processes that find the fixture by `PYTHONPATH`: (a) `fixture-pnp`'s conductance from `run.json`; (b) its manifest names the distribution, version, kind, name and a 64-digit digest under `inputs.extensions`, and `solver.terms` gives `Extra migration` as `VER-85` and each term of `pnp` its case; `fixture-pnp-unverified`'s gives `unverified`; (c) `nanopnp env --json` lists both registrations; (d) with a second distribution whose function raises, `run` and `env` exit 3 naming it and its version, and no run directory is written | (a) within 2 % of 1.5 times `maxwell_hall_conductance_S` (§7.3's NOTE on VER-85); the rest equalities |

Command: `uv run pytest tests/tier1/test_extensions.py tests/tier2/test_installed_package.py`.

### Out of scope

- A door for a shape, a charge form and a stage: REV-6.17-1, Phase 7's library foundations (BC7).
- An analytic case for each of the three unverified terms: REV-6.17-2, Phase 7's ledger package (FR-45; BC9).
- A reproduction that compares a manifest's extensions with those loaded: REV-6.17-3, Phase 7's plan.
- An extension's model on NUM-18's ladder: §6.5 ends it at named models; no package owns it.
- N1's rewording: REV-6.17-4, Phase 7's plan.
- The kernel's records as public names: Phase 7 (BC7).
- The composer's tool: Phase 8 (BC6).

### Open questions

None.

## Outcome

**Review.** [The report](../../code_reviews/wp6.17.md), head `8217fb9` on base `097d6ac`: ten hunt findings and one of
the reviewer's own. Ten fixed in `66e4229` and `d11af24` (the extension digest now covers property bodies, class
constants, inherited methods and keyword-only defaults, and is the same in every process; a mesh is re-keyed by the
registration's version; the equations pane keys a term by its display name; a run's directory is keyed by the
extensions it selects; a malformed distribution is refused as `ExtensionLoadError`; a refused variant leaves no
entry; an installed package's registrations record into its own state; the unknown-correction-model refusal names
the installed ones), one test dropped outside the test scope, one hunt finding refuted (`_manifest` builds every
case's model), none left. The plan's implementation details still describe the first class digest.

**Measured cost** against the In brief's estimate of 1 session, 3 to 4 agent hours and 5 touches (`usage.py --label
carry`, no `--since`): 1 session, 10 sub-agents, 3.9 agent hours, 6 touches; claude-fable-5-2 0.34 M out, 35 M cached,
claude-opus-5-5 0.23 M out, 49 M cached, claude-sonnet-5-5 0.00 M out, 0 M cached.
