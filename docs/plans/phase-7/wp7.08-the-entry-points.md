# WP7.08 — The entry points

**Status: draft; the package's division is with the author.** Drafted on 3 December 2026 on the code at
`4e19fd5`, under `/np-carry`, by Fable 5.2 at high effort, and rewritten that day by a second helper on Fable 5.2
at high effort for the author's three answers. It inherits WP7.07's `core.registry.Registry` and
`pipeline.checks.REGISTRIES`, and WP6.17's registrar.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where the two disagree, the plan is wrong.

## In brief

**What changes.** An installed package can add a pore shape without editing the program, in two ways.
The short way is a function that returns the pore wall as a list of points; the program draws the rest, names
every surface, and meshes it like the cylinder. The general way is a function that returns the whole drawing;
the program checks that each surface is named for what it borders. A case names the shape and writes its
numbers beside the name, so a cone runs from a case file. Each run records the package it used. Cylinder cases
and their numbers do not change. The charge form, the pipeline step and the reproduction's check follow in a
second package.

**Cost.** One carried session, five to eight agent hours; your touches are four answers and two merges. The
second package: one more session, three to five agent hours, two merges.

**What could go wrong.** A shape drawn wrongly could still run: an outline that leaves the membrane or crosses
itself is refused, and a test solves a cone handed over each way against its formula, which a cylinder misses by
thirty percent. In a whole drawing the package decides which surface is the pore wall; the program checks only
that the names fit, and records the measured areas. A cylinder's stored results could be lost: a test holds
their identifiers. A mistyped key of a pore is refused when the case is checked, no longer when it is read.

**Your call.** Should the package be divided? *Recommendation:* two packages, the shape first; one plan cannot
hold all three wider answers within its limits.

## Execution brief

**Scope.** A pore shape from an installed package, through either of two doors on the registrar, behind
`geometry.pore.shape`, its numbers keys of `geometry.pore`, named in the manifest (RUL-P7.1-2; REV-6.17-1, in
part). No existing case, key or number moves.

**Dependencies.** WP7.07, merged.

**Pointers.** FR-09; FR-10; FR-25; FR-27; QR-13; QR-14; IF-03; IF-02's NOTE on generators; §5.3.1's NOTEs on
`geometry.pore` and on the schema's identifier; §5.2.2's NOTE on an idealised pore's size field; §5.5; VER-17;
VER-27; VER-36; VER-62; VER-71; VER-85; VER-94, proposed here; BC5; RUL-7.08-1 to RUL-7.08-3, to be recorded. The finishing commit amends §5.3.1's two NOTEs, §5.5 and §7.3, and writes VER-94's
rows.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What a pore shape hands over | Either of two, under one kind, `pore_shape`. `Registrar.pore_shape(name, outline, *, parameters)`: `outline` returns the lumen wall as `(r, z)` points in nm from the trans mouth to the cis mouth; the library draws the rest, names each edge by the faces it bounds, and refuses an outline that is not one. `Registrar.pore_drawing(name, draw, *, parameters)`: `draw` returns the whole region as one glued, named `netgen.occ` shape, refused unless each edge's name is one its faces admit | Ruled by the author, "Both doors now" (RUL-7.08-1). The library names an outline's `wall`, so PHY-09's charge and PHY-02's distance cannot miss it; a drawing names netgen's objects and chooses its own `wall`, which §5.5 says. The check's rule is decided by the plan |
| D2. A shape's numbers in the case | Keys of `geometry.pore` beside `shape`: `Pore` admits a finite number under any other name, and `radius_nm` stays declared, optional in the schema, the cylinder's. A shape declares its names; resolution refuses a key it does not declare and one the case lacks. `shape` is a string checked against the registry. A shape's key is a case path for a sweep, a substitution and an expression, its unit read from its suffix. The schema stays `nanopnp/case/v0.8` | Ruled by the author, "Keys of the pore itself" (RUL-7.08-2). A cylinder dumps as today, so no key moves; v0.8 is unreleased (§5.3.1's NOTE on the schema). The realisation is decided by the plan |
| D3. A shape's region | `geometry.shapes.PORE_SHAPES`, door `pore_shape`, in `REGISTRIES`. Stage 5 calls an outline, checks it and keeps it in the record as `wall_nm`, which the region key holds: stage 6, the plots and `nanopnp mesh` read the record alone. A drawing's key holds its registration's summary; its record is drawn again through the registry, and refused where it no longer measures as recorded. `cylinder` keeps `CylinderPore`'s drawing, and its keys, record and mesh stay | An outline's region file meshes with no extension loaded (FR-27); a drawing has no serial form, so its file needs its package. §5.2.2's NOTE holds the cylinder's mesh bit for bit (VER-62). Decided by the plan |
| D4. The tests | VER-94, Tier 2: a second fixture distribution with one cone through each door, each run by a fresh process against the cone's closed form; the mechanism is Tier 1. VER-85's distribution stays | The phase entry. Decided by the plan |
| D5. The interface | Two doors added: `API_VERSION` stays 0. `changelog.d/wp7.08.md` lists the doors, the schema's widening and a pore's unknown key, refused at resolution and no longer at validation | RUL-7.07-3; F4. Decided by the plan |

