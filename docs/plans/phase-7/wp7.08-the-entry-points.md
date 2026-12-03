# WP7.08 — The entry points

**Status: draft; three decisions are with the author (D1, D2, D4).** Drafted on 3 December 2026 on the code at
`4e19fd5`, under `/np-carry`, by Fable 5.2 at high effort. It inherits WP7.07's `core.registry.Registry` and
`pipeline.checks.REGISTRIES`, and WP6.17's registrar.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** An installed package can add three more things without editing the program: a pore shape, a
charge form and a step of the pipeline. A shape is a short function that returns the pore wall as a list of
points; the program draws the rest, names every surface, and meshes and checks it like the cylinder. A case
names the shape and its numbers, so a cone runs from a case file. A package's charge form is used as today,
through a field file; its step runs after the program's own, in every run. Each run records the packages it
used, and a reproduction says when one has changed. Cylinder cases and their numbers do not change.

**Cost.** One carried session, four to seven agent hours; your touches are three answers and two merges.

**What could go wrong.** A shape drawn wrongly could still run: an outline that leaves the membrane or crosses
itself is refused, and a test solves a cone against its formula, which a cylinder misses by thirty percent. A
cylinder's stored results could be lost: a test holds their identifiers. An installed step that fails stops
every run until its package is removed; the refusal names it.

**Your call.** What does an outside shape hand over, the wall's outline or the whole drawing?
*Recommendation:* the outline; the program names the wall, so its charge cannot be missed. Where do a shape's
numbers go in the case file? *Recommendation:* a parameters block under the pore; no existing file changes. Is
a charge form recorded from its field file, or written in the case? *Recommendation:* from the field file; no
format grows.

## Execution brief

**Scope.** Three doors on the registrar, each recorded in the manifest (RUL-P7.1-2; REV-6.17-1): a pore shape
behind `geometry.pore.shape`, a charge form and a stage; and the extensions a reproduction compares
(REV-6.17-3). No existing case, key or number moves.

**Dependencies.** WP7.07, merged.

**Pointers.** FR-09; FR-10; FR-25; FR-27; QR-08; QR-13; QR-14; IF-02's NOTE on generators; §5.3.1's NOTE on
`geometry.pore`; §5.2.2's NOTE on an idealised pore's size field; §5.5; VER-17; VER-27; VER-35; VER-62; VER-85;
VER-94, proposed here; §8.2.53 BC5, BC14; §8.2.6 F4; RUL-6.17-1 to RUL-6.17-3; RUL-7.07-3. The finishing commit
amends §5.3.1's NOTE, §5.5 and §7.3, and writes VER-94's rows.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What a pore shape hands over | The wall's outline: `Registrar.pore_shape(name, outline, *, parameters=())`, the outline a function that returns the lumen wall as `(r, z)` points in nm from the trans mouth to the cis mouth. The library draws the lumen, the membrane and the reservoirs, names each edge by the faces it bounds, and refuses an outline that is not one | The library names `wall`, so PHY-09's charge and PHY-02's distance cannot miss it, and an extension names no backend (§5.5; QR-13). **With the author** |
| D2. A shape's numbers in the case | `geometry.pore.parameters`, names to finite numbers, beside `radius_nm`, which every shape keeps and is handed. A shape declares its names; resolution refuses an undeclared and a missing one. `shape` is a string checked against the registry; the schema stays `nanopnp/case/v0.8` | The pattern of `physics.solid_permittivities`; an addition (F4). **With the author** |
| D3. A shape's region | `geometry.shapes.PORE_SHAPES`, door `pore_shape`, in `REGISTRIES`. Stage 5 calls the outline, checks it and keeps it in the record as `wall_nm`, which the region key holds; stage 6, the plots and `nanopnp mesh` read the record alone. `cylinder` keeps `CylinderPore`'s drawing; an empty `parameters` and an absent `wall_nm` leave every dump, so its keys, record and mesh stay | A region file meshes with no extension loaded (FR-27); §5.2.2's NOTE holds the cylinder's mesh bit for bit (VER-62). Decided by the plan |
| D4. A charge form's record | `Registrar.charge_form`, door `charge_form`. A case names its field document as today, and the manifest names the registration of each form that stage 7's artefact evaluated. No case key is added and no key moves | Stage 7's key holds the evaluated grid's digest, so an edited form keys another field already. **With the author** |
| D5. An installed stage | `Registrar.stage(function, *, name=None)`, under `Session.register_stage`'s rules. Every walk takes the installed stages after the pipeline's, before a session's own, which may read one and not take its name. The manifest names each one walked; none enters `ResolvedCase.extensions`, so no solve key moves | RUL-P7.1-2; installing a package must orphan no stored solve. Decided by the plan |
| D6. A reproduction's extensions | Each recorded extension against the one loaded: another version or digest is reported with the environment's differences and refused under `strict_environment`; one not loaded is refused always, by package and version | REV-6.17-3's recommendation; VER-35. Decided by the plan |
| D7. The tests | VER-94, Tier 2: a second fixture distribution with one registration per door, each run by a fresh process; the mechanism is Tier 1. VER-85's distribution stays | The phase entry; an installed stage would join VER-85's manifests. Decided by the plan |
| D8. The interface | Three doors added, none changed: `API_VERSION` stays 0; `changelog.d/wp7.08.md` lists the doors and the schema's two additions | RUL-7.07-3; F4. Decided by the plan |

