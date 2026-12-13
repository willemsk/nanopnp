# Code review wp7.07: the library's shape

2026-12-03 · PR #707, head `8d97811` with the land's `7e72163` on base `a050c54` · scope: the package's diff,
`git diff a050c54...7e72163` (148 files), items 1 to 10, item 10 being REV-7.18-2 pulled in. It was reviewed against
the plan [`docs/plans/phase-7/wp7.07-the-librarys-shape.md`](../plans/phase-7/wp7.07-the-librarys-shape.md) and
against QR-13, QR-14, QR-15, FR-25, FR-27, FR-40, MOD-08, VER-60, VER-61, VER-62, VER-64, VER-65, VER-66, VER-93 (c),
RUL-7.07-1 to RUL-7.07-4, §2.7, §5.1, §5.3.1, §5.3.2, §5.3.5, §5.5, §8.4.4 and §8.2.13 N1 · reviewer:
`np-reviewer`, Opus 5.5 at high effort. The session's `/code-review` hunt (3 findings, run on `7e72163`) was input ·
status: completed.

Tests run after the fixes: `test_corrections`, `test_electrolyte`, `test_extensions`, `test_registry` and
`test_stages`, all in `tests/tier1`: 92 passed. A check by hand found two more things. Sixteen threads resolving
`willems2020_nacl` first all succeed. `create("typo", "viscosity")` carries the case path
`electrolyte.corrections.viscosity.model` alone. The commit hook ran Tier 1. No `gate.sh run`, `--nightly`,
benchmark or sweep was run. Line numbers are from the reviewed head.

## Findings

1 to 3 are the hunt's findings, in its order. 4 and 5 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/materials/models.py:168` | Axis 3 (a gate that returns a wrong answer). `_resolve` caches a shipped file's builder with `CORRECTION_MODELS.register`, and `register` refuses a name already taken. The old code assigned to a dict, so a second write did no harm. Two threads that resolve one file for the first time can both see no entry, and the second is then refused with "correction model … is already registered". The workbench runs `physics_tools`' chart through `run.io_bound` beside the UI thread, so this can happen. Confirmed | Fixed (`96d1c28`). The file branch looks again and registers under a module lock, so a second thread finds the first's builder. The registry and its `scoped()` isolation in the tests are unchanged |
| 2 | Nit | `src/nanopnp/materials/models.py:170` | Axis 2 (§5.5; QR-14). The unknown-name refusal now carries the registry's `case_paths`, which are all five `electrolyte.corrections.<p>.model`. A caller that highlights `case_paths` would mark every correction field. The schema's `_check_installed` refuses a case's unknown name first, with its own path, so this path is reached only through `models.create` called directly. Confirmed | Fixed (`96d1c28`). `_resolve` takes the property and raises with `electrolyte.corrections.<property>.model` alone. The message is the registry's |
| 3 | Nit | `changelog.d/wp7.06.md:8`, WP7.06's plan, lines 4–13 and D7 | Records, outside this diff (WP7.06 merged before the base). The release note says each number moved into the library has a Tier 1 test that imports no `gui` module. The plan's summary says the scales, the cuts and the bars are tested in `test_figures.py` and `test_mesh_quality.py`. `28ed8df` dropped those tests as outside the test scope, and `git grep` finds no test of `map_scale`, `ColourScale.reach`/`full`, `axial_cuts`, `quality_histogram` or `in_band`. Confirmed | Fixed (`96d1c28`). The note and the summary now say which numbers have a test. The scales, the cuts and the bars are display rules checked at review. D7 records the drop. The tests stay dropped: putting them back would reverse WP7.06's review |
| 4 | Nit | `src/nanopnp/core/stages.py:526` | Axis 1 (§8.4.2: a comment where the code cannot say why). Moving the registrations onto `STAGES.register` dropped the comment "No extra: inputs.pqr runs without PDB2PQR, imported only when the stage protonates". Without it, the missing `extra=` beside `structure`'s looks like an oversight. Every other comment moved. Confirmed | Fixed (`96d1c28`): restored |
| 5 | Nit | `changelog.d/wp7.07.md:25` | Records. The note lists "the solve, charge, field, QoI and report stages" as refusing a missing input. No stage is named `field`: `FieldStage` is stage `charge`. Confirmed | Fixed (`96d1c28`) |

The fix commit is `96d1c28` (`fix: close the review gaps in the library's shape`), and this report is its own
commit. No test is outside the test scope, so nothing was dropped:

