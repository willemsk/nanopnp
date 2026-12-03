# WP7.08 — The entry points

**Status: delivered, 3 December 2026.**
An installed package adds a pore shape through `Registrar.pore_shape`, its wall, or `pore_drawing`, its whole
region, behind `geometry.pore.shape`, the shape's numbers keys of `geometry.pore` (FR-09; RUL-7.08-1, RUL-7.08-2:
`tests/tier1/test_pore_shapes.py`); a charge form a case writes at `inputs.charge.form` (FR-27; IF-05;
RUL-7.08-3: `tests/tier1/test_charge_forms.py`); and a stage every walk takes after the pipeline's own (FR-27:
`tests/tier1/test_extensions.py`). The manifest names each; a shape and a form key the solve, a stage its own
artefact. A reproduction reports a moved extension and refuses an absent one (QR-08; REV-6.17-3). VER-94:
`tests/tier2/test_installed_package.py`, each cone 0.286 % from the closed form. REV-6.17-1 and REV-6.17-3 are fixed.
Live: a cylinder's case hash and region key are held; `API_VERSION` stays 0; a reproduction with a moved extension
compares no artefact hash, and its numbers decide (§5.5's NOTE).

Drafted on 3 December 2026 on the code at `4e19fd5`, under `/np-carry`, by Fable 5.2 at high effort; rewritten that
day by a second helper on Fable 5.2 at high effort for the author's three answers (RUL-7.08-1 to RUL-7.08-3), and
finished by a third on Opus 5.5 at high effort, one package over the plan's caps by the author's ruling
(RUL-7.08-4). It inherits WP7.07's `core.registry.Registry` and `pipeline.checks.REGISTRIES`, and WP6.17's
registrar.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where the two disagree, the plan is wrong.

## In brief

**What changes.** An installed package can add three things without editing the program: a pore shape, a charge
form and a step of the pipeline. A shape comes in either of two ways: a function that returns the pore wall as a
list of points, around which the program draws and names the rest, or a function that returns the whole drawing,
whose surface names the program checks. A case names the shape and writes its numbers beside the name, so a cone
runs from a case file. A charge form is written in the case itself, with its numbers. An installed step runs after
the program's own, in every run. Each run records the packages it used, and a reproduction says when one has
changed. Cylinder cases and their numbers do not change.

**Cost.** One or two carried sessions, eight to twelve agent hours; your touches are four answers and two merges.

**What could go wrong.** A shape drawn wrongly could still run: an outline that leaves the membrane or crosses itself
is refused, and a test solves a cone handed over each way against its formula, which a cylinder misses by
thirty percent. In a whole drawing the package decides which surface is the pore wall; the program checks only
that the names fit. A cylinder's stored results could be lost: a test holds their identifiers. An installed step
that fails stops every run until its package is removed; the refusal names it. A mistyped key of a pore is refused
when the case is checked, no longer when it is read.

**Your call.** None left: the four questions are answered.

## Execution brief

**Scope.** Four doors on the registrar, each named in the manifest (RUL-P7.1-2; REV-6.17-1): a pore shape as an
outline or as a drawing behind `geometry.pore.shape`, its numbers keys of `geometry.pore`; a charge form a case
writes at `inputs.charge.form`; and a stage. A reproduction compares the extensions a run recorded (REV-6.17-3). No
existing case, key or number moves.

**Dependencies.** WP7.07, merged.

**Pointers.** FR-09; FR-10; FR-25; FR-27; QR-08; QR-13; QR-14; IF-03; IF-05; IF-02's NOTE on generators; §5.3.1's
NOTEs on the schema's identifier, on `geometry.pore` and on `inputs.charge`; §5.2.2's NOTE on an idealised pore's
size field; §5.5; VER-17; VER-24; VER-27; VER-35; VER-36; VER-62; VER-71; VER-85; VER-94, born here; BC5; BC14;
F4; RUL-6.17-1 to RUL-6.17-3; RUL-7.07-3; RUL-7.08-1 to RUL-7.08-4. The plan's commit amends those NOTEs, §5.5,
§7.3 and Appendix A for the rulings.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What a pore shape hands over | Either of two, under one kind, `pore_shape`. `Registrar.pore_shape(name, outline, *, parameters)`: `outline` returns the lumen wall as `(r, z)` points in nm from the trans mouth to the cis mouth; the library draws the rest, names each edge by the faces it bounds, and refuses an outline that is not one. `Registrar.pore_drawing(name, draw, *, parameters)`: `draw` returns the whole region as one glued, named `netgen.occ` shape, refused unless each edge's name is one its faces admit | Ruled by the author, "Both doors now" (RUL-7.08-1). The library names an outline's `wall`, so PHY-09's charge and PHY-02's distance cannot miss it; a drawing names netgen's objects and chooses its own `wall`, which §5.5 says. The check's rule is decided by the plan |
| D2. A shape's numbers in the case | Keys of `geometry.pore` beside `shape`: `Pore` admits a finite number under any other name, and `radius_nm` stays declared, optional in the schema, the cylinder's. A shape declares its names; resolution refuses a key it does not declare and one the case lacks. `shape` is a string checked against the registry. A shape's key is a case path for a sweep, a substitution and an expression, its unit read from its suffix. The schema stays `nanopnp/case/v0.8` | Ruled by the author, "Keys of the pore itself" (RUL-7.08-2). A cylinder dumps as today, so no key moves; v0.8 is unreleased (§5.3.1's NOTE on the schema). The realisation is decided by the plan |
| D3. A shape's region | `geometry.shapes.PORE_SHAPES`, door `pore_shape`, in `REGISTRIES`. Stage 5 calls an outline, checks it and keeps it in the record as `wall_nm`, which the region key holds: stage 6, the plots and `nanopnp mesh` read the record alone. A drawing's key holds its registration's summary; its record is drawn again through the registry, and refused where it no longer measures as recorded. `cylinder` keeps `CylinderPore`'s drawing, and its keys, record and mesh stay | An outline's region file meshes with no extension loaded (FR-27); a drawing has no serial form, so its file needs its package. §5.2.2's NOTE holds the cylinder's mesh bit for bit (VER-62). Decided by the plan |
| D4. A charge form | `Registrar.charge_form(name, builder, *, charge_parameter=None)`, door `charge_form`. A case writes a form at `inputs.charge.form`: `name`, `quantity`, `parameters`, `origin_nm`, `spacing_nm`, `shape`, `q_net_e`, `axis_cutoff_nm`, one of `path`, `artefact` and `form`. `CHARGE_FORMS` names the case path `inputs.charge.form.name` and joins `REGISTRIES`, so the case check refuses an unknown form and the solve key and the manifest name the package. Stage 7 evaluates the form as a document's. A field document that names an installed package's form is refused, pointing at `inputs.charge.form`; the library's three forms stay readable from a document | Ruled by the author, "A form written in the case" (RUL-7.08-3): a document records no package. The block's realisation is decided by the plan |
| D5. An installed stage | `Registrar.stage(function, *, name=None)`, under `Session.register_stage`'s rules. Every walk takes the installed stages after the pipeline's, before a session's own, which may read one and not take its name. The manifest names each one walked; none enters `ResolvedCase.extensions`, so no solve key moves, and the run key moves through the manifest | RUL-P7.1-2; installing a package must orphan no stored solve. Decided by the plan |
| D6. A reproduction's extensions | Each recorded extension against the one loaded: another version or digest is reported with the environment's differences and refused under `strict_environment`; one not loaded is refused always, by package and version | REV-6.17-3's recommendation; VER-35. Decided by the plan |
| D7. The tests | VER-94, Tier 2: a second fixture distribution with a registration through each door, run by a fresh process; the two cones against the cone's closed form. The mechanism is Tier 1. VER-85's distribution stays | The phase entry; an installed stage would join VER-85's manifests. Decided by the plan |
| D8. The interface | Four doors added, none changed: `API_VERSION` stays 0. `changelog.d/wp7.08.md` lists the doors, the schema's two widenings, a pore's unknown key refused at resolution and no longer at validation, and a document's refusal of an installed form | RUL-7.07-3; F4. Decided by the plan |