### Grounding

Each fact is read on `4e19fd5`.

**D1.**

- `geometry/pore.py:CylinderPore.shape` draws four `netgen.occ` faces, glues them and names each edge by its
  centre of mass against the cylinder's own radius and half-thickness; `IdealisedRegionRecord.geometry` returns
  the cylinder. No other drawing of an idealised pore exists.
- `geometry/region.py:_pore_face` builds a face from points and reverses a clockwise loop; `name_region` names
  a structure's edges by the faces they bound; `measure` returns the areas and the edge counts.
- `mesh/sizing.py:size_wall` sizes each edge named `wall`, and `post/stage.py:membrane_band` takes the
  indicator's band from the `membrane` material's axial extent: neither reads the shape.
- Prototyped at the plan, with the numbers in *Implementation details*: two polygons on the outline, the
  reservoirs as `CylinderPore.faces` draws them, the edges named by face membership, meshed by
  `mesh/idealised.py:generate_idealised`'s recipe. Both quality gates pass on a cylinder, three cones and an
  hourglass, and each face's area is its polygon's.

**D2.**

- `io/case.py:Pore` is `shape: Literal["cylinder"]` and `radius_nm`, strict. `cli/building.py` and
  `api/case.py:Case.cylinder` build one.
- `io/case_paths.py:field_at("physics.solid_permittivities.membrane")` returns a reference whose container is
  `mapping`: a mapping's member is a case path, so `geometry.pore.parameters.<name>` is one, for a sweep too.
- `pipeline/checks.py:options_at` returns `registry_options(path)` where the field is no literal; `_check_pore`
  holds the idealised pore's refusals. `validation/case_leaves.py` and `io/defaults.py:CONFIGURATION_PATHS` each hold a
  row for `geometry.pore.shape`; the first needs one for `geometry.pore.parameters`.
- `io/artefact.py:CaseArtefact` hashes `document.model_dump(by_alias=True, mode="json")`, less three keys it
  deletes where they key nothing. No model of `src/` has a serialiser of its own.

**D3.**

- `RegionStage._idealised_key` keys `resolved.pore.model_dump(mode="json")`, the membrane, the reservoir and
  two constants. `derive_idealised_region` builds the record and measures `record.geometry().shape()`;
  `write_region` dumps the whole record.
- `record.geometry()` has three callers: `derive_idealised_region`, `mesh/idealised.py:generate_idealised` and
  `plot/data.py`. `IdealisedRegionRecord.outlines_nm` writes two rectangles. `cli/building.py` meshes a region
  file through `read_idealised_region` and `generate_idealised`.
- `mesh/stage.py:MeshStage._generate` refuses a mesh whose domains and boundaries are not the record's
  `face_areas_nm2` and `edge_counts` (VER-27).
- Recorded: `Case.cylinder(concentration_M=1.0, bias_V=0.05)` has the case hash
  `951c358f1d8fa7382a41e35de775f12181dd15d6e2f64454841d0ed0bdcfd382` and the region key
  `05dc7d9cafbdbcdc6b25172768407964ac522c69a0d24bc974e29e49fa6adbf3`.