### Grounding

Each fact is read on `4e19fd5`, whose code `496f62b` holds unchanged.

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
  `validation/case_leaves.py` needs no row, and `field_path("radius_nm")` stays refused as naming two fields.
- `io/variables.py:_numeric_leaf` finds a numeric field in `_numeric()`, built from `case_fields`, and a
  mapping's member by its parent; `_expression_sites` passes over a string anywhere else, which then reaches
  validation as a string. `field_unit` reads a unit from the leaf's suffix, one of `SUFFIX_UNITS`, and raises
  for a path with none that `DIMENSIONLESS` does not list.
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
- `ResolvedCase.provenance` writes `extensions` into the solve key and `pipeline/run.py:_run_key` into the
  run's, each registration read by `pipeline/case.py:_extensions` over `REGISTRIES`.
- `pipeline/checks.py:selected_values` calls `io.case_paths.value_at` on each case path of a registry, and
  `value_at(document, "geometry.pore.shape")` raises `UnknownCasePathError` on a case with no `geometry.pore`.
  Today's seven registries name no path under an optional block; `check_document` and `_extensions` call it at
  every resolution.

**D4.**

- `tests/conftest.py:write_extension_distribution(directory, *, package, version, source)` writes a module and
  its `.dist-info`; `FIXTURE_EXTENSION_SOURCE` registers two variants. `test_installed_package.py:_cli` runs
  the command line in a fresh process on `PYTHONPATH`; its VER-85 tests assert one extension in a manifest and
  two registrations in `env`, and read `record["quantities"]["conductance_S"]`.
- `tests/tier2/test_access_conductance.py` exports `bulk_conductivity_S_m`, `PORE_RADIUS_NM` 2,
  `MEMBRANE_THICKNESS_NM` 13, `CONCENTRATION_M` 1, `BIAS_V` 0.025 and `TOLERANCE` 0.02.
- `tests/tier1/test_extensions.py`'s guard holds every registry built with a door in `REGISTRIES`, its door a
  first argument of a `_record` call in `Registrar`; its parametrised test registers through `_register_through`,
  a table by door, and selects at `case_paths[0]` on the quick-start case, which declares `geometry.pore`.
- The highest clause is VER-93.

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
path whose parent is in `extra_blocks()` and which `_declaration` does not find, and `field_unit` reads such a
path with no suffix of `SUFFIX_UNITS` as dimensionless.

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
registration.
`Registrar.pore_drawing` registers `PoreShape(tuple(parameters), draw=draw)` and records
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

**Item 5, the fixture.** `FIXTURE_SHAPES_SOURCE` in `tests/conftest.py`, the package `nanopnp-fixture-shapes`
2.0.0, in a site folder of its own:

```python
def _cone(parameters, thickness_nm):
    half = 0.5 * thickness_nm
    return [(parameters["trans_radius_nm"], -half), (parameters["cis_radius_nm"], half)]


def register(registrar):
    registrar.written_for(0)
    names = ("trans_radius_nm", "cis_radius_nm")
    registrar.pore_shape("fixture-cone", _cone, parameters=names)
    registrar.pore_drawing("fixture-drawn-cone", _drawn_cone, parameters=names)
```

`_drawn_cone(parameters, thickness_nm, reservoir_radius_nm)` imports `netgen.occ` inside itself, draws the
lumen and the membrane as `occ.WorkPlane().MoveTo(…).LineTo(…).Close().Face()` polygons on `_cone`'s two
points, takes the reservoirs from `CylinderPore(1.0, thickness_nm, reservoir_radius_nm).faces()[2:]`, glues the
four, and names each edge by its midpoint `(r, z)`: `r = 0`, `axis`; `|z| < h/2`, `wall` where `r` is below
the reservoir's radius and `membrane_outer` at it; `|z| = h/2`, `interface` where `r` is below that mouth's
radius and `membrane` beyond; else `cis` for `z > 0` and `trans`. Each case is VER-85's `CASE` with
`physics.model: pnp`, no `inputs.mesh`, `geometry: {pore: {shape: <name>, trans_radius_nm: 2.0, cis_radius_nm:
3.0}, membrane: {thickness_nm: 13.0}, reservoir: {radius_nm: 50.0}}` and `numerics.mesh: {maxh_nm: 4.1667,
wall_h_nm: 0.5}`.

### Work items