### Grounding

Each fact is read on `4e19fd5`, whose code `496f62b` and this plan's commit hold unchanged.

**D1.**

- `geometry/pore.py:CylinderPore.shape` draws four `netgen.occ` faces, glues them and names each edge by its
  centre of mass against the cylinder's own radius and half-thickness; `IdealisedRegionRecord.geometry` returns
  the cylinder. No other drawing of an idealised pore exists.
- `geometry/region.py:_pore_face` builds a face from points and reverses a clockwise loop; `name_region` names
  a structure's edges by the faces they bound; `measure` returns the areas and the edge counts.
- `mesh/sizing.py:size_wall` sizes each edge named `wall`, and `post/stage.py:membrane_band` takes the
  indicator's band from the `membrane` material's axial extent: neither reads the shape.
  `mesh/generate.py:idealised_recipe` reads no number of the pore.
- Prototyped at the draft, with the numbers in *Implementation details*: two polygons on the outline, the
  reservoirs as `CylinderPore.faces` draws them, the edges named by face membership, meshed by
  `mesh/idealised.py:generate_idealised`'s recipe. Both quality gates pass on a cylinder, three cones and an
  hourglass, and each face's area is its polygon's.
- Prototyped by the second helper: `occ.Glue` keeps a face's name and leaves each of the eleven edges unnamed.
  A cone drawn as two `occ.WorkPlane` polygons with `CylinderPore.faces`'s reservoirs measures the outline
  cone's areas and edge counts. A lumen whose wall is an `occ.SplineApproximation` through an arc meshes through
  both gates, its area within 1.2 × 10⁻¹¹ of the arc's. The check of *Implementation details* finds eleven
  problems before the edges are named, none after, and one where `wall` is renamed `cis`.
- `plot/data.py:region_edges` samples a curved edge at `REGION_EDGE_SAMPLES` points between the ends of its
  `parameter_interval`, and takes a straight one as its two ends.

**D2.**

- `io/case.py:Pore` is `shape: Literal["cylinder"]` and a required `radius_nm` above 0, with unknown keys
  forbidden. `cli/building.py:_geometry` and `api/case.py:Case.cylinder` build one, with both keys.
- Probed on pydantic 2.14.4, the project's floor: a model with `extra="allow"` and
  `__pydantic_extra__: dict[str, Annotated[float, Field(allow_inf_nan=False)]]` validates each other key as a
  finite float and refuses a list, `inf` and a string that is no number at the key; it dumps a cylinder as
  `{shape, radius_nm}`, and its JSON Schema gains `additionalProperties: {type: number}`, which
  `io/case_paths.py:_admit_expressions` widens to an expression already.
- `io/case_paths.py:field_at` raises `UnknownCasePathError` for a component its owner's `model_fields` lack.
  `value_at` reads a model's component with `getattr`. `substitute` validates through `field_at` and sets into
  the dump with `_set_at`, which sets any key of a mapping. `sweep/plan.py`, `io/models.py` and
  `api/project/models.py` validate a value through `field_at`, and `api/case.py:Case._assign` reads a path's
  kind from it.
