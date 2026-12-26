"""IF-06: the mesh seam, one in-memory mesh and every route in and out of it."""

import re
import struct
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import ngsolve as ngs
import numpy as np
import pytest

from nanopnp.core.errors import UnknownNameError
from nanopnp.mesh.adapter import (
    MeshData,
    MeshFormatError,
    from_ngsolve,
    read,
    read_physical_names,
    to_ngsolve,
    write_msh41,
)
from nanopnp.mesh.ingest import MeshVocabularyError, apply_groups
from nanopnp.mesh.primitives import SlabGeometry


def square_mesh(
    *,
    materials: tuple[str, str] = ("electrolyte", "membrane"),
    boundaries: tuple[str, str, str, str] = ("axis", "wall", "cis", "trans"),
) -> MeshData:
    vertices = np.array([[i / 2.0, j / 2.0] for j in range(3) for i in range(3)], dtype=float)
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
        edges=np.array([[0, 3], [3, 6], [2, 5], [5, 8], [0, 1], [1, 2], [6, 7], [7, 8]]),
        edge_group=np.array([0, 0, 1, 1, 2, 2, 3, 3]),
        boundaries=boundaries,
    )


SQUARE = square_mesh()
"""The reference mesh, built once; :class:`MeshData` is frozen."""


def replacing(**fields: object) -> MeshData:
    arguments: dict[str, object] = {
        "vertices": SQUARE.vertices,
        "triangles": SQUARE.triangles,
        "triangle_material": SQUARE.triangle_material,
        "materials": SQUARE.materials,
        "edges": SQUARE.edges,
        "edge_group": SQUARE.edge_group,
        "boundaries": SQUARE.boundaries,
    }
    arguments.update(fields)
    return MeshData(**arguments)  # type: ignore[arg-type]


def assert_same_mesh(left: MeshData, right: MeshData) -> None:
    a, b = left.canonical(), right.canonical()
    np.testing.assert_allclose(a.vertices, b.vertices, rtol=0.0, atol=0.0)
    np.testing.assert_array_equal(a.triangles, b.triangles)
    np.testing.assert_array_equal(a.triangle_material, b.triangle_material)
    np.testing.assert_array_equal(a.edges, b.edges)
    np.testing.assert_array_equal(a.edge_group, b.edge_group)
    assert a.materials == b.materials
    assert a.boundaries == b.boundaries
    assert a.content_hash == b.content_hash


def test_if06_meshdata_normalises_the_dtypes_the_hash_is_taken_over() -> None:
    narrow = replacing(
        vertices=SQUARE.vertices.astype(np.float32),
        triangles=SQUARE.triangles.astype(np.int32),
        triangle_material=SQUARE.triangle_material.astype(np.int32),
        edges=SQUARE.edges.astype(np.int32),
        edge_group=SQUARE.edge_group.astype(np.int32),
    )
    assert narrow.triangles.dtype == np.int64
    assert narrow.content_hash == SQUARE.content_hash


def test_if06_material_and_edge_selection_by_name() -> None:
    assert SQUARE.material_of("membrane").tolist() == [False] * 4 + [True] * 4
    np.testing.assert_array_equal(SQUARE.edges_of("cis"), np.array([[0, 1], [1, 2]]))
    with pytest.raises(UnknownNameError, match="no boundary group 'lateral'"):
        SQUARE.edges_of("lateral")


def test_if06_renamed_merges_the_groups_that_map_together() -> None:
    merged = SQUARE.renamed(boundaries={"cis": "wall", "trans": "wall"})
    assert merged.boundaries == ("axis", "wall")
    assert merged.edge_group.tolist() == [0, 0, 1, 1, 1, 1, 1, 1]
    assert len(merged.edges_of("wall")) == 6