- [ ] 1. `src/nanopnp/io/case.py`, `io/case_paths.py`, `io/variables.py`, `geometry/shapes.py` (the registry,
  the cylinder's entry, `numbers_of`), `geometry/pore.py`, `geometry/region.py`, `pipeline/checks.py`,
  `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_variables.py`: the keys (D2); done when those two test
  files, `tests/tier1/test_case_schema.py`, `test_case_json_schema.py`, `test_case_leaves.py`,
  `test_sweep_plan.py`, `test_idealised_pore.py` and `test_layering.py` pass. **Executor:** main
- [ ] 2. `geometry/shapes.py`, `geometry/pore.py`, `geometry/region.py`, `mesh/idealised.py`, `plot/data.py`,
  `gui/web/plane.py`, `pipeline/registrar.py`, `core/extensions.py` (the kinds in `Registration`'s docstring),
  `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_extensions.py`: the outline (D1, D3); done when those
  two test files, `tests/tier1/test_region.py` and `test_stability_golden.py` pass. **Executor:** main
- [ ] 3. `geometry/shapes.py`, `geometry/pore.py`, `geometry/region.py`, `plot/data.py`,
  `pipeline/registrar.py`, `tests/tier1/test_pore_shapes.py`, `tests/tier1/test_extensions.py`: the drawing
  (D1, D3); done when those two test files and `tests/tier1/test_backend_guard.py` pass. **Executor:** main
- [ ] 4. Compaction checkpoint. **Executor:** main
- [ ] 5. `tests/conftest.py`, `tests/tier2/test_installed_package.py`: VER-94 (D4); done when
  `tests/tier2/test_installed_package.py` passes. **Executor:** main
- [ ] 6. `docs/guide/extensions.md` (the two doors), `docs/guide/case-files.md` (a shape's keys),
  `changelog.d/wp7.08.md`, REV-6.17-1's ruling line, this plan's Outcome and
  `docs/plans/phase-7/current.md` (D5); done when `uv run just docs` builds and the land's push gate passes.
  **Executor:** main

### Verification

Each runs with `uv run pytest <file>`. Rows 1 and 2: `tests/tier2/test_installed_package.py`, in a fresh
process on the shapes' distribution, beside VER-85's. Rows 3, 5 and 6: `tests/tier1/test_pore_shapes.py`, new.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| The outline's cone | 2 | VER-94 (a); FR-09; QR-14 | `nanopnp run` of `fixture-cone`'s case: `conductance_S` against `σ[h/(πab) + 1/(4a) + 1/(4b)]⁻¹`, `a` 2 nm, `b` 3 nm, `h` 13 nm, `σ` from `bulk_conductivity_S_m`; the manifest's one extension is the package, its version and `pore_shape fixture-cone` | 2 %, VER-17's; measured 0.29 %, a cylinder in its place 30 % |
| The drawn cone | 2 | VER-94 (b); FR-25 | `fixture-drawn-cone`'s case against the same form; its manifest names `pore_shape fixture-drawn-cone` and its region holds the outline cone's two areas; `nanopnp env` lists both registrations | 2 %; measured 0.29 %. 10⁻⁹ on the areas |
| The keys | 1 | VER-36; VER-71 | The cylinder's case hash and region key are D3's two. A cone's keys read back from a dump. An undeclared key and a missing one, a cylinder's `radius_nm` among them, are each refused at resolution, naming `geometry.pore.<name>`. A substitution at `geometry.pore.cis_radius_nm` moves the region key; a list there is refused naming the path. A case with no `geometry.pore` resolves | exact |
| `tests/tier1/test_variables.py` | 1 | VER-36 | At a shape's key, an expression in nm resolves to its number and one in volts is refused naming the key; at a key with no unit suffix it is read as a pure number | exact |
| The outline | 1 | FR-09; VER-27 | A cone's and an hourglass's region: each face's area is its polygon's, the `wall` edges the outline's segments and the mouths `interface`. `wall_of` refuses each of its seven cases, one assertion each; a wall that crosses itself is a `RegionGateError`. A written record meshes with the shape removed in `PORE_SHAPES.scoped()`. The cylinder's `region.yaml` and summary hold no `wall_nm` | 10⁻⁹ on areas; exact |
| The drawing | 1 | FR-09; VER-27 | A drawn cone measures the outline cone's areas and counts, and an arc-walled lumen its arc's area. `drawn_region` refuses each of: a face missing, a face named twice, an unnamed edge, `wall` named `cis`, an `interface` named `wall`, no `wall` at all. A record whose drawing has changed is refused at `shape()`, and one whose shape is removed names the shape. Through an isolated registrar, an edited `draw` moves the region key | 10⁻⁹ on areas; exact |
| `tests/tier1/test_extensions.py` | 1 | FR-25; QR-14 | The guard and the parametrised test cover `pore_shape`; a shape through either door is in `ResolvedCase.extensions` | exact |
| `tests/tier1/test_stability_golden.py` | 1 | VER-62 | The push gate's two walks | 10⁻⁸ |

### Out of scope

- The charge form written in the case (RUL-7.08-3), the installed stage and the extensions a reproduction
  compares (REV-6.17-3): the second package, proposed as WP7.19.
- Shapes the project ships, and the workbench's shape picker: Phase 10's round (BC14); its form for a shape's
  numbers: Phase 8.
- An analyte's shape and `nanopnp geometry <shape>`: no phase entry asks for them.

### Open questions

The package's division is with the author; this draft takes two packages.
