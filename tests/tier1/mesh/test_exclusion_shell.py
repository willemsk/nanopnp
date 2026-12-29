"""VER-59: stage 5's ion-exclusion shell on a convex body (FR-15, FR-09, QR-12)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.geometry.profile import (
    PROFILE_SCHEMA,
    PoreProfile,
    ProfileProvenance,
    load_profile,
    min_feature_size,
    min_vertex_spacing,
    signed_area,
    write_profile,
)
from nanopnp.geometry.region import (
    EXCLUSION,
    RegionGateError,
    RegionRecord,
    RegionStage,
    build_region,
    derive_region,
    distance_to_loop,
    exclusion_shell,
    measure,
    name_region,
    read_region,
    region_graph,
    write_region,
)
from nanopnp.io.artefact import StageInputs
from nanopnp.io.case import (
    CaseValidationError,
    Membrane,
    Reservoir,
)
from nanopnp.materials.corrections import load_corrections
from nanopnp.mesh.generate import sizing_parameters, wall_statistics
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.mesh.sizing import (
    EXCLUSION_WALL_DIVISION,
    SIZES,
    WallSize,
    divided_wall_size,
    resolve_wall_size,
    wall_divisions,
)
from nanopnp.mesh.stage import MeshStage
from nanopnp.pipeline.case import loads_case, resolve

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.case import CaseDocument


def eps_r0(document: CaseDocument) -> float:
    return load_corrections(document.electrolyte.parameters).solvent.permittivity.eps_r0


def wall_size(document: CaseDocument) -> WallSize:
    return resolve_wall_size(document, permittivity_0=eps_r0(document))


# VER-31
OFFSET_NM = 0.25

H_C_NM = 0.05

CASE = """\
schema: nanopnp/case/v0.10
name: shell
inputs:
  profile: {{path: {path}}}