- `case_fields` and `schema_leaves` walk declared fields and `properties`: a key beyond them is no leaf, so
  `validation/case_leaves.py` needs no row for it, and `field_path("radius_nm")` stays refused as naming two
  fields.
- `io/variables.py:_numeric_leaf` finds a numeric field in `_numeric()`, built from `case_fields`, and a
  mapping's member by its parent, whose unit `resolve` reads with `field_unit(generic)`. `_expression_sites`
  passes over a string anywhere else, which then reaches validation as a string. `field_unit` reads a unit
  from the leaf's suffix, one of `SUFFIX_UNITS`, and raises for a path with none that `DIMENSIONLESS` does
  not list. `tests/tier1/test_variables.py:test_fr39_every_numeric_field_has_a_unit_or_is_dimensionless`
  calls it on every path of `numeric_paths()` and asserts that `geometry.pore.width_um` raises.
- `pipeline/checks.py:options_at` returns `registry_options(path)` where the field is no literal.
  `_check_pore` holds the idealised pore's refusals, `radius_nm` not below the reservoir's among them, which
  `geometry/region.py:derive_idealised_region` repeats. `io/defaults.py:CONFIGURATION_PATHS` holds a row for
  `geometry.pore.shape`.
- `io/artefact.py:CaseArtefact` hashes `document.model_dump(by_alias=True, mode="json")`, less three keys it
  deletes where they key nothing.
- `gui/web/plane.py:_part_line` draws an idealised pore's picked wall as the vertical through
  `outlines.pore_nm[1]`. `gui/web/tools.py`, `screens.py` and `continuum_tools.py` name
  `geometry.pore.radius_nm`, which stays a declared field.

**D3.**

- `RegionStage._idealised_key` keys `resolved.pore.model_dump(mode="json")`, the membrane, the reservoir and
  two constants. `derive_idealised_region` builds the record and measures `record.geometry().shape()`;
  `write_region` dumps the whole record.
- `record.geometry()` has three callers: `derive_idealised_region`, `mesh/idealised.py:generate_idealised` and
  `plot/data.py:region_edges`. `IdealisedRegionRecord.outlines_nm` writes two rectangles. `cli/building.py`
  meshes a region file through `read_idealised_region` and `generate_idealised`.
- `mesh/stage.py:MeshStage._generate` refuses a mesh whose domains and boundaries are not the record's
  `face_areas_nm2` and `edge_counts` (VER-27). `mesh/generate.py:sizing_parameters` keys an installed mesher by
  `MESHERS.used(backend).summary()` under `extension`.
- Recorded: `Case.cylinder(concentration_M=1.0, bias_V=0.05)` has the case hash
  `951c358f1d8fa7382a41e35de775f12181dd15d6e2f64454841d0ed0bdcfd382` and the region key
  `05dc7d9cafbdbcdc6b25172768407964ac522c69a0d24bc974e29e49fa6adbf3`.
- `ResolvedCase.provenance` writes `extensions` into the solve key; `pipeline/run.py:_run_key` keys the
  manifest's `inputs.extensions` where there are any. Each registration is read by
  `pipeline/case.py:_extensions` over `REGISTRIES`.
- `pipeline/checks.py:selected_values` calls `io.case_paths.value_at` on each case path of a registry, and
  `value_at(document, "geometry.pore.shape")` raises `UnknownCasePathError` on a case with no `geometry.pore`.
  Today's seven registries name no path under an optional block; `check_document` and `_extensions` call it at
  every resolution.

**D4.**

- `charge/fields.py:CHARGE_FORMS` is `Registry("field form")`, with no door; its entry is
  `Form(builder, charge_parameter)`. `FieldDocument._form_charge` finds a form at validation; `create_form`
  evaluates a `FormSpec` for a charge and a solid fraction alike, through `load_grid`. `load_document`
  validates a document read from a file; `load_field` and `charge/dielectric.py`'s reader call it.
- `io/case.py:Inputs.charge` is a `SuppliedArtefact`: `path`, `artefact`, `format`, `groups`, and
  `_exactly_one_source`. Probed: a subclass that adds `form` and defines a validator of the same name replaces
  the parent's, and dumps `form: null` where unset. No field of the case schema is a tuple.
- Probed on a scratch model under `inputs.charge`: `_walk_fields` and `schema_leaves` take each of `form`'s
  eight keys as a leaf, a tuple as one; the JSON Schema writes a tuple as `prefixItems`, which
  `_admit_expressions` leaves numeric. `io/variables.py:_kind` reads `tuple[float, float]` as `float` and
  `tuple[int, int]` as `int`.
- `pipeline/checks.py:require_runnable` refuses `inputs.charge` and `inputs.eps_r` with no `path` as a stored
  artefact. `charge/stage.py:read_fields` reads a supplied charge through `_field_path`, which refuses one with
  no `path`. `ChargeField.source` is a `Path`; `ResolvedFields.summary` writes its name and `file_hash` as
  `document` and `document_sha256`, which no reader reads but `tests/tier1/test_manifest.py`.
  `ResolvedFields.parameters` keys the grid's digest and the declarations, not the source.
- `pipeline/case.py:_rebased` returns a supplied artefact with no `path` unchanged; `pipeline/run.py:input_files`
  lists a supplied one only where it has a `path`. `ResolvedCase.provenance` keys `charge is not None` alone.
- `CaseArtefact` dumps `inputs.charge` whole; examples 02 and 03, two of VER-62's walks, supply it by path.
- `tests/tier1/test_manifest.py:_is_switch` takes a literal and a string a registry offers as a switch, which
  `test_ver24_every_switch_typed_field_of_the_schema_is_classified` needs in `SWITCH_PATHS` or
  `CONFIGURATION_PATHS`. `validation/case_leaves.py` holds a row for each `inputs.charge` leaf.