- `ResolvedCase.provenance` writes `extensions` into the solve key and `pipeline/run.py:_run_key` into the
  run's, each registration read by `pipeline/case.py:_extensions` over `REGISTRIES`.
- `pipeline/checks.py:selected_values` calls `io.case_paths.value_at` on each case path of a registry, and
  `value_at(document, "geometry.pore.shape")` raises `UnknownCasePathError` on a case with no `geometry.pore`.
  Today's seven registries name no path under an optional block; `check_document` and `_extensions` call it at
  every resolution.

**D4.**

- `charge/fields.py:CHARGE_FORMS` is `Registry("field form")`, with no door; its entry is
  `Form(builder, charge_parameter)`. `create_form` evaluates a `FormSpec` for a charge and for a solid fraction
  alike. `charge/stage.py:read_fields` reads the field documents, at the key and at the run.
- `ResolvedFields.parameters` keys `grid.digest()`. `FieldDocument.summary` records `source: {form: <name>}`,
  which the charge artefact's summary carries under `charge` and, through `charge/dielectric.py:summary`, under
  `eps_r`.
- `pipeline/run.py:_manifest` passes `extensions=[each.summary() for each in walk.resolved.extensions]` and
  `charge=dict(charge.summary)`.

**D5.**

- `api/session.py:Session.register_stage` checks the name against `walk_order()` and `_STAGE_NAME`, refuses a
  keyword-only or variadic parameter and one that names no stage before it, and numbers the stage after
  `descriptions()`, whose highest number is 12. `pipeline/extension.py:FunctionStage` is the stage.
- A session's stages reach the walk as `stages=self._own`. `pipeline/run.py` reads them in `selected_stages`
  (`own = stages or {}`) and in three `_Walk(own=dict(stages or {}))`; `sweep/forecast.py:_order` appends
  them. `gui/web/states.py`, `gui/web/builds.py` and `api/project/storage.py` call `selected_stages` with none.
- Every command runs through a `Session` (`cli/running.py`, `cli/sweeping.py`, `api/reproduce.py`).
  `Session.sweep` refuses `workers > 1` beside a stage of its own; a worker process loads the installed ones
  itself.
- `selected_stages` drops a stage whose required input the case drops. `_walk` builds the manifest after the
  last stage, and `_manifest` holds `walk.artefacts`.
- `tests/tier1/test_extensions.py`'s guard holds every registry built with a door in `REGISTRIES`, and its
  parametrised test selects each door's registration at `case_paths[0]` on the quick-start case, which declares
  `geometry.pore`.

**D6.**

- `api/reproduce.py:reproduce` calls `check_inputs`, then `check_environment`, whose `EnvironmentDrift`s it
  logs, returns in `Reproduction.environment` and refuses under `strict_environment`. It reads nothing of
  `inputs.extensions`. `cli/running.py` passes `--strict-environment`.
- `core/extensions.py:used(kind, name)` returns the registration loaded, or None.

**D7.**

- `tests/conftest.py:write_extension_distribution(directory, *, package, version, source)` writes a module and
  its `.dist-info`; `FIXTURE_EXTENSION_SOURCE` registers two variants. `test_installed_package.py:_cli` runs
  the command line in a fresh process on `PYTHONPATH`; its VER-85 tests assert one extension in a manifest and
  two registrations in `env`.
- `tests/tier2/test_access_conductance.py` exports `bulk_conductivity_S_m`, `PORE_RADIUS_NM` 2,
  `MEMBRANE_THICKNESS_NM` 13, `CONCENTRATION_M` 1, `BIAS_V` 0.025 and `TOLERANCE` 0.02.
- The QoI artefact's summary holds `conductance_S` where `current` is selected. A field document of a form is
  written as `tests/tier2/test_charge_conservation.py:_document` writes one.
- The highest clause is VER-93.

### Implementation details

**Item 1, the shape.** `geometry/shapes.py`, new:

```python
Outline = Callable[..., Sequence[tuple[float, float]]]


@dataclass(frozen=True)
class PoreShape:
    outline: Outline | None  # None: the cylinder, which CylinderPore draws
    parameters: tuple[str, ...] = ()


PORE_SHAPES: Registry[PoreShape] = Registry(
    "pore shape", door="pore_shape", case_paths=("geometry.pore.shape",)
)
PORE_SHAPES.register("cylinder", PoreShape(None))
```