geometry: {{reservoir: {{radius_nm: 30.0}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
numerics: {{mesh: {{size_scale: {scale}}}}}
{charge}"""


def case_text(profile: Path, *, charge: str = "", scale: float = 5.0) -> str:
    return CASE.format(path=profile, charge=charge, scale=scale)


def _offset(a: float = OFFSET_NM) -> str:
    return f"charge: {{exclusion_offset_nm: {a}}}\n"


@pytest.fixture(scope="module")
def shelled(parallelogram_profile: Path, tmp_path_factory: pytest.TempPathFactory):
    work = tmp_path_factory.mktemp("shell")
    case = loads_case(case_text(parallelogram_profile, charge=_offset()))
    region = RegionStage(workspace=work / "region").run(StageInputs(resolved=resolve(case)))
    mesh = MeshStage(workspace=work / "mesh").run(
        StageInputs(resolved=resolve(case), upstream={"region": region})
    )
    return case, region, mesh


@pytest.fixture(scope="module")
def plain(parallelogram_profile: Path, tmp_path_factory: pytest.TempPathFactory):
    work = tmp_path_factory.mktemp("plain")
    case = loads_case(case_text(parallelogram_profile))
    return RegionStage(workspace=work / "region").run(StageInputs(resolved=resolve(case)))


def _record(artefact) -> RegionRecord:  # type: ignore[no-untyped-def]
    return read_region(Path(artefact.payload["region"]))


def test_ver59_every_wall_node_lies_within_the_band_about_the_exact_offset(shelled) -> None:
    case, region, mesh = shelled
    record = _record(region)
    data = deployed_mesh(resolve(case), mesh).data
    wall = data.boundaries.index("wall")
    nodes = np.unique(data.edges[data.edge_group == wall])
    distance = distance_to_loop(data.vertices[nodes], record.points())
    low = OFFSET_NM - max(H_C_NM**2 / OFFSET_NM, OFFSET_NM / 100.0)
    assert distance.min() >= low, distance.min()
    assert distance.max() <= OFFSET_NM + 1e-6, distance.max()
    shell = record.exclusion
    assert shell is not None
    assert shell.holes.count == 0
    assert low <= shell.distance_nm[0] <= shell.distance_nm[1] <= OFFSET_NM + 1e-6


def test_ver59_the_shell_is_one_face_named_wall_outside_and_interface_within(shelled) -> None:
    _, region, _ = shelled
    record = _record(region)
    shape = build_region(record)
    faces = [face for face in shape.faces if face.name == EXCLUSION]
    assert len(faces) == 1
    edges_of = {str(face.name): set(face.edges) for face in shape.faces}
    for edge in set(shape.edges):
        if edge.name == "wall":
            assert edge in edges_of[EXCLUSION] and edge in edges_of["electrolyte"]
        if edge in edges_of["protein"]:
            assert edge.name == "interface"
    seams = {edge for edge in edges_of[EXCLUSION] if edge.name == "interface"}
    assert seams & edges_of["protein"] and seams & edges_of["membrane"]
    assert set(record.face_areas_nm2) == {"electrolyte", "exclusion", "membrane", "protein"}


def test_ver59_a_body_edge_left_facing_the_electrolyte_beside_a_shell_is_refused(
    shelled,
) -> None:
    from shapely.geometry import Polygon, box

    _, region, _ = shelled
    record = _record(region)
    assert record.exclusion is not None
    cut = Polygon(record.exclusion.loop).difference(box(5.0, 0.9, 7.0, 1.7))
    loop = [(float(r), float(z)) for r, z in list(cut.exterior.coords)[:-1]]
    broken = record.model_copy(
        update={"exclusion": record.exclusion.model_copy(update={"loop": loop})}
    )
    with pytest.raises(RegionGateError) as raised:
        build_region(broken)
    message = str(raised.value)
    assert "facing the electrolyte beside an exclusion shell" in message
    r, z = (float(v) for v in re.findall(r"\(r, z\) = \(([-0-9.]+), ([-0-9.]+)\)", message)[0])
    assert 1.4 < z < 1.7 and r == pytest.approx(3.0 + (z + 3.0) / 2.0, abs=1e-6)


def test_ver59_the_membrane_chord_and_junction_are_the_shell_free_regions(shelled, plain) -> None:
    with_shell, without = _record(shelled[1]), _record(plain)
    assert with_shell.membrane == without.membrane
    assert with_shell.junction_nm == without.junction_nm
    assert with_shell.axis_split_nm == without.axis_split_nm
    assert with_shell.face_areas_nm2["membrane"] == pytest.approx(
        without.face_areas_nm2["membrane"], rel=1e-12
    )
    assert with_shell.face_areas_nm2["protein"] == pytest.approx(
        without.face_areas_nm2["protein"], rel=1e-12
    )


def test_ver59_an_offset_closing_the_constriction_is_refused_naming_its_z() -> None:
    points = np.array([(0.25, -3.0), (2.0, -3.0), (2.0, 3.0), (0.25, 3.0)])
    with pytest.raises(RegionGateError) as raised:
        exclusion_shell(points, OFFSET_NM, H_C_NM, reservoir_radius_nm=30.0)
    message = str(raised.value)
    assert "closes the constriction, over z = [" in message
    assert "least radius is 0.2500 nm" in message
    assert "a + h_c = 0.3000 nm" in message


def test_ver59_an_outer_surface_inside_the_bound_is_refused_naming_where(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from nanopnp.geometry.region import faces

    monkeypatch.setattr(faces, "EXCLUSION_QUAD_SEGS", 1)
    points = np.array([(2.0, -3.0), (3.0, -3.0), (6.0, 3.0), (5.0, 3.0)])
    with pytest.raises(RegionGateError) as raised:
        exclusion_shell(points, OFFSET_NM, H_C_NM, reservoir_radius_nm=30.0)
    message = str(raised.value)
    assert "exclusion shell thickness" in message
    assert "at least a - max(h_c^2/a, a/100) = 0.24000 nm" in message
    assert "(r, z) = (" in message


def test_ver59_a_necked_pocket_is_filled_and_recorded() -> None:
    points = np.array(
        [
            (3.0, -3.0),
            (5.0, -3.0),
            (5.0, 2.15),
            (4.6, 2.15),
            (4.6, 1.8),
            (3.8, 1.8),
            (3.8, 2.8),
            (4.6, 2.8),
            (4.6, 2.45),
            (5.0, 2.45),
            (5.0, 3.0),
            (3.0, 3.0),
        ]
    )
    shell = exclusion_shell(points, OFFSET_NM, H_C_NM, reservoir_radius_nm=30.0)
    assert shell.holes.count == 1
    assert 0.12 < shell.holes.area_nm2 < 0.15
    centre = shell.holes.centroids_nm[0]
    assert centre[1] == pytest.approx(2.3, abs=1e-9)
    assert 4.2 < centre[0] < 4.21


@pytest.mark.parametrize(
    ("charge", "fragments"),
    [
        (_offset(0.1), ("charge.exclusion_offset_nm", "geometry.density.grid_spacing_nm", "2 h_c")),
        (_offset(0.05), ("charge.exclusion_offset_nm", "geometry.density.grid_spacing_nm")),
    ],
)
def test_ver59_an_offset_at_most_twice_h_c_is_refused_naming_both_keys(
    parallelogram_profile: Path, charge: str, fragments: tuple[str, ...]
) -> None:
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(case_text(parallelogram_profile, charge=charge)))
    assert all(fragment in str(raised.value) for fragment in fragments), raised.value


def test_ver59_the_record_round_trips_and_rebuilds_without_shapely(
    shelled, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    record = _record(shelled[1])
    again = read_region(write_region(record, tmp_path / "region.yaml"))
    assert again == record
    monkeypatch.setitem(sys.modules, "shapely", None)
    areas, counts = measure(build_region(again))
    assert counts == record.edge_counts
    assert areas == pytest.approx(record.face_areas_nm2, rel=1e-12)


def test_ver59_the_offset_keys_stage_5_and_6_only_when_it_is_non_zero(
    parallelogram_profile: Path, shelled, plain
) -> None:
    _, region, mesh = shelled
    assert "exclusion" not in plain.parameters
    assert region.parameters["exclusion"] == {  # type: ignore[comparison-overlap]
        "offset_nm": OFFSET_NM,
        "h_c_nm": H_C_NM,
        "constants": {
            "join": "round",
            "quad_segs": 8,
            "closing": "2h_c",
            "holes": "filled",
            "resample": "L/floor(L/1.05h_c)",
            "spacing": "h_c",
            "axis_clearance": "h_c",
            "inner_bound": "max(h_c^2/a, a/100)",
        },
    }
    assert {k: v for k, v in region.parameters.items() if k != "exclusion"} == dict(
        plain.parameters
    )
    explicit = loads_case(case_text(parallelogram_profile, charge=_offset(0.0)))
    assert RegionStage().key(StageInputs(resolved=resolve(explicit))).hash == plain.hash
    assert mesh.parameters["sizing"]["exclusion"] == "wall_h_nm"  # type: ignore[index]
    assert (
        mesh.parameters["sizing"]["exclusion_wall"]  # type: ignore[index]
        == "ceil(L/(1.1 wall_h)) equal segments"
    )
    assert "exclusion" in mesh.parameters["materials"]  # type: ignore[operator]
    wall = wall_size(loads_case(case_text(parallelogram_profile, charge=_offset())))
    gmsh = sizing_parameters(wall, SIZES.scaled(wall.size_scale), "gmsh", exclusion=True)
    assert "exclusion_wall" not in gmsh
    assert gmsh["exclusion"] == "wall_h_nm"


@pytest.mark.parametrize(
    ("length_nm", "wall_h_nm", "count", "size_nm"),
    [
        (0.0525, 0.05, 1, 0.05),
        (0.0575, 0.05, 2, 0.02875),
        (0.0525, 0.045, 2, 0.02625),
        (0.0525, 0.035, 2, 0.02625),
        (0.0525, 0.0225, 3, 0.0175),
        (0.0525, 0.25, 1, 0.25),
    ],
)
def test_ver59_netgen_cuts_a_shell_wall_edge_into_equal_segments_of_at_most_1_1_h(
    length_nm: float, wall_h_nm: float, count: int, size_nm: float
) -> None:
    assert wall_divisions(length_nm, wall_h_nm) == count
    assert divided_wall_size(length_nm, wall_h_nm) == pytest.approx(size_nm, rel=1e-12)
    assert length_nm / count <= EXCLUSION_WALL_DIVISION * wall_h_nm


def test_ver59_the_shell_meshes_at_a_wall_target_its_whole_edges_failed(
    parallelogram_profile: Path, tmp_path: Path
) -> None:
    text = case_text(parallelogram_profile, charge=_offset(), scale=1.0)
    case = loads_case(text.replace("concentration_M: 1.0", "concentration_M: 3.0"))
    region = RegionStage(workspace=tmp_path / "region").run(StageInputs(resolved=resolve(case)))
    mesh = MeshStage(workspace=tmp_path / "mesh").run(
        StageInputs(resolved=resolve(case), upstream={"region": region})
    )
    target = wall_size(case).wall_h_nm
    assert target == pytest.approx(0.03505, abs=5e-5)
    shape = build_region(_record(region))
    expected = sum(
        wall_divisions(float(edge.mass), target) for edge in set(shape.edges) if edge.name == "wall"
    )
    data = deployed_mesh(resolve(case), mesh).data
    statistics = wall_statistics(data, target)
    assert expected <= statistics.count <= expected + 2
    assert statistics.mean_ratio <= EXCLUSION_WALL_DIVISION


def test_ver59_a_sweep_over_the_offset_severs_its_warm_starts(
    parallelogram_profile: Path, tmp_path: Path
) -> None:
    from nanopnp.sweep.plan import plan_from_document

    base = case_text(parallelogram_profile, charge=_offset(0.0))
    (tmp_path / "base.yaml").write_text(base, encoding="utf-8")
    roots = {}
    for key, values in (
        ("exclusion_offset_nm", "[0.0, 0.25]"),
        ("dielectric_transition_nm", "[0.0, 0.15]"),
    ):
        sweep = tmp_path / f"{key}.yaml"
        sweep.write_text(
            "schema: nanopnp/sweep/v0.5\nname: probe\nbase: base.yaml\naxes:\n"
            f"  - name: knob\n    path: charge.{key}\n    values: {values}\n",
            encoding="utf-8",
        )
        plan = plan_from_document(sweep, check_meshes=False)
        roots[key] = sum(1 for point in plan.points if point.parent is None)
        if key == "exclusion_offset_nm":
            assert any("charge.exclusion_offset_nm" in warning for warning in plan.warnings)
    assert roots == {"exclusion_offset_nm": 2, "dielectric_transition_nm": 1}


def test_ver59_the_gmsh_region_graph_reads_the_four_faces(shelled) -> None:
    record = _record(shelled[1])
    graph = region_graph(build_region(record), record)
    assert set(graph.faces) == {"electrolyte", "exclusion", "membrane", "protein"}
    assert graph.edge_counts() == record.edge_counts
    for name, area in record.face_areas_nm2.items():
        assert graph.area(name) == pytest.approx(area, rel=1e-9)


# FR-25
def test_ver59_the_manifest_lists_the_switch_and_the_mesh_material_deviation(
    parallelogram_profile: Path, tmp_path: Path
) -> None:
    from nanopnp.io.store import Store

    case = tmp_path / "shell.case.yaml"
    case.write_text(case_text(parallelogram_profile, charge=_offset()), encoding="utf-8")
    result = Session(Store(tmp_path / "store"), workspace=tmp_path / "work").run(
        Case.load(case), upto="mesh"
    )
    manifest = result.manifest
    paths = [deviation.path for deviation in manifest.deviations]
    assert "charge.exclusion_offset_nm" in paths
    sources = [deviation.source for deviation in manifest.contributed_deviations]
    assert "mesh material 'exclusion'" in sources


def test_ver59_derive_region_at_zero_offset_runs_none_of_the_shell(
    parallelogram_profile: Path, plain
) -> None:
    profile = load_profile(parallelogram_profile)
    record = derive_region(profile, Membrane(), Reservoir(radius_nm=30.0))
    assert record.exclusion is None
    assert record == _record(plain)
    shape = build_region(record)
    name_region(shape, reservoir_radius_nm=30.0)
    assert not any(face.name == EXCLUSION for face in shape.faces)


def test_ver59_the_keys_beside_a_supplied_mesh_or_without_a_profile_are_refused() -> None:
    mesh_case = (
        "schema: nanopnp/case/v0.10\nname: supplied\n"
        "inputs:\n  mesh: {path: pore.msh, format: msh41}\n"
        "electrolyte:\n  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
        "  concentration_M: 1.0\n"
        "boundary_conditions: {bias_V: 0.05, ground: cis}\n"
        "physics: {model: pnp-ns}\n"
    )
    for charge in (_offset(), "charge: {dielectric_transition_nm: 0.15}\n"):
        with pytest.raises(CaseValidationError) as raised:
            resolve(loads_case(mesh_case + charge))
        message = str(raised.value)
        assert "beside inputs.mesh" in message
        assert re.search(r"charge\.(exclusion_offset|dielectric_transition)_nm", message)


def _outline(path: Path, vertices: list[tuple[float, float]]) -> Path:
    points = np.asarray(vertices, dtype=np.float64)
    profile = PoreProfile(
        schema=PROFILE_SCHEMA,
        name="outline",
        provenance=ProfileProvenance(
            source="test",
            citation="tests/tier1/test_exclusion_shell.py",
            sha256="0" * 64,
            vertex_count=len(points),
            min_vertex_spacing_nm=min_vertex_spacing(points),
            min_feature_size_nm=min_feature_size(points),
            signed_area_nm2=signed_area(points),
        ),
        vertices=vertices,
    )
    return write_profile(profile, path)


def test_ver59_a_supplied_outlines_shell_takes_the_outlines_recorded_spacing(
    tmp_path: Path, parallelogram_profile: Path
) -> None:
    # A shell built on a grid its outline never had moves the wall a saved edit offsets from.
    corners = [(2.0, -3.0), (3.0, -3.0), (6.0, 3.0), (5.0, 3.0)]
    fine = _outline(tmp_path / "fine.yaml", [corners[0], (2.03, -3.0), *corners[1:]])
    resolved = resolve(loads_case(case_text(fine, charge=_offset(0.08))))
    assert resolved.shell_spacing_nm == pytest.approx(0.03, abs=1e-12)
    work = tmp_path / "work"
    region = RegionStage(workspace=work / "region").run(StageInputs(resolved=resolved))
    record = _record(region)
    assert record.exclusion is not None
    assert record.exclusion.h_c_nm == region.parameters["exclusion"]["h_c_nm"]  # type: ignore[index]
    assert record.exclusion.h_c_nm == pytest.approx(0.03, abs=1e-12)
    MeshStage(workspace=work / "mesh").run(
        StageInputs(resolved=resolved, upstream={"region": region})
    )
    with pytest.raises(CaseValidationError, match=r"2 h_c = 0\.06 nm") as refused:
        resolve(loads_case(case_text(fine, charge=_offset(0.05))))
    assert str(fine) in str(refused.value)

    # Four corners and a 1 nm shortest edge shell at the coarsest grid; one 0.01 nm edge, at the
    # finest, so a short edited edge does not refine the whole ring.
    coarse = resolve(loads_case(case_text(parallelogram_profile, charge=_offset())))
    assert (coarse.outline_spacing_nm, coarse.shell_spacing_nm) == (1.0, 0.05)
    with pytest.raises(CaseValidationError, match=r"records, 1 nm, held at the coarsest"):
        resolve(loads_case(case_text(parallelogram_profile, charge=_offset(0.1))))
    finest = _outline(tmp_path / "finest.yaml", [corners[0], (2.01, -3.0), *corners[1:]])
    edited = resolve(loads_case(case_text(finest, charge=_offset(0.2))))
    assert edited.shell_spacing_nm == 0.025

    # An outline the loader refuses is refused at resolve, naming its file.
    repeated = tmp_path / "repeated.yaml"
    text = fine.read_text(encoding="utf-8").replace("vertex_count: 5", "vertex_count: 6")
    repeated.write_text(text.replace("- [3.0, -3.0]", "- [3.0, -3.0]\n- [3.0, -3.0]"), "utf-8")
    with pytest.raises(CaseValidationError, match="(?s)" + re.escape(str(repeated)) + ".*coincide"):
        resolve(loads_case(case_text(repeated, charge=_offset(0.2))))

    # A derived outline's shell keys on its density grid, as before.
    derived = CASE_DERIVED.format(pdb=tmp_path / "absent.pdb", charge=_offset(0.2))
    found = resolve(loads_case(derived, base=tmp_path))
    assert (found.outline_spacing_nm, found.shell_spacing_nm) == (None, 0.025)
    with pytest.raises(CaseValidationError, match=r"geometry\.density\.grid_spacing_nm = 0\.025"):
        resolve(
            loads_case(
                derived.replace("exclusion_offset_nm: 0.2", "exclusion_offset_nm: 0.05"),
                base=tmp_path,
            )
        )


CASE_DERIVED = """\
schema: nanopnp/case/v0.10
name: derived
structure: {{source: {{path: {pdb}}}, symmetry: {{point_group: C12}}}}
geometry: {{density: {{grid_spacing_nm: 0.025}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
{charge}"""