- `tests/tier1/test_extensions.py:_selecting` reaches a path through `getattr` on the quick-start case, which
  has no `inputs`.

**D5.**

- `api/session.py:Session.register_stage` checks the name against `walk_order()` and `_STAGE_NAME`, refuses a
  keyword-only or variadic parameter and one that names no stage before it, and numbers the stage after
  `descriptions()`, whose highest number is 12. `pipeline/extension.py:FunctionStage` is the stage.
- A session's stages reach the walk as `stages=self._own`. `pipeline/run.py` reads them in `selected_stages`
  (`own = stages or {}`) and in the `_Walk(own=...)` of `_keying_walk`, `run_document` and `stage_inputs`; `sweep/forecast.py:_order` appends them.
  `gui/web/states.py`, `gui/web/builds.py` and `api/project/storage.py` call `selected_stages` with none.
- Every command runs through a `Session` (`cli/running.py`, `cli/sweeping.py`, `api/reproduce.py`).
  `Session.sweep` refuses `workers > 1` beside a stage of its own; a worker process loads the installed ones
  itself.
- `selected_stages` drops a stage whose required input the case drops, and with `upto` walks its inputs alone.
  `_walk` builds the manifest after the last stage, and `_manifest` holds `walk.artefacts` and passes
  `extensions=[each.summary() for each in walk.resolved.extensions]`.

**D6.**

- `api/reproduce.py:reproduce` calls `check_inputs`, then `check_environment`, whose `EnvironmentDrift`s it
  logs, returns in `Reproduction.environment` and refuses under `strict_environment`, before it runs the case.
  It reads nothing of `inputs.extensions`. `cli/running.py` passes `--strict-environment`.
- *Corrected at item 9:* `_compare_artefacts` holds each recorded stage hash against the reproduction's, and the
  solve key holds `ResolvedCase.extensions` with each version (§5.3.3), so another version moves the solve's hash
  and every hash after it and the reproduction exited 1. With an extension moved, `reproduce` drops a hash that
  differs, keeps a stage not reached, names the skip in `Reproduction.unchecked`, and the numbers decide; §5.5's
  NOTE says so.
- `core/extensions.py:used(kind, name)` returns the registration loaded, or None.

**D7.**

- `tests/conftest.py:write_extension_distribution(directory, *, package, version, source)` writes a module and
  its `.dist-info`; `FIXTURE_EXTENSION_SOURCE` registers two variants. `test_installed_package.py:_cli` runs
  the command line in a fresh process on `PYTHONPATH`; its VER-85 tests assert one extension in a manifest and
  two registrations in `env`, and read `record["quantities"]["conductance_S"]`.
- `tests/tier2/test_access_conductance.py` exports `bulk_conductivity_S_m`, `PORE_RADIUS_NM` 2,
  `MEMBRANE_THICKNESS_NM` 13, `CONCENTRATION_M` 1, `BIAS_V` 0.025 and `TOLERANCE` 0.02.
- `tests/tier1/test_extensions.py`'s guard holds every registry built with a door in `REGISTRIES`, its door a
  first argument of a `_record` call in `Registrar`; its parametrised test registers through `_register_through`,
  a table by door, and selects at `case_paths[0]`.
- The QoI artefact's summary holds `conductance_S` where `current` is selected; the stage is named `qoi`.
- The highest clause is VER-93; this plan's commit writes VER-94.

### Implementation details

**Item 1, the keys.** In `io/case.py`:

```python
PoreNumber = Annotated[float, Field(allow_inf_nan=False)]


class Pore(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)

    shape: str
    radius_nm: float | None = Field(default=None, gt=0.0, allow_inf_nan=False)
    __pydantic_extra__: dict[str, PoreNumber] = Field(init=False)
```

`Pore.numbers` returns `radius_nm` where set, then `model_extra`, as one mapping. `extra_annotation(model)`
returns the value type of `__pydantic_extra__` for a model whose `extra` is `allow`, read with
`get_type_hints(model, include_extras=True)`, else None.

In `io/case_paths.py`, `field_at` gives a component that its owner's fields lack the owner's
`extra_annotation`, container `model` and no constraints, where there is one, and refuses as today where there
is none. `value_at` raises `UnknownCasePathError` for a component that is neither a field nor in `model_extra`,
in a mapping's words. `extra_blocks()`, cached, returns each path of `block_paths()` whose model has an
`extra_annotation`, with it. In `io/variables.py`, `_numeric_leaf` returns `(path, "float", annotation)` for a
path whose parent is in `extra_blocks()` and which `_declaration` does not find. `resolve` reads the unit of a
member of a mapping or an extra block from the member's own suffix, else from its block: the mapping's
`field_unit`, dimensionless for an extra block. The test's refusal of `geometry.pore.width_um` moves to
`geometry.membrane.width_um`, a block with no extras.

`geometry/shapes.py`, new:

```python
Outline = Callable[..., Sequence[tuple[float, float]]]
Drawing = Callable[..., "Shape"]


@dataclass(frozen=True)
class PoreShape:
    parameters: tuple[str, ...]
    outline: Outline | None = None
    draw: Drawing | None = None  # neither: the cylinder, which CylinderPore draws


PORE_SHAPES: Registry[PoreShape] = Registry(
    "pore shape", door="pore_shape", case_paths=("geometry.pore.shape",)
)
PORE_SHAPES.register("cylinder", PoreShape(("radius_nm",)))
```