def test_if06_the_content_hash_ignores_the_order_the_arrays_arrive_in() -> None:
    order = np.array([3, 0, 8, 4, 2, 1, 7, 6, 5])
    renumber = np.empty(9, dtype=np.int64)
    renumber[order] = np.arange(9)
    shuffled = MeshData(
        vertices=SQUARE.vertices[order],
        triangles=renumber[SQUARE.triangles][::-1],
        triangle_material=SQUARE.triangle_material[::-1],
        materials=SQUARE.materials,
        edges=renumber[SQUARE.edges][:, ::-1],
        edge_group=SQUARE.edge_group,
        boundaries=SQUARE.boundaries,
    )
    assert shuffled.content_hash == SQUARE.content_hash


def test_if06_the_content_hash_changes_when_one_edge_moves_group() -> None:
    moved = replacing(edge_group=np.array([0, 0, 1, 1, 2, 2, 2, 3]))
    assert moved.content_hash != SQUARE.content_hash


def test_if06_the_content_hash_changes_when_a_group_is_renamed() -> None:
    assert replacing(materials=("electrolyte", "protein")).content_hash != SQUARE.content_hash


def test_if06_the_content_hash_is_stable_across_processes(tmp_path: Path) -> None:
    path = tmp_path / "square.msh"
    write_msh41(SQUARE, path)
    script = (
        "import sys;"
        "from pathlib import Path;"
        "from nanopnp.mesh.adapter import read;"
        "sys.stdout.write(read(Path(sys.argv[1])).content_hash)"
    )
    # meshio.read writes a bare newline to stdout, so the digest is stripped.
    digests = {
        subprocess.run(
            [sys.executable, "-c", script, str(path)],
            check=True,
            capture_output=True,
            text=True,
            env={"PYTHONHASHSEED": seed, "PATH": ""},
        ).stdout.strip()
        for seed in ("1", "12345")
    }
    assert digests == {SQUARE.content_hash}


@pytest.mark.parametrize("binary", [False, True])
def test_if06_a_tagged_mesh_survives_an_msh41_round_trip(tmp_path: Path, binary: bool) -> None:
    path = write_msh41(SQUARE, tmp_path / f"square-{binary}.msh", binary=binary)
    back = read(path)
    assert back.boundaries == SQUARE.boundaries
    assert back.materials == SQUARE.materials
    assert_same_mesh(SQUARE, back)


def test_if06_ascii_msh41_is_bit_exact_on_float64(tmp_path: Path) -> None:
    awkward = SQUARE.vertices.copy()
    awkward[4] = [np.pi / 7.0, np.sqrt(2.0) / 3.0]
    exact = replacing(vertices=awkward)
    back = read(write_msh41(exact, tmp_path / "exact.msh"))
    assert back.canonical().vertices.tobytes() == exact.canonical().vertices.tobytes()


def test_if06_every_group_gets_its_own_physical_name(tmp_path: Path) -> None:
    path = write_msh41(SQUARE, tmp_path / "square.msh")
    assert sorted(read_physical_names(path).items()) == [
        ((1, 3), "axis"),
        ((1, 4), "wall"),
        ((1, 5), "cis"),
        ((1, 6), "trans"),
        ((2, 1), "electrolyte"),
        ((2, 2), "membrane"),
    ]


def test_if06_a_name_used_as_a_domain_and_as_a_boundary_survives(tmp_path: Path) -> None:
    mesh = square_mesh(materials=("cis", "trans"))
    back = read(write_msh41(mesh, tmp_path / "collide.msh"))
    assert back.materials == ("cis", "trans")
    assert back.boundaries == ("axis", "wall", "cis", "trans")
    assert_same_mesh(mesh, back)


def test_if06_the_hash_ignores_a_file_meshio_rewrote(tmp_path: Path) -> None:
    first = write_msh41(SQUARE, tmp_path / "first.msh")
    second = write_msh41(read(first), tmp_path / "second.msh", binary=True)
    assert first.read_bytes() != second.read_bytes()
    assert read(second).content_hash == SQUARE.content_hash


