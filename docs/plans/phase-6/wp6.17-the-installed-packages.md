# WP6.17 — The installed packages

**Status: draft, two decisions with the author (D4, asked again with each option's consequences; D6, answered
and put back once on a corrected fact); not yet a plan.** Written 30 November 2026 by Fable 5.2
at high effort, on the code at `b274836`. Inherits §8.2.53 BC5, §8.2.62 BL8, §5.5's NOTE on an installed package,
REV-67, [WP6.12](wp6.12-a-model-as-a-list-of-terms.md)'s registered lists of terms and the test scope (§8.2.13
N1). Its last commit on `main` takes `v0.7.0-alpha.17` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.17 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

*Draft; the second planning step rewrites it on the author's two answers.*

**What changes.** Somebody else's Python package can add to the program without editing it. The package names
one function in its installation data; the program calls it the first time it needs to know what is available,
and hands it one object through which it adds a physics model, a term of the equations, a solver or a mesher.
The command line, the workbench and a script then offer the same additions. A run that uses one names the
package, its version and what it added in the run's record, and a term that brings no test against a known
answer is marked as unverified there and beside the equations. A package that fails to load stops the program
with its name: it is never skipped. Two names leave the public Python interface for the one object.

**Cost.** About 1 session carried, 3 to 4 agent hours and 5 times you act. Every push's checks grow by about
20 seconds.

**What could go wrong.** A broken package blocks every command until it is removed; the message names it. A
package edited without a new version could be served an old stored result, so the stored result is also keyed
by the code the package handed over.

**Your call.** Whether a script may add a model without being installed as a package, and whether the
unverified mark covers the program's own terms. *Recommendation:* installed packages alone, and the mark on
their terms alone.

## Execution brief

Scope: the registrar and its doors; the discovery of the group `nanopnp.extensions` and its refusal; a term
added to a coupled model's list; the record of each registration in the manifest and the solve key; the
unverified mark; `nanopnp.PUBLIC`; QR-14 and §5.5; the reference of registered terms.