`numbers_of(pore)` returns `pore.numbers` and raises `CaseValidationError` where its keys are not the entry's
`parameters`: for each key the shape does not declare and each declared one the case lacks, at the case path
`geometry.pore.<name>`, naming the shape and its list. `_check_pore` calls it before its radius check, which it
keeps where `radius_nm` is set; `IdealisedRegionRecord.geometry` and `derive_idealised_region` read the radius
from it. `PORE_SHAPES` joins `REGISTRIES`, whose loop in `check_document` refuses an unregistered shape, and
`selected_values` skips a path whose parent block the case lacks.

**Item 2, the outline.** `wall_of(pore, thickness_nm, reservoir_radius_nm)` calls
`outline(parameters=numbers_of(pore), thickness_nm=…)` and refuses with `InvalidValueError`, naming the shape
and the point, case path `geometry.pore.shape`: fewer than two points; a value that is not finite; a first `z`
off `−h/2` or a last off `+h/2` by more than `TOL_NM`; a point with `r ≤ 0`, `r ≥` the reservoir's radius or
`|z| > h/2`.

`outline_region(wall, thickness_nm, reservoir_radius_nm)` returns the glued shape. The lumen is the polygon
`(0, −h/2)`, the wall, `(0, h/2)`, named `electrolyte`; the membrane is the wall, `(R, h/2)`, `(R, −h/2)`,
named `membrane`; each is oriented as `_pore_face` orients; the reservoirs are `CylinderPore.faces`'s. After
`occ.Glue`, each edge takes the name its faces admit, by one table that item 3's check reads too:

| The edge | Admitted |
|---|---|
| Its midpoint on `r = 0` | `axis` |
| A fluid face (`electrolyte`, `cis`, `trans`) and the membrane | `wall`, `membrane` |
| Two fluid faces | `interface` |
| The membrane alone | `membrane_outer` |
| `cis` or `trans` alone | The face's name |

An outline's edge between the lumen and the membrane is `wall`, and one between a reservoir and the membrane
`membrane`. Faces other than the four, or an edge the table does not hold, raise `RegionGateError`: the wall
crosses itself.

`IdealisedRegionRecord` gains `wall_nm: list[tuple[float, float]] | None = None` and
`shape(*, name_mouths=True)`: `outline_region` where `wall_nm` is set; else `geometry().shape(...)` for an entry
with no `draw`; else item 3's. The three callers of `geometry()` take `shape()`. `outlines_nm` builds its two
polygons from `wall_nm` where set, the lumen's from `(0, −h/2)` round to `(0, h/2)`, and
`gui/web/plane.py:_part_line` draws an idealised pore's wall as `outlines.pore_nm[1:-1]`. `write_region` drops a
None `wall_nm`. `derive_idealised_region` sets `wall_nm` from `wall_of`, and `_idealised_key` adds it where
there is one. `Registrar.pore_shape` registers `PoreShape(tuple(parameters), outline=outline)` and records
`handed_digest(outline)` under `pore_shape`; a name in `parameters` that is `shape`, repeated or no identifier
is refused.

**Item 3, the drawing.** `drawn_region(pore, thickness_nm, reservoir_radius_nm)` calls
`draw(parameters=numbers_of(pore), thickness_nm=…, reservoir_radius_nm=…)` and raises `RegionGateError`, naming
the shape and the edge's midpoint, for: faces that are not one each of `electrolyte`, `membrane`, `cis` and
`trans`; an edge whose name the table does not admit, an unnamed one among them; no edge named `wall`. The
record's `shape()` calls it and, where the record holds areas, refuses a drawing whose `measure` differs from
them by more than 10⁻⁹ relative or in an edge count. `outlines_nm` samples each edge of the `electrolyte` and
the `membrane` face as `region_edges` samples one, the sampling moved into `geometry/shapes.py`, and chains
them by their ends into one loop from the lowest point on the axis; a face that does not close is refused.
`_idealised_key` adds `PORE_SHAPES.used(shape).summary()` under `extension` for an entry with a `draw` and a
registration. `Registrar.pore_drawing` registers `PoreShape(tuple(parameters), draw=draw)` and records
`handed_digest(draw)` under `pore_shape`.

Measured on the prototypes: `pnp`, classical, 1 M, 25 mV, `h` 13 nm, reservoir 50 nm, `maxh_nm` 50/12,
`wall_h_nm` 0.5, against `G = σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹`.

| Wall, trans to cis | Elements | Error of `G` |
|---|---|---|
| Cylinder, 2 nm | 1,031 | 0.154 % |
| Cone, 2 to 3 nm, an outline | 1,015 | 0.286 % |
| Cone, 2 to 3 nm, a drawing | 1,023 | 0.286 % |
| Cone, 2 to 4 nm | 1,068 | 0.739 % |
| Cone, 1.5 to 2.5 nm | 1,011 | 0.322 % |

The two current routes agree to 2 × 10⁻¹¹. A cylinder of 2 nm misses the 2-to-3 cone's value by 30.1 %. An
hourglass of three points meshes with two `wall` edges, and the arc's lumen at 1,056 elements.

**Item 5, the form.** In `io/case.py`:

```python
class ChargeForm(_Strict):
    name: str
    quantity: Literal["areal_charge_density", "volume_charge_density"]
    parameters: dict[str, Annotated[float, Field(allow_inf_nan=False)]] = Field(
        default_factory=dict
    )
    origin_nm: tuple[float, float]
    spacing_nm: tuple[float, float]
    shape: tuple[int, int]
    q_net_e: float | None = Field(default=None, allow_inf_nan=False)
    axis_cutoff_nm: float | None = Field(default=None, ge=0.0, allow_inf_nan=False)


class SuppliedCharge(SuppliedArtefact):
    form: ChargeForm | None = None
```