# CON-01
def test_if06_a_mesh_off_the_half_plane_is_refused(tmp_path: Path) -> None:
    path = write_msh41(SQUARE, tmp_path / "flat.msh")
    head, marker, rest = path.read_text().partition("$EndNodes")
    lifted = re.sub(
        r"^(\S+) (\S+) 0\.0+e\+00$", r"\1 \2 5.0e+00", head, count=1, flags=re.MULTILINE
    )
    assert lifted != head, "no node coordinate line was found to lift"
    path.write_text(lifted + marker + rest)
    with pytest.raises(MeshFormatError, match="three-dimensional"):
        read(path)


@pytest.mark.parametrize("kind", ["quad", "triangle6"])
def test_if06_a_cell_that_is_not_a_straight_sided_triangle_is_refused_not_dropped(
    tmp_path: Path, kind: str
) -> None:
    import meshio

    points = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0], [2.0, 0.0], [2.0, 1.0]])
    extra = (
        ("quad", np.array([[1, 4, 5, 2]]))
        if kind == "quad"
        else ("triangle6", np.array([[1, 4, 5, 0, 2, 3]]))
    )
    mesh = meshio.Mesh(
        points,
        [
            ("vertex", np.array([[0]])),
            ("line", np.array([[0, 1], [1, 4]])),
            ("triangle", np.array([[0, 1, 2], [0, 2, 3]])),
            extra,
        ],
        cell_data={
            "gmsh:physical": [np.array([3]), np.array([1, 1]), np.array([2, 2]), np.array([2])],
            "gmsh:geometrical": [np.array([1]), np.array([1, 1]), np.array([1, 1]), np.array([1])],
        },
    )
    path = tmp_path / f"{kind}.msh"
    # MSH 2.2: meshio's 4.1 writer wants entity tags for a mixed mesh, and the
    # reader takes either version through the same cell loop.
    meshio.write(str(path), mesh, file_format="gmsh22", binary=False)
    with pytest.raises(MeshFormatError, match=rf"1 '{kind}' cells"):
        read(path)


def test_if06_an_unnamed_surface_and_curve_of_one_number_can_each_be_mapped(
    tmp_path: Path,
) -> None:
    # Both were called group-1, so no mapping could make one a domain and the other a boundary.
    import meshio

    points = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    lines, triangles = np.array([[0, 1], [1, 2]]), np.array([[0, 1, 2], [0, 2, 3]])
    mesh = meshio.Mesh(
        points,
        [("line", lines), ("triangle", triangles)],
        cell_data={
            "gmsh:physical": [np.array([1, 2]), np.array([1, 1])],
            "gmsh:geometrical": [np.array([1, 2]), np.array([1, 1])],
        },
    )
    path = tmp_path / "unnamed.msh"
    meshio.write(str(path), mesh, file_format="gmsh22", binary=False)
    found = read(path)
    # A number that one dimension alone uses keeps the name it always had.
    assert (found.materials, found.boundaries) == (("surface-1",), ("curve-1", "group-2"))
    groups = {"surface-1": "electrolyte", "curve-1": "wall", "group-2": "axis"}
    mapped, _ = apply_groups(found, groups)
    assert (mapped.materials, mapped.boundaries) == (("electrolyte",), ("wall", "axis"))
    assert len(mapped.edges_of("wall")) == 1


