"""VER-27: the ingestion gate, the one place a mis-named boundary can be caught."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.core.errors import MissingFileError, listed
from nanopnp.core.stages import CancelFlag, Cancelled
from nanopnp.io.artefact import StageInputs
from nanopnp.io.case import CaseDocument
from nanopnp.io.store import Store
from nanopnp.mesh.adapter import MeshData, read, write_msh41
from nanopnp.mesh.ingest import (
    VOCABULARY,
    MeshVocabularyError,
    apply_groups,
    deployed_mesh,
    ingest,
    required_names,
)
from nanopnp.mesh.quality import MeshQualityError
from nanopnp.mesh.stage import MeshStage
from nanopnp.pipeline.case import loads_case, resolve
from tests import REPOSITORY

FILE_GROUPS = (
    "{PoreFluid: electrolyte, Membrane: membrane, "
    "Axis: axis, Wall: wall, Bilayer: membrane, Top: cis, Bottom: trans}"
)
"""The mapping the reference case supplies: every group of :func:`exported_mesh`."""


def exported_mesh(
    *,
    materials: tuple[str, ...] = ("PoreFluid", "Membrane"),
    boundaries: tuple[str, ...] = ("Axis", "Wall", "Bilayer", "Top", "Bottom"),
    slivered: bool = False,
) -> MeshData:
    vertices = np.array([[i / 2.0, j / 2.0] for j in range(3) for i in range(3)], dtype=float)
    if slivered:
        # Collapse the middle row onto the bottom one: every element of the lower
        # half becomes a sliver, and none of them is inverted.
        vertices[3:6, 1] = 0.002
    triangles = np.array(
        [
            row
            for j in range(2)
            for i in range(2)
            for row in (
                [3 * j + i, 3 * j + i + 1, 3 * j + i + 4],
                [3 * j + i, 3 * j + i + 4, 3 * j + i + 3],
            )
        ]
    )
    return MeshData(
        vertices=vertices,
        triangles=triangles,
        triangle_material=np.array([0, 0, 0, 0, 1, 1, 1, 1]),
        materials=materials,
        edges=np.array([[0, 3], [3, 6], [2, 5], [5, 8], [3, 4], [4, 5], [0, 1], [1, 2], [6, 7]]),
        edge_group=np.array([0, 0, 1, 1, 2, 2, 3, 3, 4]),
        boundaries=boundaries,
    )


def case_text(
    mesh_path: Path,
    *,
    groups: str = FILE_GROUPS,
    physics: str = "{model: pnp-ns, solid_permittivities: {membrane: 3.2}}",
    numerics: str = "{continuation: none}",
) -> str:
    return f"""
schema: nanopnp/case/v0.10
name: ingest-probe
inputs:
  mesh: {{path: {mesh_path}, format: gmsh, groups: {groups}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.1, ground: cis}}