`wall_of(pore, thickness_nm, reservoir_radius_nm)` returns None for an entry without an outline. Otherwise it
calls `outline(radius_nm=…, thickness_nm=…, parameters=dict(pore.parameters))` and refuses with
`InvalidValueError`, naming the shape and the point, case path `geometry.pore.shape`: fewer than two points; a
value that is not finite; a first `z` off `−h/2` or a last off `+h/2` by more than `TOL_NM`; a point with
`r ≤ 0`, `r ≥` the reservoir's radius or `|z| > h/2`.

`outline_region(wall, thickness_nm, reservoir_radius_nm)` returns the glued shape. The lumen is the polygon
`(0, −h/2)`, the wall, `(0, h/2)`, named `electrolyte`; the membrane is the wall, `(R, h/2)`, `(R, −h/2)`,
named `membrane`; each is oriented as `_pore_face` orients; the reservoirs are `CylinderPore.faces`'s. After
`occ.Glue`, each edge is named by the faces that hold it: a midpoint on `r = 0`, `axis`; lumen and membrane,
`wall`; lumen and a reservoir, `interface`; membrane and a reservoir, `membrane`; the membrane alone,
`membrane_outer`; a reservoir alone, its own name. Faces other than four, or an edge that none of these names,
raise `RegionGateError`: the wall crosses itself.

`IdealisedRegionRecord` gains `wall_nm: list[tuple[float, float]] | None = None` and
`shape(*, name_mouths=True)`: `outline_region` where `wall_nm` is set, else `geometry().shape(...)`.
`outlines_nm` builds its two polygons from `wall_nm` where set. The three callers of `geometry()` take
`shape()`. `write_region` drops a None `wall_nm`. `derive_idealised_region` sets `wall_nm` from `wall_of`, and
`_idealised_key` adds `wall_nm` where there is one.

`Pore` becomes `shape: str` and gains `parameters: dict[str, float]`, finite and empty by default, and a
`model_serializer(mode="wrap")` that drops it where empty, so the case artefact, the region key, the record
and its summary each leave it out with no deletion of their own. `_check_pore` refuses, before its radius
check, a parameter the shape does not declare and one it declares that the case lacks. `PORE_SHAPES` joins
`REGISTRIES`, whose loop in `check_document` refuses an unregistered shape, and `selected_values` skips a path
whose parent block the case lacks. `Registrar.pore_shape` registers `PoreShape(outline, tuple(parameters))`
and records `handed_digest(outline)` under the kind `pore_shape`.

Measured on the prototype: `pnp`, classical, 1 M, 25 mV, `h` 13 nm, reservoir 50 nm, `maxh_nm` 50/12,
`wall_h_nm` 0.5, against `G = σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹`.

| Wall, trans to cis | Elements | Error of `G` |
|---|---|---|
| Cylinder, 2 nm | 1,031 | 0.154 % |
| Cone, 2 to 3 nm | 1,015 | 0.286 % |
| Cone, 2 to 4 nm | 1,068 | 0.739 % |
| Cone, 1.5 to 2.5 nm | 1,011 | 0.322 % |

The two current routes agree to 2 × 10⁻¹¹. A cylinder of 2 nm misses the 2-to-3 cone's value by 30.1 %. An
hourglass of three points meshes with two `wall` edges.

**Item 2, the form.** `CHARGE_FORMS = Registry("field form", door="charge_form")`.
`Registrar.charge_form(name, builder, *, charge_parameter=None)` registers `Form(builder, charge_parameter)`
and records `handed_digest(builder)`. `_manifest` adds, for `charge` and `eps_r` of the charge artefact's
summary, `CHARGE_FORMS.used(source["form"])` where the source names a form.

**Item 3, the stage.** `pipeline/extension.py` gains
`INSTALLED_STAGES: Registry[FunctionStage] = Registry("installed stage", door="stage")`;
`function_stage(function, name, *, known, number)`, which holds `register_stage`'s four checks for both
callers; and `walked(stages)`, the installed stages, then `stages`, as one mapping. `selected_stages`, the
three `_Walk` constructions and `sweep/forecast.py:_order` take `walked(stages)`. `Registrar.stage` numbers a
stage one past `descriptions()`' highest and the installed ones, `known` being the pipeline's names and the
installed ones, and records `handed_digest(function)`. `Session.register_stage` numbers after both groups and
refuses an installed name; `Session.stages` lists the installed ones between the two. `_manifest` adds
`INSTALLED_STAGES.used(name)` for each name in `walk.artefacts`. `pipeline/run.py` gains
`WALK_RECORDED = (CHARGE_FORMS, INSTALLED_STAGES)`, which `test_extensions.py`'s guard admits beside
`REGISTRIES`.