The tuples' members are finite; an unset `axis_cutoff_nm` takes the document's default. `SuppliedCharge._exactly_one_source`, replacing the parent's, admits exactly one
of `path`, `artefact` and `form`, and refuses `format` or `groups` beside `form`. `Inputs.charge` takes it. Each
field takes a description, as `FieldDocument`'s does. Where `inputs.charge` is set, `CaseArtefact` deletes its
`form` where None, beside its three. `io/variables.py:_kind` returns None for a tuple; `inputs.charge.form.parameters` joins
`DIMENSIONLESS`, its members' units read by item 1's rule. `validation/case_leaves.py` gains a row per leaf,
`stage`, `charge`; `CONFIGURATION_PATHS` one for `name` and one for `quantity`, each the supplied field's
description, recorded with the charge.

`require_runnable` refuses a supplied charge with neither `path` nor `form`. In `charge/fields.py`,
`CHARGE_FORMS = Registry("field form", door="charge_form", case_paths=("inputs.charge.form.name",))`, in
`REGISTRIES`. `case_field(form)` builds `FieldDocument(schema=FIELD_SCHEMA, name=form.name,
quantity=form.quantity, units=CANONICAL_UNITS[form.quantity], provenance=FieldProvenance(source="inputs.charge.form"),
form=FormSpec(...), q_net_e=...)`, with `axis_cutoff_nm` where set; raises its `ValidationError` as `FieldDocumentError` at
`inputs.charge.form`, and returns `ChargeField(document, load_grid(document, base=Path()), source=None)`.
`ChargeField.source` becomes `Path | None`; `read_fields` calls `case_field` where `resolved.charge.form` is set;
`ResolvedFields.summary` writes `document` and `document_sha256` only where `source` is set. `load_document`
refuses a document whose form `CHARGE_FORMS.used` returns: "form {name!r} is {package} {version}'s, and a
field document records no package: write it in the case at inputs.charge.form". `Registrar.charge_form`
registers `Form(builder, charge_parameter)` and records `handed_digest(builder)`.

**Item 6, the stage.** `pipeline/extension.py` gains
`INSTALLED_STAGES: Registry[FunctionStage] = Registry("installed stage", door="stage")`;
`function_stage(function, name, *, known, number)`, which holds `register_stage`'s four checks for both
callers; and `walked(stages)`, the installed stages, then `stages`, as one mapping. `selected_stages`, the
three `_Walk` constructions and `sweep/forecast.py:_order` take `walked(stages)`. `Registrar.stage` numbers a
stage one past `descriptions()`' highest and the installed ones, `known` being the pipeline's names and the
installed ones, and records `handed_digest(function)`. `Session.register_stage` numbers after both groups and
refuses an installed name; `Session.stages` lists the installed ones between the two. `_manifest` adds
`INSTALLED_STAGES.used(name).summary()` for each installed name in `walk.artefacts`. `pipeline/run.py` gains
`WALK_RECORDED = (INSTALLED_STAGES,)`, which `test_extensions.py`'s guard admits beside `REGISTRIES`.

**Item 7, the reproduction.** `check_extensions(manifest) -> tuple[EnvironmentDrift, ...]` calls
`extensions.load()`, then `extensions.used(kind, name)` for each entry of `inputs.extensions`. None raises
`ReproductionError(f"the run used the {kind} {name!r} of {package} {version}, which is not installed")`. A
registration whose package, version or digest differs is a drift named `extensions.<kind>.<name>`, its
`recorded` and `current` those three as a mapping. `reproduce` calls it after `check_inputs` and joins its
drifts to `check_environment`'s before its strict refusal.

**Item 9, the fixture.** `FIXTURE_DOORS_SOURCE` in `tests/conftest.py`, the package `nanopnp-fixture-doors`
2.0.0, in a site folder of its own:

```python
def _cone(parameters, thickness_nm):
    half = 0.5 * thickness_nm
    return [(parameters["trans_radius_nm"], -half), (parameters["cis_radius_nm"], half)]


def resistance(qoi):
    return {"resistance_ohm": 1.0 / qoi.summary["conductance_S"]}


def register(registrar):
    registrar.written_for(0)
    names = ("trans_radius_nm", "cis_radius_nm")
    registrar.pore_shape("fixture-cone", _cone, parameters=names)
    registrar.pore_drawing("fixture-drawn-cone", _drawn_cone, parameters=names)
    registrar.charge_form("fixture-ring", _ring, charge_parameter="charge_e")
    registrar.stage(resistance)
```

`_ring` is `charge/fields.py:_gaussian_ring`'s body with the elementary charge written in.
`_drawn_cone(parameters, thickness_nm, reservoir_radius_nm)` imports `netgen.occ` inside itself, draws the
lumen and the membrane as `occ.WorkPlane().MoveTo(…).LineTo(…).Close().Face()` polygons on `_cone`'s two
points, takes the reservoirs from `CylinderPore(1.0, thickness_nm, reservoir_radius_nm).faces()[2:]`, glues the
four, and names each edge by its midpoint `(r, z)`: `r = 0`, `axis`; `|z| < h/2`, `wall` where `r` is below
the reservoir's radius and `membrane_outer` at it; `|z| = h/2`, `interface` where `r` is below that mouth's
radius and `membrane` beyond; else `cis` for `z > 0` and `trans`.