It discharges BC5's package, BL8, REV-67, Phase 6's criterion 6 and open decision 24. It claims **VER-85**, new
in §7.3, amends QR-14, §5.5's NOTE, §5.3.3's Inputs row and Appendix A's FR-40, FR-25 and QR-14 rows. FR-40,
FR-25, FR-20 and QR-12 bind it; ADR-005 and CON-07 constrain it (the standard library reads the group). No
`IF-`, no open `OPN-`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The registrar's doors** | `pipeline/registrar.py:Registrar`, one object per extension, with eight doors: `model`, `variant`, `correction_model`, `steric_model`, `stabilisation`, `solver`, `mesher`, `output`. Each calls its registry's own function and records the kind and the name under the extension. `nanopnp.PUBLIC` gains `Registrar` and loses `register_model` and `registered_models`; the kernel's records are imported from `nanopnp.physics.kernel` and `nanopnp.physics.terms`, not yet public. **Not** a door for a stage (`Session.register_stage`, §8.2.23 Y10), a charge form (no case key names one) or a pore shape (no registry) | BL8; REV-67 names the backend registries; F4. Each door's key is a case key, so a run's use is read from its case. Decided by the plan |
| **D2 Discovery and refusal** | `core/extensions.py:load()` reads the group once a process; every read of a registry calls it first. A failure to import, to call or to register, a name already taken among them, raises `ExtensionLoadError` naming the package, its version, the entry point and the cause. The failure is kept: every later read raises it again, and `nanopnp env` prints it. Its exit code is the case refusal's | §5.5's NOTE; QR-12: a run that lacks a term is a plausible wrong answer. Decided by the plan |
| **D3 How a term reaches a case** | `registrar.variant(name, of=<a coupled model>, add=<terms>)` registers a model: the named model's list with the terms appended, its declaration with `strategies=("none",)`. A case selects it by `physics.model`. A term brings a display record, or is refused. **Not** a case key that adds a term to a model | §5.4.4: a model is a list of terms and a variant a difference; §6.5: the ladder ends at named models; composing in a case is Phase 8's tool (BC6). Decided by the plan |
| **D4 A script** *(the author's)* | *Recommended:* an installed package alone registers; a script cannot, and the guide carries a two-file package to copy. *Or:* `nanopnp.extend(function)`, recorded with the function's code digest and no version, seen by that process alone | Open decision 24; BL8 left it here. The author asked for each option's consequences, 30 November 2026; asked again with them. To be ruled |
| **D5 The record, the manifest and the key** | Each registration is recorded as kind, name, package, version and the code digest of the functions handed over. `resolve` lists those a case uses in `ResolvedCase.extensions`; `provenance` names them under `extensions` only where there is one, so the solve key takes them and no key of a run without an extension moves. The manifest's Inputs group names the same under `extensions`, absent where none is used. `nanopnp env` lists every extension loaded | §5.5's NOTE; FR-25; QR-08. The version alone would serve a stored result to an edited editable install. Decided by the plan |
| **D6 The unverified mark** *(the author's)* | `KernelTerm.verified_by`, a `VER-` identifier or a manufactured solution's name. *Recommended:* the mark is for a term an extension brings: blank, it is `unverified` in the manifest, in `nanopnp env` and beside its name in the workbench's equations. *Or:* every term states its case, the shipped ones too | §5.5's NOTE says "a term". The author chose "Added terms only (Recommended)", 30 November 2026, on a reason this draft had wrong: no table traces a shipped term to its test (*Grounding*, D6). Put back once for confirmation; recorded when confirmed |
| **D7 The benchmark** | VER-85, Tier 2, in `tests/tier2/test_installed_package.py`: a fixture distribution written into a temporary folder, found by a fresh process through `PYTHONPATH`. Its term adds half the migration drift again to `pnp`; on VER-17's pore the conductance is within **2 %** of 1.5 times VER-17's closed form. The run's manifest names the package, its version, the model and the term's case. A second distribution whose function raises is refused by name and version, with a non-zero exit. The loader's mechanism is Tier 1 | Criterion 6. A term left out is a 33 % miss. VER-17's tolerance and sizes. Decided by the plan |

### Grounding

Verified at `b274836`. *Draft: the second step adds what its rulings change.*

**D1**

- Eight process-wide registries take a registration: `physics/registry.py:register_model`,
  `materials/models.py:register`, `physics/steric.py:register_steric_model`, `physics/stabilisation.py:register`,
  `numerics/linear.py:register_solver`, `mesh/meshers.py:register_mesher`, `post/outputs.py:register_output`,
  `charge/fields.py:register_form`. `core/stages.py:register` is internal (Y10).
- `pipeline/checks.py:registry_options` and `check_document` read seven of them by case path: `physics.model`,
  `numerics.mesh.backend`, `numerics.stabilisation`, `numerics.linear.solver`, the steric model, the correction
  models and `outputs`. A charge form is named in a field document, not in the case.
- `pipeline/` already imports each of the seven's subpackages (`docs/project/modularity-layering.yaml`), so
  `pipeline/registrar.py` adds no edge. `pipeline/extension.py` is the stage of one's own and holds
  `code_digest`.
- `core/public.py:PUBLIC` names the two functions; `src/nanopnp/__init__.py` repeats them under
  `TYPE_CHECKING`; `cli/reference.py` renders `PUBLIC` into the API reference. No test outside
  `tests/tier1/test_model_interface.py` calls `register_model`, and it calls `registry.register_model`.

**D2**

- Nothing in `src/` reads an entry point; `pyproject.toml` declares `[project.scripts]` alone.
- A folder on `PYTHONPATH` holding `fixture_ext.py` and `nanopnp_fixture_ext-1.2.3.dist-info/` with `METADATA`
  and `entry_points.txt` is found by `importlib.metadata.entry_points(group="nanopnp.extensions")` in a fresh
  process: `entry.dist.name` is `nanopnp-fixture-ext`, `entry.dist.version` `1.2.3`, and `entry.load()` returns
  the function. Planning ran it.
- The registries' reads: `physics/registry.py` `registered_models`, `_registration` and `solves_transport`;
  `materials/models.py` `registered_models` and `_resolve`; `physics/steric.py` `registered_steric_models` and
  `steric_form`; `physics/stabilisation.py` `registered_stabilisations` and `create`; `numerics/linear.py`
  `registered_solvers` and `create_solver`; `mesh/meshers.py` `registered_meshers` and `create_mesher`;
  `post/outputs.py` `registered_outputs`, `output` and `provided`.
- `core` names `nanopnp.pipeline` in a string today (`PUBLIC`), a `string` edge the layering record holds, so
  `load()` importing `nanopnp.pipeline.registrar` by name adds none.
- An extension that reads a registry while it registers, as `variant` does, enters `load()` again: the guard
  returns at once while a load is in flight.
- `core/errors.py:EXIT_CODES` maps a class by `module:name`; `nanopnp.post.forces:ExtensionError` is taken, for
  the forces' extension field.
- `api/sweep.py` starts its workers with `spawn`: each worker is a fresh process and loads the group itself.

**D3**

- `physics/registry.py:coupled_builder(name, terms, flow=, classical=)` builds `CoupledModel` from a list;
  the three coupled registrations differ in those two arguments alone. The single-field builders take no list.
- `register_model` refuses `default_ladder` for a name outside `LADDER_TARGETS`.
- `CoupledModel._in_force` raises for a term with no display record, and holds a term in force when no switch
  record governs its name.
- `physics/coupled.py:coupled_slots` fixes the slots: a new term adds to a slot family that exists, by a
  contribution, a drift or a force. `kernel.wind` and `force_density` sum over `context.terms`, so the
  stabilisation, the indicator current and the forces read a new drift or force with no change.
- `tests/tier1/test_model_interface.py` runs a list registered under a new name from a case file to stage
  twelve (VER-56), with `case_text` and a mesh written by `write_msh41`.

**D4**

- `core/public.py:PUBLIC` holds `register_model` today: a script that calls `nanopnp.register_model(name, builder,
  declaration)` has its model accepted by `resolve` in that process. `ResolvedCase.provenance` names the model by
  name, so neither the manifest nor the solve key holds anything of its code. No file under `examples/` or
  `docs/guide/` calls it.
- `pipeline/checks.py:check_document` refuses a `physics.model` that is not registered, naming it: a process that
  did not see a script's registration refuses the case and solves no other model.
- `api/sweep.py:_pool` starts its workers by `spawn`; a worker sees what an entry point registers, and a script's
  registration only where Python runs the script's top level again in the worker, which a notebook's is not
  (Python's rule for `spawn`; not run here).
- `pipeline/extension.py:code_digest` covers a function's bytecode, constants, names, nested code and defaults,
  not a function it calls, a global or a closure (§5.5's NOTE on a stage of one's own).
- `api/session.py:Session.register_stage` is the one door a script has that records its code: for one session,
  replaced by a second registration under its name.

**D5**

- `io/resolved.py:ResolvedCase.provenance` names the model, the solver, the stabilisation and the outputs;
  `solve_provenance` drops `name`, `outputs` and `schema`; `solve/stage.py` keys on it. A wall charge enters only
  where it is set, so that no other key moves: the pattern `extensions` follows.
- `mesh/generate.py` keys a generated mesh on the mesher's own `backend_version`.
- `io/manifest.py:input_group` adds `overrides` and `variables` only where a case has them;
  `pipeline/run.py` calls `build` with `walk.resolved`. `api/reproduce.py:check_environment` compares the
  Environment group key by key, so a record there would read as drift on every reproduction.
- `physics.model`, `numerics.stabilisation`, `numerics.linear.solver` and the steric model are in
  `io/defaults.py:SWITCH_PATHS`: a case that selects an extension's model is listed among the deviations today.
- `cli/workbench.py:_env` prints the environment's lines and takes `--json`.

**D6**

- `physics/kernel.py:KernelTerm` is a frozen dataclass of `name`, `clause`, `display`, `contributions`, `drift`,
  `drift_text` and `force`; `coupled.variant` rebuilds one by `replace`.
- `gui/web/physics_tools.py:draw_equations` writes each term's name and clauses from
  `declaration(name).terms`, the display records.
- `physics/coupled.py` holds 15 `KernelTerm` records, each naming its clause: PHY-03, PHY-04, PHY-05, PHY-07,
  PHY-08, PHY-10, PHY-23, NUM-04, NUM-11 and, for the sources, VER-18. Appendix A's 88 rows are `IF-`, `FR-`, `QR-`
  and `CON-` alone, and §7's tables name four of those nine clauses in a `VER-` row (PHY-04, PHY-08, PHY-23,
  NUM-11). No table maps a shipped term to the test that verifies it.

**D7**

- `tests/tier2/test_access_conductance.py` solves VER-17 by `create("pnp", classical=True, ...)` at `R` 50 and
  100 nm in 8 s together, and holds `maxwell_hall_conductance_S` and `bulk_conductivity_S_m`.
- `examples/02-charged-pore/classical.case.yaml` sets each correction's model to `none`: the case-file form of
  the classical electrolyte.
- `nanopnp run <case> --store <dir> --run-dir <dir>` writes `manifest.json`; the package has no `__main__`, so a
  fresh process calls `nanopnp.cli.main`.

### Work items

*Draft, in dependency order; the second step fixes the list, the executors and the checkpoints.*

- [ ] 1. `core/extensions.py`, `pipeline/registrar.py`, each registry's reads, the refusal and its exit code
  (D1, D2).
- [ ] 2. `registrar.variant` and `KernelTerm.verified_by` (D3, D6).
- [ ] 3. `ResolvedCase.extensions`, the solve key, the manifest's Inputs group, `nanopnp env` (D5).
- [ ] 4. VER-85 and its fixture distribution (D7).
- [ ] 5. The workbench's mark; `PUBLIC`; QR-14, §5.5, §5.3.3, Appendix A; the reference of registered terms;
  `docs/project/physics-models.md`; the changelog note; the knowledge note; REV-67 `fixed`.

### Out of scope

- A door for a charge form, a stage and a pore shape (D1): an open item of this package, its owner the phase
  that gives each a case key or a registry.
- An extension's model on NUM-18's ladder (§6.5).
- The kernel's records as public names: Phase 7, the library's foundations (BC7).
- The composer's tool: Phase 8 (BC6).

### Open questions

D4, asked again with each option's consequences, and D6, put back for confirmation, both on 30 November 2026.