physics: {physics}
numerics: {numerics}
"""


@pytest.fixture
def mesh_file(tmp_path: Path) -> Path:
    return write_msh41(exported_mesh(), tmp_path / "exported.msh")


def resolved_case(mesh_path: Path, **kwargs: str) -> tuple[CaseDocument, object]:
    document = loads_case(case_text(mesh_path, **kwargs))
    return document, resolve(document)


def test_ver27_the_required_names_come_from_the_case_and_not_from_a_list(
    mesh_file: Path,
) -> None:
    _, resolved = resolved_case(mesh_file)
    required = required_names(resolved)

    purposes = " | ".join(r.purpose for r in (*required.materials, *required.boundaries))
    assert "the fluid domains Nernst-Planck and the flow are solved on" in purposes
    # The bias is applied as BoundaryCF({ground: 0, driven: V}), so each
    # electrode is a requirement on its own and not merely an alternative.
    grounded = [r for r in required.boundaries if r.options == ("cis",)]
    driven = [r for r in required.boundaries if r.options == ("trans",)]
    assert len(grounded) == 1 and "grounded" in grounded[0].purpose
    assert len(driven) == 1 and "driven" in driven[0].purpose
    # Disjunctive: no-slip asks for the wall or the bilayer, not for both.
    no_slip = next(r for r in required.boundaries if "no-slip" in r.purpose)
    assert no_slip.options == ("wall", "membrane")
    assert no_slip.satisfied_by(frozenset({"wall"}))
    assert not no_slip.satisfied_by(frozenset({"axis", "cis"}))
    assert "axis" in required.names and "electrolyte" in required.names


def test_ver27_a_flow_free_model_does_not_require_a_no_slip_boundary(mesh_file: Path) -> None:
    _, resolved = resolved_case(
        mesh_file,
        physics=(
            "{model: pnp, flow: false, variable_density: false, "
            "inertia: false, solid_permittivities: {membrane: 3.2}}"
        ),
    )
    purposes = [r.purpose for r in required_names(resolved).boundaries]
    assert not any("no-slip" in purpose for purpose in purposes)
    assert not any("u_r = 0" in purpose for purpose in purposes)
    assert any("wall-distance sources" in purpose for purpose in purposes)


def test_ver27_the_distance_sources_are_required_even_with_every_wall_factor_off(
    mesh_file: Path,
) -> None:
    _, resolved = resolved_case(mesh_file)
    sources = [
        r for r in required_names(resolved).boundaries if "wall-distance sources" in r.purpose
    ]
    assert len(sources) == 1
    assert sources[0].options == ("wall",)


def test_ver27_the_mapping_renames_both_namespaces_and_records_what_it_did() -> None:
    mapped, applied = apply_groups(
        exported_mesh(),
        {
            "Axis": "axis",
            "Wall": "wall",
            "Bilayer": "membrane",
            "Top": "cis",
            "Bottom": "trans",
            "PoreFluid": "electrolyte",
            "Membrane": "membrane",
        },
    )
    assert set(mapped.materials) == {"electrolyte", "membrane"}
    assert set(mapped.boundaries) == {"axis", "wall", "membrane", "cis", "trans"}
    assert applied["Wall"] == "wall"
    # The flat map crosses the namespaces on purpose: one key, both tables.
    assert applied["Bilayer"] == "membrane" and applied["Membrane"] == "membrane"


def test_ver27_many_to_one_merges_the_groups_it_names() -> None:
    mesh = exported_mesh(boundaries=("Axis", "WallLower", "WallUpper", "Top", "Bottom"))
    mapped, _ = apply_groups(
        mesh,
        {
            "Axis": "axis",
            "WallLower": "wall",
            "WallUpper": "wall",
            "Top": "cis",
            "Bottom": "trans",
            "PoreFluid": "electrolyte",
            "Membrane": "membrane",
        },
    )
    assert mapped.boundaries.count("wall") == 1
    assert (
        mapped.edges_of("wall").shape[0]
        == mesh.edges_of("WallLower").shape[0] + mesh.edges_of("WallUpper").shape[0]
    )


def test_ver27_a_group_already_in_the_vocabulary_claims_itself() -> None:
    mesh = exported_mesh(
        materials=("electrolyte", "membrane"),
        boundaries=("axis", "wall", "membrane", "cis", "trans"),
    )
    mapped, applied = apply_groups(mesh, {})
    assert mapped.boundaries == mesh.boundaries
    assert applied["wall"] == "wall"


def test_ver27_an_unclaimed_group_aborts_and_says_why_a_free_boundary_is_silent() -> None:
    with pytest.raises(MeshVocabularyError) as raised:
        apply_groups(exported_mesh(), {"Axis": "axis"})
    message = str(raised.value)
    assert "'Wall'" in message and "'PoreFluid'" in message
    assert "silently free" in message
    assert raised.value.rule == ("NUM-06",)
    assert f"vocabulary names {listed(sorted(VOCABULARY))}." in message


def test_ver27_a_name_the_run_selects_on_and_no_group_supplies_aborts(mesh_file: Path) -> None:
    groups = (
        "{PoreFluid: electrolyte, Membrane: membrane, "
        "Axis: axis, Wall: interface, Bilayer: membrane, Top: cis, Bottom: trans}"
    )
    _, resolved = resolved_case(mesh_file, groups=groups)
    with pytest.raises(MeshVocabularyError) as raised:
        ingest(resolved.mesh, resolved)
    message = str(raised.value)
    assert "'wall'" in message
    assert "wall-distance sources" in message or "no-slip" in message
    assert "is silent" in message
    assert raised.value.rule == ("NUM-06", "QR-12")


def test_ver27_an_edge_of_the_fluid_in_no_group_aborts_and_is_not_left_open(
    tmp_path: Path,
) -> None:
    whole = exported_mesh()
    # The fluid's edge from 1 to 2; the membrane's own, from 7 to 8, is unnamed in every mesh here.
    kept = ~(whole.edges == [1, 2]).all(axis=1)
    assert kept.sum() == len(kept) - 1
    torn = replace(whole, edges=whole.edges[kept], edge_group=whole.edge_group[kept])
    _, resolved = resolved_case(write_msh41(torn, tmp_path / "torn.msh"))
    with pytest.raises(MeshVocabularyError, match="1 edge around its fluid") as raised:
        ingest(resolved.mesh, resolved)
    assert "(0.75, 0) nm" in str(raised.value)
    assert raised.value.rule == ("NUM-06", "QR-12")


@pytest.mark.parametrize("name", ["interface", "membrane_outer"])
def test_ver27_an_edge_of_the_fluid_named_after_a_seam_aborts_and_is_not_left_open(
    tmp_path: Path, name: str, caplog: pytest.LogCaptureFixture
) -> None:
    whole = exported_mesh()
    # The membrane's own rim, from 5 to 8, takes the name of a seam as before.
    rim = (whole.edges == [5, 8]).all(axis=1)
    whole = replace(
        whole,
        edge_group=np.where(rim, len(whole.boundaries), whole.edge_group),
        boundaries=(*whole.boundaries, "Rim"),
    )
    path = write_msh41(whole, tmp_path / "rim.msh")
    groups = FILE_GROUPS.replace("}", ", Rim: membrane_outer}")
    _, resolved = resolved_case(path, groups=groups)
    assert "membrane_outer" in ingest(resolved.mesh, resolved).data.boundaries

    _, resolved = resolved_case(
        path, groups=groups.replace("Bilayer: membrane", f"Bilayer: {name}")
    )
    with pytest.raises(MeshVocabularyError, match=f"2 edges .* with the name '{name}'") as raised:
        ingest(resolved.mesh, resolved)
    assert "(0.25, 0.5) nm" in str(raised.value)
    assert raised.value.rule == ("NUM-06", "QR-12")

    # A run that finished on it before is still read, and says so.
    with pytest.raises(MeshVocabularyError):
        deployed_mesh(resolved, None)
    with caplog.at_level("WARNING"):
        read = deployed_mesh(resolved, None, solved=True)
    assert name in read.data.boundaries
    assert f"with the name '{name}'" in caplog.text


def test_phy03_a_solid_domain_with_no_permittivity_aborts_naming_phy20(
    mesh_file: Path,
) -> None:
    _, resolved = resolved_case(mesh_file, physics="{model: pnp-ns}")
    with pytest.raises(MeshVocabularyError) as raised:
        ingest(resolved.mesh, resolved)
    assert "solid_permittivities" in str(raised.value)
    assert "3.2" in str(raised.value)


# PHY-20
def test_ver27_a_fluid_domain_needs_no_permittivity(mesh_file: Path) -> None:
    _, resolved = resolved_case(mesh_file)
    ingested = ingest(resolved.mesh, resolved)
    assert set(ingested.data.materials) == {"electrolyte", "membrane"}


# VER-10
def test_qr12_a_slivered_supplied_mesh_aborts_before_any_solve(tmp_path: Path) -> None:
    path = write_msh41(exported_mesh(slivered=True), tmp_path / "slivered.msh")
    _, resolved = resolved_case(path)
    with pytest.raises(MeshQualityError) as raised:
        ingest(resolved.mesh, resolved)
    assert raised.value.gate in {"minimum SICN", "minimum gamma"}


# FR-25
def test_ver27_the_gated_mesh_carries_what_the_gates_measured(mesh_file: Path) -> None:
    _, resolved = resolved_case(mesh_file)
    ingested = ingest(resolved.mesh, resolved)

    summary = ingested.summary()
    assert summary["source"] == "exported.msh"
    assert summary["content_hash"] == ingested.content_hash
    assert summary["groups"]["Wall"] == "wall"
    quality = summary["quality"]
    assert quality["elements"] == ingested.data.element_count
    assert quality["min_sicn"] > 0.3 and quality["min_gamma"] > 0.3
    assert quality["inverted"] == 0


def test_ver27_the_artefact_key_is_the_contents_and_the_mapping(
    mesh_file: Path, tmp_path: Path
) -> None:
    stage = MeshStage(workspace=tmp_path / "work")
    first = stage.key(StageInputs(resolved=resolve(loads_case(case_text(mesh_file)))))

    copied = tmp_path / "renamed.msh"
    copied.write_bytes(mesh_file.read_bytes())
    same = stage.key(StageInputs(resolved=resolve(loads_case(case_text(copied)))))
    assert same.hash == first.hash

    other_map = (
        "{PoreFluid: electrolyte, Membrane: membrane, "
        "Axis: axis, Wall: wall, Bilayer: wall, Top: cis, Bottom: trans}"
    )
    remapped = stage.key(
        StageInputs(resolved=resolve(loads_case(case_text(mesh_file, groups=other_map))))
    )
    assert remapped.hash != first.hash


# FR-27
def test_ver25_the_mesh_stage_reports_progress_ending_at_one(
    mesh_file: Path, tmp_path: Path
) -> None:
    reports: list[tuple[float, str]] = []
    stage = MeshStage(workspace=tmp_path / "work")
    artefact = stage.run(
        StageInputs(resolved=resolve(loads_case(case_text(mesh_file)))),
        progress=lambda fraction, message: reports.append((fraction, message)),
    )

    fractions = [fraction for fraction, _ in reports]
    assert fractions == sorted(fractions)
    assert fractions[-1] == pytest.approx(1.0)
    assert (
        artefact.hash
        == stage.key(StageInputs(resolved=resolve(loads_case(case_text(mesh_file))))).hash
    )
    assert artefact.payload["mesh"].is_file()
    # Written from the mapped mesh, so reading it back needs no mapping at all.
    written, applied = apply_groups(read(artefact.payload["mesh"]), {})
    assert set(written.boundaries) == {"axis", "wall", "membrane", "cis", "trans"}
    assert all(key == value for key, value in applied.items())


def test_ver25_a_cancelled_mesh_stage_writes_nothing(mesh_file: Path, tmp_path: Path) -> None:
    flag = CancelFlag()
    flag.cancel()
    with pytest.raises(Cancelled, match="mesh"):
        MeshStage(workspace=tmp_path / "work").run(
            StageInputs(resolved=resolve(loads_case(case_text(mesh_file)))), cancel=flag
        )
    assert not (tmp_path / "work").exists()


def test_a_mesh_named_by_store_key_is_the_stored_artefact(tmp_path: Path) -> None:
    quickstart = REPOSITORY / "examples/01-quickstart/quickstart.case.yaml"
    session = Session(Store(tmp_path / "store"), write=False)
    generated = session.run(Case.load(quickstart), upto="mesh").artefacts["mesh"]

    raw = yaml.safe_load(quickstart.read_text(encoding="utf-8"))
    del raw["geometry"]
    raw["numerics"].pop("mesh")
    raw["inputs"] = {"mesh": {"artefact": generated.hash}}
    named = tmp_path / "named.case.yaml"
    named.write_text(yaml.safe_dump(raw), encoding="utf-8")

    result = session.run(Case.load(named), upto="mesh")
    assert result.artefacts["mesh"].hash == generated.hash
    mesh_record = next(record for record in result.stages if record.name == "mesh")
    assert mesh_record.cached
    resolved = resolve(loads_case(named.read_text(encoding="utf-8")))
    deployed = deployed_mesh(resolved, result.artefacts["mesh"])
    twin = deployed_mesh(resolve(loads_case(quickstart.read_text(encoding="utf-8"))), generated)
    assert deployed.data.element_count == twin.data.element_count
    assert deployed.content_hash == twin.content_hash

    missing = raw | {"inputs": {"mesh": {"artefact": "0" * 64}}}
    named.write_text(yaml.safe_dump(missing), encoding="utf-8")
    with pytest.raises(MissingFileError, match="0" * 64):
        session.run(Case.load(named), upto="mesh")