Each cone's case is VER-85's `CASE` with `physics.model: pnp`, no `inputs.mesh`, `geometry: {pore: {shape:
<name>, trans_radius_nm: 2.0, cis_radius_nm: 3.0}, membrane: {thickness_nm: 13.0}, reservoir: {radius_nm:
50.0}}` and `numerics.mesh: {maxh_nm: 4.1667, wall_h_nm: 0.5}`. The form's case is a cylinder of 2 nm in a 13 nm
membrane, reservoir 20 nm, `maxh_nm` 1.0, `wall_h_nm` 0.5, with `inputs.charge.form: {name: fixture-ring,
quantity: areal_charge_density, parameters: {centre_r_nm: 6, centre_z_nm: 0, width_nm: 1, charge_e: -2},
origin_nm: [0, -6], spacing_nm: [0.1, 0.1], shape: [121, 121], q_net_e: -2}`, run with `--upto charge`. Measured
at the draft through a document of `gaussian_ring`: 2,200 elements, 1.5 s, `q_mesh_e` 6.8 × 10⁻⁵ from −2, the
quadrature leg 3.3 × 10⁻⁵ against 10⁻⁴.

### Work items

- [x] 1. `src/nanopnp/io/case.py`, `io/case_paths.py`, `io/variables.py`, `geometry/shapes.py` (the registry,
  the cylinder's entry, `numbers_of`), `geometry/pore.py`, `geometry/region.py`, `pipeline/checks.py`,
  `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_variables.py`: the keys (D2); done when those two test
  files, `tests/tier1/test_case_schema.py`, `test_case_json_schema.py`, `test_case_leaves.py`,
  `test_sweep_plan.py`, `test_idealised_pore.py` and `test_layering.py` pass. **Executor:** main
- [x] 2. `geometry/shapes.py`, `geometry/pore.py`, `geometry/region.py`, `mesh/idealised.py`, `plot/data.py`,
  `gui/web/plane.py`, `pipeline/registrar.py`, `core/extensions.py` (the kinds in `Registration`'s docstring),
  `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_extensions.py`: the outline (D1, D3); done when those
  two test files, `tests/tier1/test_region.py` and `test_stability_golden.py` pass. **Executor:** main
- [x] 3. `geometry/shapes.py`, `geometry/pore.py`, `geometry/region.py`, `plot/data.py`,
  `pipeline/registrar.py`, `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_extensions.py`: the drawing
  (D1, D3); done when those two test files and `tests/tier1/test_backend_guard.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `io/case.py`, `io/artefact.py`, `io/variables.py`, `io/defaults.py`, `validation/case_leaves.py`,
  `charge/fields.py`, `charge/stage.py`, `pipeline/checks.py`, `pipeline/registrar.py`,
  `tests/tier1/test_charge_forms.py`, `tests/tier1/test_extensions.py`: the form (D4); done when those two test
  files, `tests/tier1/test_charge_stage.py`, `test_case_leaves.py`, `test_manifest.py`, `test_variables.py` and
  `test_stability_golden.py` pass. **Executor:** main
- [x] 6. `pipeline/extension.py`, `pipeline/registrar.py`, `pipeline/run.py`, `sweep/forecast.py`,
  `api/session.py`, `tests/tier1/test_extensions.py`: the stage (D5); done when `tests/tier1/test_extensions.py`,
  `test_stages.py`, `test_run.py` and `test_stage_conformance.py` pass. **Executor:** main
- [x] 7. `api/reproduce.py`, `tests/tier1/test_extensions.py`: the reproduction (D6); done when
  `tests/tier1/test_extensions.py` passes. **Executor:** main
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. `tests/conftest.py`, `tests/tier2/test_installed_package.py`: VER-94 (D7); done when
  `tests/tier2/test_installed_package.py` passes. **Executor:** main
- [x] 10. `docs/guide/extensions.md` (the four doors, what a drawing names, the record and the reproduction),
  `docs/guide/case-files.md` (a shape's keys, `inputs.charge.form`), `changelog.d/wp7.08.md`, REV-6.17-1 and
  REV-6.17-3 to `status: fixed`, this plan's Outcome and `docs/plans/phase-7/current.md` (D8); done when
  `uv run just docs` builds and the land's push gate passes. **Executor:** main

> **Outcome — VER-94 measured, and a reproduction's hashes.** Each cone, the outline's and the drawn one,
> 1.403605 × 10⁻⁸ S against the closed form's 1.407632 × 10⁻⁸ S, 0.286 %; their electrolyte and membrane areas
> equal to 10⁻⁹; the ring's `q_mesh_e` 6.82 × 10⁻⁵ from −2; the eleven tests of the file 12 s. The solve key holds
> each extension's version, so a reproduction at 2.0.1 moved every hash from the solve on and exited 1: with an
> extension moved, `reproduce` now compares no artefact hash and says so in `Reproduction.unchecked`, and §5.5's
> NOTE states it (`d584d03`). `nanopnp env` lists four registrations, not five.
>
> **Outcome — the review.** `np-reviewer` fixed 10 of 12 findings, refuted 1 and left 1 to the author (REV-7.08-1,
> a curved mouth's samples in the workbench's wall line); the report is `docs/code_reviews/wp7.08.md`. A moved
> extension now excuses only the hashes its record keys (`Reproduction.unchecked`), and an outline whose wall runs back
> on itself is refused. **Measured (carry):** 1 session, 9 sub-agents, 3.1 agent hours, 8 touches; claude-fable-5-2
> 0.23 M out, 27 M cached, claude-opus-5-5 0.40 M out, 88 M cached, claude-sonnet-5-5 0.00 M out, 0 M cached.

### Verification

Each runs with `uv run pytest <file>`. Rows 1 to 5: `tests/tier2/test_installed_package.py`, in a fresh process
on the doors' distribution, beside VER-85's. Rows 6, 8 and 9: `tests/tier1/test_pore_shapes.py`, new; row 10:
`tests/tier1/test_charge_forms.py`, new.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| The outline's cone | 2 | VER-94 (a); FR-09; QR-14 | `nanopnp run` of `fixture-cone`'s case: `conductance_S` against `σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹`, `a` 2 nm, `b` 3 nm, `h` 13 nm, `σ` from `bulk_conductivity_S_m`; the manifest names the package, its version and `pore_shape fixture-cone` | 2 %, VER-17's; measured 0.29 %, a cylinder in its place 30 % |
| The drawn cone | 2 | VER-94 (b); FR-25 | `fixture-drawn-cone`'s case against the same form; its manifest names `pore_shape fixture-drawn-cone` and its region holds the outline cone's two areas; `nanopnp env` lists the four registrations | 2 %; measured 0.29 %. 10⁻⁹ on the areas |
| The form | 2 | VER-94 (c); FR-25 | The form's case to `charge`: the manifest's `charge.conservation.q_mesh_e` against −2, and `inputs.extensions` names `charge_form fixture-ring` | 10⁻³, `CONSERVATION_TOL`; measured 6.8 × 10⁻⁵ |
| The stage | 2 | VER-94 (d); FR-27 | The outline cone's run walked `resistance` last: its stored `resistance_ohm` is the reciprocal of the record's `conductance_S`; the manifest names `stage resistance`; a second run reads it stored | 10⁻¹²; exact |
| The reproduction | 2 | VER-94 (e); QR-08 | `nanopnp reproduce` of the outline cone's run with the package at 2.0.1: exit 0 and the two differences `extensions.pore_shape.fixture-cone` and `extensions.stage.resistance`; with `--strict-environment` a refusal naming them; with the package absent a refusal naming it and 2.0.0 | exact |
| The keys | 1 | VER-36; VER-71 | The cylinder's case hash and region key are D3's two. A cone's keys read back from a dump. An undeclared key and a missing one, a cylinder's `radius_nm` among them, are each refused at resolution, naming `geometry.pore.<name>`. A substitution at `geometry.pore.cis_radius_nm` moves the region key; a list there is refused naming the path. A case with no `geometry.pore` resolves | exact |
| `tests/tier1/test_variables.py` | 1 | VER-36 | At a shape's key and a form's parameter, an expression in nm resolves to its number and one in volts is refused naming the key; at a key with no unit suffix it is read as a pure number; `geometry.membrane.width_um` raises | exact |
| The outline | 1 | FR-09; VER-27 | A cone's and an hourglass's region: each face's area is its polygon's, the `wall` edges the outline's segments and the mouths `interface`. `wall_of` refuses each of its seven cases, one assertion each; a wall that crosses itself is a `RegionGateError`. A written record meshes with the shape removed in `PORE_SHAPES.scoped()`. The cylinder's `region.yaml` and summary hold no `wall_nm` | 10⁻⁹ on areas; exact |
| The drawing | 1 | FR-09; VER-27 | A drawn cone measures the outline cone's areas and counts, and an arc-walled lumen its arc's area. `drawn_region` refuses each of: a face missing, a face named twice, an unnamed edge, `wall` named `cis`, an `interface` named `wall`, no `wall` at all. A record whose drawing has changed is refused at `shape()`, and one whose shape is removed names the shape. Through an isolated registrar, an edited `draw` moves the region key | 10⁻⁹ on areas; exact |
| The form, Tier 1 | 1 | FR-27; IF-05 | A case form of `gaussian_ring` reads the grid and the stage-7 parameters of a document with the same form. `SuppliedCharge` refuses each of none, two and three of `path`, `artefact` and `form`, and `format` beside `form`. The case hashes of examples 02 and 03 are unchanged. A document that names a form an isolated registrar added is refused naming `inputs.charge.form`, through `load_field` and `load_solid_fraction`, one assertion each; one of the library's forms is read | exact |
| `tests/tier1/test_extensions.py` | 1 | FR-25; QR-14 | Every registry built with a door is in `REGISTRIES` or `WALK_RECORDED`, its door a kind `Registrar` records; the parametrised test covers `pore_shape` and `charge_form`, the latter on the quick-start case given an `inputs.charge.form` of `gaussian_ring`. Through an isolated registrar: a shape through either door and a form are in `ResolvedCase.extensions`; a stage a run walks is in the manifest's extensions and not in `ResolvedCase.extensions`; an installed stage is in `selected_stages`, in the walks of `_keying_walk`, `run_document` and `stage_inputs` and in the forecast's order, one assertion each, and walks before a session's own, which reads it and cannot take its name; `Registrar.stage` refuses each of `register_stage`'s four cases. `check_extensions`: an equal record gives none, another version one, another digest one, an absent one raises | exact |
| `tests/tier1/test_manifest.py`, `test_case_leaves.py` | 1 | VER-24; VER-71 | Every switch-typed field classified and every leaf owned, the form's among them | exact |
| `tests/tier1/test_stability_golden.py` | 1 | VER-62 | The push gate's two walks, on every land | 10⁻⁸ |
| `tests/tier1/test_layering.py`, `test_backend_guard.py` | 1 | VER-61; VER-65 | The measured relation equals `modularity-layering.yaml` | exact |

### Out of scope

- Shapes the project ships, and the workbench's shape picker: Phase 10's round (BC14); its form for a shape's
  numbers and a charge form: Phase 8.
- A form written in the case for `inputs.eps_r`: no phase entry asks for one; a document that names an installed
  form is refused there too.
- An analyte's shape and `nanopnp geometry <shape>`: no phase entry asks for them.

### Open questions

None: the author ruled each question (RUL-7.08-1 to RUL-7.08-4).