- `test_registry.py` tests a core mechanism. Every registry relies on its taken-name and unknown-name refusals,
  `admit`, `found`, `options`' `first` (the `none` that `check_document` admits for a steric or correction model,
  though it is no member), `order` (the walk's order), the door's loading and `scoped`.
- `test_extensions.py`'s two FR-25 tests guard the manifest. A registry with a door that `REGISTRIES` missed would
  leave an extension out of the manifest and the keys. The tests find every module-level `Registry(…, door=…)` by
  syntax tree and select each door's registration at its path.
- `test_stage_conformance.py`'s two new tests are FR-27's and VER-64's. Each stage handed less refuses with
  `require`'s own wording. `Session.inputs` keys the solve as `Session.run` builds it, on a supplied and a
  generated mesh, and writes no `runs/`.
- `test_names.py` and `test_qoi_stage.py` add VER-93 (c)'s rows.

## Checked and found true

- **The stages (D3; FR-27; VER-64).**
  - `SolveStage._prepare` requires `mesh` and `materials`, and requires `charge` where the case supplies a charge or
    `eps_r`. Otherwise it reads `charge` with `upstream.get`, after `require_charge_artefact`.
  - `FieldStage._prepare` requires `mesh`. `QoIStage._prepare` and `ReportStage._hashes` require `case` and
    `solve`.
  - Nothing constructs `MeshStage`, `MaterialsStage`, `FieldStage` or `SolveStage` inside a stage.
  - `mesh/stage.py`'s `MeshStage` is the old class line for line, less its two deferred imports of
    `mesh.generate`. Those are now at module scope.
  - `stage_inputs` builds each stage of `selected_stages(...)[:-1]` through `_build_stage`, which is `_walk`'s old
    loop body moved unchanged. It removes its scratch as `run_document` does.
  - The tests that reached a stage's own build now take `stage_inputs` and keep their assertions. The two tests
    of the removed builds went, as D8 says. The VER-29 test now hands every input but `charge`, so it still
    reaches the charge refusal.
- **The registries (D4, D5; QR-14; MOD-08).**
  - Each registry's `admit` holds its old `register_*` checks: the model's three, `sparsecholesky`, steric `none`,
    the output's needs, and the stage's input, optional-input and weight checks.
  - `rejection` and `check_solver` read `SOLVERS`.
  - `registry_options` returns what each path returned before, `none` first for the steric and correction paths.
  - `check_document` refuses the same values at the same paths. The solver's NUM-21 reason is kept.
  - `_extensions` returns the same set, sorted by `(kind, name)`.
  - `Registrar`'s doors keep their signatures, but `output` gains `keys` (RUL-7.07-2).
- **The project (D1, D2; RUL-7.07-1).**
  - Every method of the old `Project` was compared with its new home by syntax tree. Each body is the old one with
    `self._root`, `self._file` and `self.path` read through `ProjectFolder`, and with the cross-part calls made
    through the part (`studies.case`, `models.build_case`, `runs.of`).
  - `create` now constructs before it writes, which has no side effect.
  - The changelog's table of old and new names matches the parts' methods.
- **The record's numbers (D9; RUL-7.07-2; VER-93 (c)).**
  - `ALWAYS_KEYS` is the old `_ALWAYS` with `indicator_band_nm`. No `summary()` of `QuantitiesOfInterest` writes
    `indicator_band_nm`, so copying the kept keys after the band cannot overwrite it.
  - The four extractors state the keys they write. `_force` writes `analyte_force` and `extension_shell_nm` only.
  - `RunData._numbers` reads only the record's top-level finite numbers. Those are `ALWAYS_KEYS` together with the
    selected outputs' keys, so resolution reserves every symbol a later read would refuse.
  - `field_names` seeds `owners` with the numbers' symbols, so a clash names the key and gives the
    `physics.names` hint.
  - An output can neither state an `ALWAYS_KEYS` key nor write a key beyond its own, so stage 11's old overwrite
    check is covered.
- **Versions (RUL-7.07-3, RUL-7.07-4).**
  - `API_VERSION` is 0. `written_for(0)` appears in `tests/conftest.py`, `tests/tier2/test_installed_package.py`
    and twice in the guide. The guide's refusal reads `interface 1; this nanopnp provides 0`.
  - `FunctionStage.schema` is `nanopnp/stage/<name>/v0.8`.
  - `nanopnp/hash/v1` and the charge stage's tags are untouched.
  - §2.7, §5.5 and `.claude/rules/python.md` say the same.
- **Constraints.**
  - `physics/` gains no backend construct and no second weak form (QR-13): its diff is the registries alone.
  - `physics/steric.py`'s new import of `materials.electrolyte` uses an existing `physics → materials` edge.
  - No `gmsh` import or dependency is added (CON-10, CON-12).
  - The six part classes join `PUBLIC` and `API_SECTIONS`.

## Not assessed

- Tier 2 and VER-62's walks at 10⁻⁸, which the land runs.
- The workbench in a browser after item 7's 120 renamed calls. They were read and are covered by the GUI tests that
  item 7's done-criterion ran.
- `docs/guide/python.md` imports `nanopnp.core.stages.create`, a name outside `nanopnp.PUBLIC`, to invoke a stage on
  `Session.inputs`. No clause makes `create` internal, as §5.5 does `STAGES.register`, and the guide already imports
  from `nanopnp.core.errors`. Whether stage invocation gets a public name is Phase 8's API question, not a defect
  here.