@pytest.mark.parametrize("version", [2.2, 4.1])
def test_if06_a_gmsh_file_saved_with_all_elements_is_refused_with_how_to_save_it(
    gmsh_module: ModuleType, tmp_path: Path, version: float
) -> None:
    # The refusal gave the reader's own words, of cell data and blocks, or asked to map group-0.
    from nanopnp.mesh import gmsh_backend

    path = tmp_path / "all.msh"
    gmsh_backend.start()
    try:
        gmsh_module.option.setNumber("General.Terminal", 0)
        gmsh_module.model.add("square")
        gmsh_module.model.occ.addRectangle(0.0, 0.0, 0.0, 1.0, 1.0)
        gmsh_module.model.occ.synchronize()
        gmsh_module.model.addPhysicalGroup(2, [1], 1, "electrolyte")
        gmsh_module.model.addPhysicalGroup(1, [1, 2, 3, 4], 2, "wall")
        gmsh_module.model.mesh.generate(2)
        gmsh_module.option.setNumber("Mesh.MshFileVersion", version)
        gmsh_module.write(str(path))
        assert apply_groups(read(path), {})[0].boundaries == ("wall",)
        gmsh_module.option.setNumber("Mesh.SaveAll", 1)
        gmsh_module.write(str(path))
    finally:
        gmsh_module.finalize()
    with pytest.raises((MeshFormatError, MeshVocabularyError)) as refused:
        apply_groups(read(path), {})
    said = str(refused.value)
    assert "in no physical group" in said and "Mesh.SaveAll = 0" in said
    assert "cell_data" not in said and "blocks" not in said


def _regrouped(path: Path, dimension: int, tag: int, groups: str) -> Path:
    # Another list of physical tags for one entity of an ASCII MSH 4.1 file.
    head, section, rest = path.read_text().partition("$Entities\n")
    counts, *lines = rest.split("\n")
    assert counts.split()[0] == "0", "the writer names no points"
    first = 0 if dimension == 1 else int(counts.split()[1])
    place = next(k for k in range(first, len(lines)) if lines[k].split()[0] == str(tag))
    fields = lines[place].split()
    held = int(fields[7])
    lines[place] = " ".join([*fields[:7], groups, *fields[8 + held :]])
    path.write_text(head + section + "\n".join([counts, *lines]))
    return path


# QR-12
def test_if06_a_cell_in_two_groups_of_msh22_is_refused_and_not_integrated_twice(
    tmp_path: Path,
) -> None:
    import meshio

    path = write_msh41(SQUARE, tmp_path / "square.msh")
    mesh = meshio.gmsh.read(str(path))
    block, tags = mesh.cells[0], mesh.cell_data
    assert block.type == "triangle"
    mesh.cells.append(meshio.CellBlock("triangle", block.data))
    tags["gmsh:physical"].append(np.full(len(block.data), 7))
    tags["gmsh:geometrical"].append(tags["gmsh:geometrical"][0])
    mesh.field_data["fluid_again"] = np.array([7, 2])
    mesh.cell_sets = {}
    meshio.write(str(path), mesh, file_format="gmsh22", binary=False)
    with pytest.raises(MeshFormatError, match="more than one physical group"):
        read(path)


# QR-12
def test_if06_a_curve_or_surface_in_two_groups_of_msh41_does_not_lose_one(tmp_path: Path) -> None:
    # A domain and a boundary share the names cis and trans, so a group is not its name.
    mesh = square_mesh(materials=("cis", "trans"))
    names = read_physical_names(write_msh41(mesh, tmp_path / "whole.msh"))
    tags = {(dimension, name): tag for (dimension, tag), name in names.items()}
    wall, cis = tags[1, "wall"], tags[1, "cis"]
    for dimension, tag, groups in (
        (1, wall, f"2 {cis} {wall}"),
        (2, tags[2, "cis"], f"2 {tags[2, 'cis']} {tags[2, 'trans']}"),
    ):
        path = _regrouped(write_msh41(mesh, tmp_path / "two.msh"), dimension, tag, groups)
        with pytest.raises(MeshFormatError, match="more than one physical group"):
            read(path)


MSH40 = """$MeshFormat
4.0 0 8
$EndMeshFormat
$PhysicalNames
4
1 1 "axis"
1 2 "wall"
2 3 "electrolyte"
2 4 "membrane"
$EndPhysicalNames
$Entities
0 2 1 0
1 0 0 0 0 1 0 1 1 0
2 0 0 0 1 1 0 {wall} 0
1 0 0 0 1 1 0 1 3 2 1 2
$EndEntities
$Nodes
1 3
1 2 0 3
1 0 0 0
2 1 0 0
3 0 1 0
$EndNodes
$Elements
3 3
1 1 1 1
1 3 1
2 1 1 1
2 2 3
1 2 2 1
3 1 2 3
$EndElements
"""


