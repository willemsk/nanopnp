"""VER-53: the size fields of a generated mesh, and the case keys that set them (FR-10, NUM-30)."""

from __future__ import annotations

import math
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.core.paths import profile_file
from nanopnp.geometry.profile import load_profile
from nanopnp.geometry.region import PAYLOAD_NAME, RegionRecord, read_region
from nanopnp.io.artefact import CASE_SCHEMA, StageInputs
from nanopnp.io.case import (
    CaseValidationError,
    UnsupportedCaseSection,
)
from nanopnp.io.store import Store
from nanopnp.materials.corrections import load_corrections
from nanopnp.mesh import meshers
from nanopnp.mesh.adapter import read as read_mesh
from nanopnp.mesh.generate import GATE_CONSTANTS, WallSizeGateError, sizing_parameters
from nanopnp.mesh.sizing import (
    EVEN_WALL_RULE,
    EXCLUSION_WALL_DIVISION,
    SIZES,
    WALL_CEILING_NM,
    WallSize,
    case_debye_length_nm,
    corrected_debye_ratio,
    cuts_even_wall,
    ionic_strength_M,
    predicted_wall_mean,
    resolve_wall_size,
    run_debye_record,
)
from nanopnp.mesh.stage import MeshStage
from nanopnp.pipeline.case import (
    load_case,
    loads_case,
    resolve,
)
from nanopnp.sweep.plan import SweepPlanError, plan_from_document
from nanopnp.validation.charged_tube import write_charged_tube
from tests import REPOSITORY
from tests.tier1.mesh.test_exclusion_shell import _outline

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.case import CaseDocument


def eps_r0(document: CaseDocument) -> float:
    return load_corrections(document.electrolyte.parameters).solvent.permittivity.eps_r0


def wall_size(document: CaseDocument) -> WallSize:
    return resolve_wall_size(document, permittivity_0=eps_r0(document))


CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: sizing
inputs:
  profile: {{path: {path}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: {concentration}
  temperature_K: {temperature}
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
{extra}"""
)

MESH_CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: supplied
inputs:
  mesh: {{path: pore.msh, format: msh41}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{membrane: 3.2}}}}
numerics:
  mesh: {{{mesh}}}
"""
)


def case(
    concentration: float = 1.0,
    temperature: float = 298.15,
    extra: str = "",
    path: Path | None = None,
) -> str:
    return CASE.format(
        path=path or profile_file("clya_reference_profile"),
        concentration=concentration,
        temperature=temperature,
        extra=extra,
    )


@pytest.mark.parametrize(
    ("concentration", "debye_nm", "auto_nm"),
    [
        (0.05, 1.357, 0.05),
        (1.0, 0.3035, 0.05),
        (3.0, 0.1752, 0.03505),
        (5.0, 0.1357, 0.02715),
    ],
)
def test_ver53_auto_is_the_ceiling_or_num30_whichever_is_finer(
    concentration: float, debye_nm: float, auto_nm: float
) -> None:
    wall = wall_size(loads_case(case(concentration)))
    assert wall.debye_length_nm == pytest.approx(debye_nm, abs=5e-4)
    assert wall.wall_h_nm == pytest.approx(auto_nm, abs=1e-4)
    assert wall.source == "auto"
    # ``auto`` at size_scale 1 is never coarser than NUM-30; only a scale or an
    # explicit size makes it so, and that is recorded rather than refused.
    assert wall.coarser_than_num30 is False
    coarse = wall_size(
        loads_case(case(concentration, extra="numerics: {mesh: {size_scale: 4.0}}\n"))
    )
    assert coarse.coarser_than_num30 is (4.0 * auto_nm > debye_nm / 5.0)


def test_ver53_num30_alone_would_be_coarse_at_low_salt() -> None:
    low = wall_size(loads_case(case(0.05)))
    high = wall_size(loads_case(case(3.0)))
    assert low.debye_target_nm == pytest.approx(0.27, abs=2e-3)
    assert high.debye_target_nm == pytest.approx(0.035, abs=1e-4)
    assert low.wall_h_nm == WALL_CEILING_NM


def test_ver53_the_crossover_is_at_1_4741_molar() -> None:
    from nanopnp.core.constants import FARADAY, GAS_CONSTANT, VACUUM_PERMITTIVITY
    from nanopnp.core.scaling import REFERENCE_PERMITTIVITY

    crossover_M = (
        VACUUM_PERMITTIVITY
        * REFERENCE_PERMITTIVITY
        * GAS_CONSTANT
        * 298.15
        / (2.0 * FARADAY**2 * (0.25e-9) ** 2)
        / 1e3
    )
    assert crossover_M == pytest.approx(1.4741, abs=1e-4)
    below = wall_size(loads_case(case(crossover_M * 0.999)))
    above = wall_size(loads_case(case(crossover_M * 1.001)))
    assert below.wall_h_nm == WALL_CEILING_NM
    assert above.wall_h_nm < WALL_CEILING_NM


def test_ver53_size_scale_multiplies_every_size_and_temperature_enters_as_sqrt_t() -> None:
    scaled = wall_size(loads_case(case(3.0, extra="numerics: {mesh: {size_scale: 2.0}}\n")))
    plain = wall_size(loads_case(case(3.0)))
    assert scaled.wall_h_nm == pytest.approx(2.0 * plain.wall_h_nm, rel=1e-15)
    table = SIZES.scaled(2.0).summary()
    for key, value in SIZES.summary().items():
        assert table[key] == pytest.approx(2.0 * float(value), rel=1e-15)  # type: ignore[arg-type]

    warm = wall_size(loads_case(case(3.0, temperature=350.0)))
    assert warm.debye_length_nm / plain.debye_length_nm == pytest.approx(
        math.sqrt(350.0 / 298.15), rel=1e-12
    )

    explicit = wall_size(
        loads_case(case(1.0, extra="numerics: {mesh: {wall_h_nm: 0.04, size_scale: 0.5}}\n"))
    )
    assert explicit.wall_h_nm == pytest.approx(0.02)
    assert explicit.source == "explicit"


def test_ver53_a_design_concentration_shares_the_mesh_at_and_above_it(tmp_path: Path) -> None:
    extra = "numerics: {mesh: {wall_for_concentration_M: 3.0}}\n"
    wall = {c: wall_size(loads_case(case(c, extra=extra))) for c in (2.0, 3.0, 4.0)}
    assert wall[2.0].key() == wall[3.0].key() == wall[4.0].key()
    assert wall[3.0].wall_h_nm == pytest.approx(wall_size(loads_case(case(3.0))).wall_h_nm)
    # Without the field the wall follows the salt above the ceiling.
    assert wall_size(loads_case(case(2.0))).key() != wall_size(loads_case(case(3.0))).key()

    plan = plan_from_document(_sweep(tmp_path / "designed", [2.0, 3.0], extra=extra))
    assert [point.parent for point in plan.points] == [None, 0]
    assert plan.warnings == ()
    plain = plan_from_document(_sweep(tmp_path / "plain", [2.0, 3.0]))
    assert [point.parent for point in plain.points] == [None, None]


def test_wall_sized_at_the_design_concentration_reports_the_runs_own_ratio() -> None:
    # The Debye length that sized the wall must not stand in for the run's own: the NUM-30
    # ratio of a salt above the design concentration would then read as met.
    extra = "numerics: {mesh: {wall_for_concentration_M: 2.0}}\n"
    wall = wall_size(loads_case(case(4.0, extra=extra)))
    sizing = case_debye_length_nm(
        loads_case(case(2.0)), permittivity_0=eps_r0(loads_case(case(2.0)))
    )
    assert wall.sizing_debye_length_nm == pytest.approx(sizing, rel=1e-12)
    assert wall.wall_h_nm == pytest.approx(min(WALL_CEILING_NM, sizing / 5.0), rel=1e-12)
    own = case_debye_length_nm(loads_case(case(4.0)), permittivity_0=eps_r0(loads_case(case(4.0))))
    assert wall.debye_length_nm == pytest.approx(own, rel=1e-12)
    assert wall.debye_target_nm == pytest.approx(own / 5.0, rel=1e-12)
    assert wall.coarser_than_num30 is True


# FR-48
def test_ver53_unequal_reservoirs_size_the_wall_at_the_larger_salt() -> None:
    # The thinner double layer sets the wall: sized at cis's alone, a saltier trans is coarse.
    for cis, trans in ((0.5, 3.0), (3.0, 0.5)):
        document = loads_case(
            case(cis).replace(
                f"concentration_M: {cis}\n",
                f"concentration_M: {cis}\n  trans_concentration_M: {trans}\n",
            )
        )
        assert ionic_strength_M(document) == 3.0
        assert wall_size(document) == wall_size(loads_case(case(3.0)))
        resolved = resolve(document)
        same = resolve(loads_case(case(3.0)))
        assert run_debye_record(resolved) == run_debye_record(same)
        wall = wall_size(document)
        assert corrected_debye_ratio(resolved, wall) == corrected_debye_ratio(same, wall)


def test_ver53_the_ionic_strength_weights_valence_squared() -> None:
    document = loads_case(case(0.5))
    assert ionic_strength_M(document) == pytest.approx(0.5)
    assert case_debye_length_nm(document, permittivity_0=eps_r0(document)) == pytest.approx(
        0.4292, abs=1e-4
    )


def test_ver53_the_recipe_carries_the_backend_the_sizes_and_the_gate() -> None:
    wall = wall_size(loads_case(case(3.0)))
    recipe = sizing_parameters(wall, SIZES)
    assert list(recipe) == ["backend", "wall", "table", "grading", "optsteps2d", "gate"]
    assert recipe["backend"] == "netgen"
    assert recipe["wall"] == wall.key()
    assert recipe["table"] == SIZES.summary()
    assert recipe["grading"] == 0.2
    assert recipe["optsteps2d"] == 5
    assert recipe["gate"] == dict(GATE_CONSTANTS)
    gmsh = sizing_parameters(wall, SIZES, "gmsh")
    assert gmsh["backend"] == "gmsh"
    assert "optsteps2d" not in gmsh
    assert gmsh["gmsh"]["algorithm"] == 6  # type: ignore[index]


def test_ver54_backend_gmsh_resolves_on_any_install() -> None:
    resolved = resolve(loads_case(case(extra="numerics: {mesh: {backend: gmsh}}\n")))
    assert resolved.document.numerics.mesh.backend == "gmsh"


@pytest.mark.parametrize(
    ("extra", "error", "fragment"),
    [
        (
            "numerics: {mesh: {boundary_layer: true}}\n",
            UnsupportedCaseSection,
            "A boundary layer comes after v1.0",
        ),
        (
            "geometry: {analyte: {shape: sphere, a_nm: 1.0}}\n",
            UnsupportedCaseSection,
            "geometry.analyte",
        ),
        (
            "geometry: {membrane: {thickness_nm: 0.0}}\n",
            CaseValidationError,
            "geometry.membrane.thickness_nm is 0.0",
        ),
        (
            "geometry: {membrane: {thickness_nm: .inf}}\n",
            CaseValidationError,
            "geometry.membrane.thickness_nm is inf",
        ),
        (
            "geometry: {reservoir: {radius_nm: -1.0}}\n",
            CaseValidationError,
            "geometry.reservoir.radius_nm is -1.0",
        ),
        (
            "geometry: {membrane: {centre_z_nm: .nan}}\n",
            CaseValidationError,
            "geometry.membrane.centre_z_nm is nan",
        ),
        (
            "numerics: {mesh: {wall_h_nm: 0.0}}\n",
            CaseValidationError,
            "numerics.mesh.wall_h_nm is 0.0",
        ),
        (
            "numerics: {mesh: {wall_h_nm: .nan}}\n",
            CaseValidationError,
            "numerics.mesh.wall_h_nm is nan",
        ),
    ],
)
def test_ver53_a_generated_mesh_s_refusals_name_the_key(
    extra: str, error: type[Exception], fragment: str
) -> None:
    with pytest.raises(error) as caught:
        resolve(loads_case(case(extra=extra)))
    assert fragment in str(caught.value)
    if "boundary_layer" in extra:
        assert getattr(caught.value, "rule", ()) == ("FR-11", "§5.2.2")


@pytest.mark.parametrize(
    ("mesh", "key"),
    [
        ("backend: gmsh", "numerics.mesh.backend"),
        ("wall_h_nm: 0.04", "numerics.mesh.wall_h_nm"),
        ("size_scale: 2.0", "numerics.mesh.size_scale"),
        ("boundary_layer: true", "numerics.mesh.boundary_layer"),
    ],
)
def test_ver53_a_mesh_key_beside_a_supplied_mesh_is_refused_naming_it(mesh: str, key: str) -> None:
    with pytest.raises(CaseValidationError, match=key.replace(".", r"\.")):
        loads_case(MESH_CASE.format(mesh=mesh))
    loads_case(MESH_CASE.format(mesh="wall_h_nm: auto, size_scale: 1.0"))


def _sweep(tmp_path: Path, values: list[float], extra: str = "") -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    base = tmp_path / "base.case.yaml"
    base.write_text(case(extra=extra), encoding="utf-8")
    sweep = tmp_path / "sweep.yaml"
    sweep.write_text(
        "schema: nanopnp/sweep/v0.5\n"
        "name: salt\n"
        f"base: {base}\n"
        "axes:\n"
        f"  - {{name: salt, path: electrolyte.concentration_M, values: {values}}}\n",
        encoding="utf-8",
    )
    return sweep


def test_ver53_a_salt_axis_is_a_barrier_only_where_it_moves_the_wall(tmp_path: Path) -> None:
    severed = plan_from_document(_sweep(tmp_path / "severed", [1.0, 3.0]))
    assert [point.parent for point in severed.points] == [None, None]
    assert any("electrolyte.concentration_M" in warning for warning in severed.warnings)

    chained = plan_from_document(_sweep(tmp_path / "chained", [0.1, 1.0]))
    assert [point.parent for point in chained.points] == [None, 0]
    assert chained.warnings == ()


def test_ver53_a_salt_point_with_no_wall_size_is_refused_naming_it(tmp_path: Path) -> None:
    with pytest.raises(SweepPlanError, match=r"electrolyte\.concentration_M = 0\.0.*positive"):
        plan_from_document(_sweep(tmp_path, [1.0, 0.0]))


def test_ver53_upstream_geometry_axes_are_barriers(tmp_path: Path) -> None:
    base = tmp_path / "base.case.yaml"
    base.write_text(case(extra="geometry: {membrane: {centre_z_nm: 0.0}}\n"), encoding="utf-8")
    sweep = tmp_path / "sweep.yaml"
    sweep.write_text(
        "schema: nanopnp/sweep/v0.5\n"
        "name: shift\n"
        f"base: {base}\n"
        "axes:\n"
        "  - {name: shift, path: geometry.membrane.centre_z_nm, values: [0.0, 0.1]}\n",
        encoding="utf-8",
    )
    plan = plan_from_document(sweep)
    assert [point.parent for point in plan.points] == [None, None]


SHIPPED_CASES = sorted((REPOSITORY / "examples").glob("*/*.case.yaml"))
"""Every case file the repository ships, each a document a user runs as written."""


@pytest.mark.parametrize("path", SHIPPED_CASES, ids=lambda path: path.name)
def test_ver53_the_mesher_and_the_sweep_plan_size_the_wall_at_one_eps_r0(path: Path) -> None:
    document = load_case(path)
    resolved = resolve(document)
    assert resolved.electrolyte.permittivity_0 == eps_r0(document)
    generated = resolve_wall_size(document, permittivity_0=resolved.electrolyte.permittivity_0)
    assert generated == wall_size(document)


def _tube_mesh(store: Store, tube: Path, mesh: str) -> tuple[str, str, int, dict[str, Any]]:
    text = tube.read_text(encoding="utf-8").replace("{size_scale: 5.0}", f"{{{mesh}}}")
    result = Session(store, write=False).run(Case.loads(text, base=tube.parent), upto="mesh")
    artefact = result.artefacts["mesh"]
    data = read_mesh(artefact.payload["mesh"])
    protein = int(np.count_nonzero(data.triangle_material == data.materials.index("protein")))
    sizing = artefact.parameters["sizing"]
    assert isinstance(sizing, dict)
    return result.artefacts["region"].hash, artefact.hash, protein, sizing["table"]


def test_ver53_typed_part_sizes_key_as_the_table_and_follow_the_scale(tmp_path: Path) -> None:
    # At size_scale 2 the tube's 1 nm protein band is sized by its own size, not its width.
    tube = write_charged_tube(tmp_path / "tube")
    store = Store(tmp_path / "store")
    region, mesh, protein, _ = _tube_mesh(store, tube, "size_scale: 2.0")
    table = (
        f"maxh_nm: {SIZES.global_nm}, sizes: {{protein_nm: {SIZES.protein_nm}, "
        f"electrolyte_nm: {SIZES.electrolyte_nm}, arc_nm: {SIZES.arc_nm}, "
        f"axis_in_pore_nm: {SIZES.axis_in_pore_nm}}}"
    )
    assert _tube_mesh(store, tube, f"size_scale: 2.0, {table}")[:2] == (region, mesh)

    doubled = f"sizes: {{protein_nm: {2.0 * SIZES.protein_nm}}}"
    moved_region, moved, thinned, scaled = _tube_mesh(store, tube, f"size_scale: 2.0, {doubled}")
    assert moved_region == region and moved != mesh
    assert thinned < protein
    assert scaled["protein_nm"] == 2.0 * 2.0 * SIZES.protein_nm
    assert _tube_mesh(store, tube, f"size_scale: 4.0, {doubled}")[3]["protein_nm"] == (
        2.0 * scaled["protein_nm"]
    )

    pore = (
        f"schema: {CASE_SCHEMA}\nname: cylinder\n"
        "geometry: {pore: {shape: cylinder, radius_nm: 2.0}}\n"
        "electrolyte:\n  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
        "  concentration_M: 0.1\n"
        "boundary_conditions: {bias_V: 0.05, ground: cis}\n"
        "physics: {model: pnp-ns, solid_permittivities: {membrane: 3.2}}\n"
        f"numerics: {{mesh: {{{doubled}}}}}\n"
    )
    with pytest.raises(CaseValidationError, match=r"numerics\.mesh\.sizes\.protein_nm"):
        resolve(loads_case(pore))
    resolve(loads_case(pore.replace(doubled, "maxh_nm: 4.0")))


# -- an outline of even edges -------------------------------------------------


@pytest.mark.parametrize("wall_h_nm", [0.05, 0.045, 0.04, 0.035, 0.0272, 0.0225])
def test_ver161_the_predicted_mean_of_equal_edges_is_its_closed_form(wall_h_nm: float) -> None:
    length_nm = 0.0625
    count = max(1, math.floor(length_nm / wall_h_nm + 0.4))
    assert predicted_wall_mean(np.full(160, length_nm), wall_h_nm) == pytest.approx(
        length_nm / (count * wall_h_nm), rel=1e-12
    )


def _region(store: Store, text: str) -> tuple[RegionRecord, dict[str, Any]]:
    document = Case.loads(text)
    region = Session(store, write=False).run(document, upto="region").artefacts["region"]
    record = read_region(region.payload[PAYLOAD_NAME])
    assert isinstance(record, RegionRecord)
    keyed = MeshStage().key(StageInputs(resolved=resolve(document), upstream={"region": region}))
    sizing = keyed.parameters["sizing"]
    assert isinstance(sizing, dict)
    return record, sizing


def test_ver161_the_even_wall_rule_leaves_the_reference_outline_alone(tmp_path: Path) -> None:
    # Were it to fire there, every mesh and every key of the comparison with the paper would move.
    record, sizing = _region(Store(tmp_path / "store"), case())
    assert "even_wall" not in sizing
    for wall_h_nm in (0.2, 0.05, 0.035, 0.0272):
        assert not cuts_even_wall(record, wall_h_nm)


def test_ver161_an_outline_of_even_edges_meshes_where_whole_edges_failed(
    tmp_path: Path, parallelogram_profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ends = np.asarray(load_profile(parallelogram_profile).vertices)
    loop = [
        (float(r_nm), float(z_nm))
        for start, end in zip(ends, np.roll(ends, -1, axis=0), strict=True)
        for count in [round(float(np.linalg.norm(end - start)) * 8.0)]
        for r_nm, z_nm in (start + (end - start) * step / count for step in range(count))
    ]
    even = _outline(tmp_path / "even.yaml", loop)
    extra = (
        "geometry: {reservoir: {radius_nm: 30.0}}\n"
        "numerics: {mesh: {wall_h_nm: 0.1, size_scale: 1.0, maxh_nm: 5.0}}\n"
    )
    text = case(path=even, extra=extra)
    record, sizing = _region(Store(tmp_path / "keyed"), text)
    assert cuts_even_wall(record, 0.1)
    assert sizing["even_wall"] == EVEN_WALL_RULE

    made = Session(Store(tmp_path / "cut"), write=False).run(Case.loads(text), upto="mesh")
    summary = made.artefacts["mesh"].summary["sizing"]
    assert isinstance(summary, dict)
    assert summary["even_wall"] == EVEN_WALL_RULE
    assert summary["wall_statistics"]["mean_ratio"] <= EXCLUSION_WALL_DIVISION

    monkeypatch.setattr(meshers, "cuts_even_wall", lambda *_: False)
    with pytest.raises(WallSizeGateError, match="mean wall segment length"):
        Session(Store(tmp_path / "whole"), write=False).run(Case.loads(text), upto="mesh")