**Item 4, the reproduction.** `check_extensions(manifest) -> tuple[EnvironmentDrift, ...]` calls
`extensions.load()`, then `extensions.used(kind, name)` for each entry. None raises
`ReproductionError(f"the run used the {kind} {name!r} of {package} {version}, which is not installed")`. A
registration whose package, version or digest differs is a drift, its `recorded` and `current` those three as
a mapping. `reproduce` joins them to `check_environment`'s before its strict refusal.

**Item 6, the fixture.** `FIXTURE_DOORS_SOURCE` in `tests/conftest.py`, the package `nanopnp-fixture-doors`
2.0.0, in a site folder of its own:

```python
def _cone(radius_nm, thickness_nm, parameters):
    half = 0.5 * thickness_nm
    return [(radius_nm, -half), (parameters["cis_radius_nm"], half)]


def resistance(qoi):
    return {"resistance_ohm": 1.0 / qoi.summary["conductance_S"]}


def register(registrar):
    registrar.written_for(0)
    registrar.pore_shape("fixture-cone", _cone, parameters=("cis_radius_nm",))
    registrar.charge_form("fixture-ring", _ring, charge_parameter="charge_e")
    registrar.stage(resistance)
```

`_ring` is `charge/fields.py:_gaussian_ring`'s body. The cone's case is VER-85's `CASE` with `physics.model:
pnp`, no `inputs.mesh`, and `geometry: {pore: {shape: fixture-cone, radius_nm: 2.0, parameters:
{cis_radius_nm: 3.0}}, membrane: {thickness_nm: 13.0}, reservoir: {radius_nm: 50.0}}` and `numerics.mesh:
{maxh_nm: 4.1667, wall_h_nm: 0.5}`. The form's case is a cylinder of 2 nm in a 13 nm membrane, reservoir
20 nm, `maxh_nm` 1.0, `wall_h_nm` 0.5, with `inputs.charge` a field document of `areal_charge_density` in
`C/m^2`: `fixture-ring` at `centre_r_nm` 6, `centre_z_nm` 0, `width_nm` 1, `charge_e` −2, origin `(0, −6)`,
spacing 0.1, shape `(121, 121)`, `q_net_e` −2; run with `--upto charge`. Measured at the plan with
`gaussian_ring`: 2,200 elements, 1.5 s, `q_mesh_e` 6.8 × 10⁻⁵ from −2, the quadrature leg 3.3 × 10⁻⁵ against
10⁻⁴.

### Work items

- [ ] 1. `src/nanopnp/geometry/shapes.py`, `geometry/pore.py`, `geometry/region.py`, `mesh/idealised.py`,
  `plot/data.py`, `io/case.py`, `io/artefact.py`, `pipeline/checks.py`, `pipeline/registrar.py`,
  `validation/case_leaves.py`, `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_extensions.py`: the shape
  (D1 to D3); done when those two test files, `tests/tier1/test_case_leaves.py`, `test_layering.py` and
  `test_stability_golden.py` pass. **Executor:** main
- [ ] 2. `charge/fields.py`, `pipeline/registrar.py`, `pipeline/run.py`, `tests/tier1/test_extensions.py`: the
  form (D4); done when `tests/tier1/test_extensions.py` and `test_charge_stage.py` pass. **Executor:** main
- [ ] 3. `pipeline/extension.py`, `pipeline/registrar.py`, `pipeline/run.py`, `sweep/forecast.py`,
  `api/session.py`, `core/extensions.py` (the kinds in `Registration`'s docstring),
  `tests/tier1/test_extensions.py`: the stage (D5); done when `tests/tier1/test_extensions.py`,
  `test_stages.py`, `test_run.py` and `test_stage_conformance.py` pass. **Executor:** main
- [ ] 4. `api/reproduce.py`, `tests/tier1/test_extensions.py`: the reproduction (D6); done when
  `tests/tier1/test_extensions.py` passes. **Executor:** main
- [ ] 5. Compaction checkpoint. **Executor:** main
- [ ] 6. `tests/conftest.py`, `tests/tier2/test_installed_package.py`: VER-94 (D7); done when
  `tests/tier2/test_installed_package.py` passes. **Executor:** main
- [ ] 7. `docs/guide/extensions.md` (the three doors, the outline, the record), `docs/guide/case-files.md`
  (`geometry.pore.parameters`), `changelog.d/wp7.08.md`, REV-6.17-1 and REV-6.17-3 to `status: fixed`, this
  plan's Outcome and `docs/plans/phase-7/current.md` (D8); done when `uv run just docs` builds and the land's
  push gate passes. **Executor:** main

### Verification

Each runs with `uv run pytest <file>`; rows 1 to 4 are `tests/tier2/test_installed_package.py`, in a fresh
process on the doors' distribution.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| The cone | 2 | VER-94 (a); FR-09; QR-14 | `nanopnp run` of the cone's case: `conductance_S` against `σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹`, `a` 2 nm, `b` 3 nm, `h` 13 nm, `σ` from `bulk_conductivity_S_m`; the manifest names the package, its version and `pore_shape fixture-cone` | 2 %, VER-17's; measured 0.29 %, a cylinder in its place 30 % |
| The form | 2 | VER-94 (b); FR-25 | The form's case to `charge`: the manifest's `charge.conservation.q_mesh_e` against −2, and `inputs.extensions` names `charge_form fixture-ring` | 10⁻³, `CONSERVATION_TOL`; measured 6.8 × 10⁻⁵ |
| The stage | 2 | VER-94 (c); FR-27 | The cone's run walked `resistance` last: its stored `resistance_ohm` is the reciprocal of the record's `conductance_S`; the manifest names `stage resistance`; a second run reads it cached | 10⁻¹²; exact |
| The reproduction | 2 | VER-94 (d); QR-08 | `nanopnp reproduce` of the cone's run with the package at 2.0.1: exit 0 and two differences, `extensions.pore_shape.fixture-cone` and `extensions.stage.resistance`; with `--strict-environment` a refusal naming them; with the package absent a refusal naming it and 2.0.0 | exact |
| `tests/tier2/test_installed_package.py` | 2 | VER-85 | Unchanged, on its own distribution | as written |
| `tests/tier1/test_pore_shapes.py`, new | 1 | FR-09; VER-27 | A cone's and an hourglass's region: each face's area is its polygon's, the `wall` edges are the outline's segments and the two mouths `interface`. `wall_of` refuses each of its seven cases, one assertion each; a wall that crosses itself is a `RegionGateError`. A written record reads back and meshes with the shape removed in `PORE_SHAPES.scoped()`. The cylinder's case hash and region key are D3's recorded two, and its `region.yaml` and summary hold neither new key. A case with no `geometry.pore` resolves. An undeclared and a missing parameter are refused at resolution, naming `geometry.pore.parameters.<name>` | 10⁻⁹ on areas; exact |
| `tests/tier1/test_extensions.py` | 1 | FR-25; QR-14 | Every registry built with a door is in `REGISTRIES` or `WALK_RECORDED`, its door a kind `Registrar` records; the parametrised test covers `pore_shape`. Through an isolated registrar: a form a field document names and a stage a run walks are in the manifest's extensions and not in `ResolvedCase.extensions`; an installed stage walks before a session's own, which reads it and cannot take its name; `Registrar.stage` refuses each of `register_stage`'s four cases. `check_extensions`: an equal record gives none, another version one, another digest one, an absent one raises | exact |
| `tests/tier1/test_stability_golden.py` | 1 | VER-62 | The push gate's two walks, on every land | 10⁻⁸ |
| `tests/tier1/test_layering.py`, `test_backend_guard.py` | 1 | VER-61; VER-65 | The measured relation equals `modularity-layering.yaml` | exact |

### Out of scope

- Shapes the project ships, and the workbench's shape picker: Phase 10's round (BC14); its form for a shape's
  parameters: Phase 8.
- A shape drawn in the mesher's own objects, an analyte's shape, and `nanopnp geometry <shape>`: no phase entry
  asks for them.

### Open questions

D1, D2 and D4 are with the author; the draft takes each recommended answer.