# QR-12
def test_if06_a_curve_in_two_groups_of_msh40_does_not_lose_one(tmp_path: Path) -> None:
    path = tmp_path / "old.msh"
    path.write_text(MSH40.format(wall="1 2"))
    assert read(path).boundaries == ("axis", "wall")
    path.write_text(MSH40.format(wall="2 2 1"))
    with pytest.raises(MeshFormatError, match="more than one physical group"):
        read(path)


def test_if06_a_point_in_two_groups_leaves_a_sound_mesh_readable(tmp_path: Path) -> None:
    text = MSH40.format(wall="1 2")
    pointed = text.replace("0 2 1 0\n", "1 2 1 0\n1 0 0 0 0 0 0 2 8 9\n").replace(
        "3 3\n1 1 1 1\n", "4 4\n1 0 15 1\n4 1\n1 1 1 1\n"
    )
    assert pointed.count("\n") == text.count("\n") + 3
    path = tmp_path / "corner.msh"
    path.write_text(pointed)
    assert read(path).boundaries == ("axis", "wall")


# QR-12
def test_if06_a_binary_files_curve_in_two_groups_does_not_lose_one(tmp_path: Path) -> None:
    path = write_msh41(SQUARE, tmp_path / "square.msh", binary=True)
    data = path.read_bytes()
    # The four counts, then the first curve: its tag, its box of six numbers and its groups.
    place = data.index(b"$Entities\n") + len(b"$Entities\n") + 4 * 8 + 4 + 6 * 8
    held, group = struct.unpack_from("=qi", data, place)
    assert (held, group) == (1, 3)
    path.write_bytes(data[:place] + struct.pack("=qii", 2, 3, 4) + data[place + 12 :])
    with pytest.raises(MeshFormatError, match="more than one physical group"):
        read(path)


# QR-12
@pytest.mark.parametrize("text", ["", "<!DOCTYPE html><html>not found</html>"])
def test_if06_a_file_that_is_no_gmsh_mesh_is_refused_and_does_not_end_the_process(
    tmp_path: Path, text: str
) -> None:
    path = tmp_path / "download.msh"
    path.write_text(text)
    with pytest.raises(MeshFormatError, match="cannot read"):
        read(path)


# QR-12
@pytest.mark.parametrize("binary", [False, True])
def test_if06_a_gmsh_mesh_cut_short_never_reads_as_a_smaller_mesh(
    tmp_path: Path, binary: bool
) -> None:
    whole = write_msh41(SQUARE, tmp_path / "whole.msh", binary=binary)
    data = whole.read_bytes()
    cut = tmp_path / "cut.msh"
    # Inside the cells, where meshio shapes what is left into cells of fewer nodes.
    for end in range(data.index(b"$Elements"), data.index(b"$EndElements") - 1):
        cut.write_bytes(data[:end])
        try:
            found = read(cut)
        except MeshFormatError:
            continue
        assert_same_mesh(found, SQUARE)


# QR-12
def test_if06_a_netgen_mesh_that_repeats_its_cells_is_not_integrated_twice(tmp_path: Path) -> None:
    twice = replacing(
        triangles=np.vstack([SQUARE.triangles, SQUARE.triangles[:4]]),
        triangle_material=np.append(SQUARE.triangle_material, SQUARE.triangle_material[:4]),
    )
    path = tmp_path / "twice.vol"
    to_ngsolve(twice).ngmesh.Save(str(path))
    with pytest.raises(MeshFormatError, match="cells that are repeated"):
        read(path)


# QR-12
@pytest.mark.parametrize("kept", [0.0, 0.2])
def test_if06_a_netgen_mesh_cut_short_is_refused_and_does_not_end_the_process(
    tmp_path: Path, kept: float
) -> None:
    whole = tmp_path / "whole.vol"
    to_ngsolve(SQUARE).ngmesh.Save(str(whole))
    data = whole.read_bytes()
    cut = tmp_path / "cut.vol"
    cut.write_bytes(data[: int(kept * len(data))])
    assert read(whole).element_count == SQUARE.element_count
    with pytest.raises(MeshFormatError, match="not a whole Netgen mesh"):
        read(cut)


def test_if06_to_ngsolve_then_from_ngsolve_is_the_identity_on_the_tag_maps() -> None:
    mesh = square_mesh()
    ngmesh = to_ngsolve(mesh)
    assert set(ngmesh.GetMaterials()) == set(mesh.materials)
    assert set(ngmesh.GetBoundaries()) == set(mesh.boundaries)
    assert_same_mesh(mesh, from_ngsolve(ngmesh))


def test_if06_a_generated_mesh_round_trips_through_the_file_and_back() -> None:
    mesh = from_ngsolve(SlabGeometry(width_nm=2.0, height_nm=1.0).generate(maxh_nm=0.5))
    assert mesh.materials == ("electrolyte",)
    assert set(mesh.boundaries) == {"wall", "bulk", "lateral"}
    assert_same_mesh(mesh, from_ngsolve(to_ngsolve(mesh)))


def test_if06_a_generated_mesh_survives_the_archival_format(tmp_path: Path) -> None:
    mesh = from_ngsolve(SlabGeometry(width_nm=2.0, height_nm=1.0).generate(maxh_nm=0.5))
    back = read(write_msh41(mesh, tmp_path / "slab.msh"))
    assert_same_mesh(mesh, back)
    assert back.element_count == mesh.element_count


def test_a_reversed_boundary_segment_does_not_flip_the_normal() -> None:
    vertices = np.array([[0, 0], [1, 0], [1, 1], [0, 1], [1, 0.5]], dtype=float)
    triangles = np.array([[0, 1, 4], [0, 4, 2], [0, 2, 3]])
    reversed_segment = np.array([[0, 1], [4, 1], [4, 2], [2, 3], [3, 0]])
    data = MeshData(
        vertices,
        triangles,
        np.zeros(3, dtype=np.int64),
        ("electrolyte",),
        reversed_segment,
        np.array([0, 1, 1, 0, 0]),
        ("other", "right"),
    )
    mesh = to_ngsolve(data)
    normal = ngs.specialcf.normal(2)
    right = mesh.Boundaries("right")
    lower = ngs.Integrate(normal[0] * ngs.IfPos(0.5 - ngs.y, 1, 0), mesh, definedon=right)
    upper = ngs.Integrate(normal[0] * ngs.IfPos(ngs.y - 0.5, 1, 0), mesh, definedon=right)
    assert lower == pytest.approx(0.5)
    assert upper == pytest.approx(0.5)


def test_a_seam_normal_does_not_flip_with_the_order_of_the_material_table() -> None:
    vertices = np.array([[0, 0], [1, 0], [1, 1], [0, 1], [1, 0.5], [0, 0.5]], dtype=float)
    triangles = np.array([[0, 1, 4], [0, 4, 5], [5, 4, 2], [5, 2, 3]])
    edges = np.array([[0, 1], [1, 4], [4, 2], [2, 3], [3, 5], [5, 0], [5, 4]])
    group = np.array([0, 0, 0, 0, 0, 0, 1])

    def build(materials: tuple[str, str], tags: list[int]) -> MeshData:
        return MeshData(
            vertices, triangles, np.array(tags), materials, edges, group, ("outer", "seam")
        )

    forward = build(("a", "b"), [0, 0, 1, 1])
    swapped = build(("b", "a"), [1, 1, 0, 0])

    assert forward.content_hash == swapped.content_hash
    assert np.array_equal(forward.oriented_edges(), swapped.oriented_edges())
