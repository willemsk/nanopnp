"""One in-memory mesh, and every way in and out of it (IF-06, section 5.1)."""

from __future__ import annotations

import gzip
import logging
import zlib
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_GATE, NanopnpError, UnknownNameError, listed
from nanopnp.core.hashing import content_hash
from nanopnp.core.typing import Mesh
from nanopnp.io.artefact import MESH_ARTEFACT_SCHEMA

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import meshio
    import numpy as np

_LOGGER = logging.getLogger(__name__)

MESH_SCHEMA: str = MESH_ARTEFACT_SCHEMA
"""Stage 6: a tagged mesh, addressed by the content of its arrays and tag maps."""

TOL_NM = 1e-9
"""Tolerance on the out-of-plane coordinate of an ``(r, z)`` mesh, in nm.

Also the width of the axis band :meth:`MeshData._snap_to_axis` collapses to
``r = 0``: a femtometre, eleven orders below the smallest feature any pore
geometry of section 2.2 carries, so nothing physical can fall inside it.
"""

FORMATS: dict[str, str] = {
    "msh": "gmsh",
    "msh22": "gmsh",
    "msh41": "gmsh",
    "gmsh": "gmsh",
    "netgen": "netgen",
    "vol": "netgen",
}
"""``inputs.mesh.format`` spellings, mapped onto the two readers.

The MSH version is not a reader choice — meshio dispatches on the file's own
``$MeshFormat`` line — so ``msh22`` and ``msh41`` are the same route in and
differ only on the way out, where :func:`write_msh41` names the version it
writes.
"""

# Filename suffixes recognised when ``inputs.mesh.format`` is absent.
_SUFFIXES: dict[str, str] = {".msh": "gmsh", ".vol": "netgen", ".vol.gz": "netgen"}


UNGROUPED = "group-0"
"""What a cell in no physical group is called: Gmsh writes the tag 0 for it."""

SAVE_GROUPED = (
    "In Gmsh put each surface and each curve of the mesh in one physical group, and save the file "
    "again with 'Save all elements' off (Mesh.SaveAll = 0)."
)
"""How a file is saved from Gmsh so that it reads."""

_KINDS = {1: "curve", 2: "surface"}


class MeshFormatError(NanopnpError):
    """A mesh file cannot be read: unknown format, or unreadable contents."""

    exit_code = EXIT_GATE


class MeshDataError(NanopnpError):
    """A :class:`MeshData` is not a well-formed tagged mesh."""

    exit_code = EXIT_GATE


def detect_format(path: Path, declared: str | None = None) -> str:
    """Return the reader route, ``"gmsh"`` or ``"netgen"``, for ``path``.

    Raises
    ------
    MeshFormatError
        If the declared format is unknown, or none is declared and the suffix is unrecognised.
    """
    if declared is not None:
        route = FORMATS.get(declared.strip().lower())
        if route is None:
            known = ", ".join(sorted(FORMATS))
            raise MeshFormatError(
                f"inputs.mesh.format is {declared!r}. The readable formats are {known}.",
                case_paths=("inputs.mesh.format",),
            )
        return route
    name = path.name.lower()
    for suffix, route in _SUFFIXES.items():
        if name.endswith(suffix):
            return route
    known = ", ".join(sorted(_SUFFIXES))
    raise MeshFormatError(
        f"The format of {path.name!r} is not clear from its name. The recognised suffixes are "
        f"{known}. Rename the file, or name its format in inputs.mesh.format.",
        case_paths=("inputs.mesh.format",),
    )


@dataclass(frozen=True)
class MeshData:
    """A tagged two-dimensional mesh in the ``(r, z)`` half-plane, in nm.

    Parameters
    ----------
    triangles
        ``(m, 3)`` vertex indices, counter-clockwise for a positively oriented element.
    """

    vertices: np.ndarray
    triangles: np.ndarray
    triangle_material: np.ndarray
    materials: tuple[str, ...]
    edges: np.ndarray
    edge_group: np.ndarray
    boundaries: tuple[str, ...]

    def __post_init__(self) -> None:
        import numpy as np

        object.__setattr__(self, "vertices", np.ascontiguousarray(self.vertices, dtype=np.float64))
        object.__setattr__(self, "triangles", np.ascontiguousarray(self.triangles, dtype=np.int64))
        object.__setattr__(
            self, "triangle_material", np.ascontiguousarray(self.triangle_material, dtype=np.int64)
        )
        object.__setattr__(self, "edges", np.ascontiguousarray(self.edges, dtype=np.int64))
        object.__setattr__(
            self, "edge_group", np.ascontiguousarray(self.edge_group, dtype=np.int64)
        )
        object.__setattr__(self, "materials", tuple(self.materials))
        object.__setattr__(self, "boundaries", tuple(self.boundaries))
        self._snap_to_axis()
        self._validate()

    def _snap_to_axis(self) -> None:
        import numpy as np

        radii = self.vertices[:, 0]
        snapped = np.where(np.abs(radii) < TOL_NM, 0.0, radii)
        if not np.array_equal(snapped, radii):
            vertices = self.vertices.copy()
            vertices[:, 0] = snapped
            object.__setattr__(self, "vertices", vertices)

    def oriented_edges(self) -> np.ndarray:
        """Return the edges directed with the triangle of the first material by name on the left.

        NGSolve's normal follows the order an edge is added in, and the force traction reads it.
        An edge between two triangles of one material, which carries no side, is ascending.
        """
        import numpy as np

        if self.edges.shape[0] == 0:
            return self.edges
        n = self.vertices.shape[0]
        starts = self.triangles
        ends = np.roll(self.triangles, -1, axis=1)
        low = np.minimum(starts, ends).ravel()
        high = np.maximum(starts, ends).ravel()
        forward = (starts <= ends).ravel()
        # Ranked by name, as ``canonical`` orders the table: meshes of one content hash then agree.
        rank = np.argsort(np.argsort(np.array(self.materials)))
        material = np.repeat(rank[self.triangle_material], 3)
        half_key = low * n + high
        order = np.lexsort((material, half_key))
        half_key, material, forward = half_key[order], material[order], forward[order]

        edge_low = np.minimum(self.edges[:, 0], self.edges[:, 1])
        edge_high = np.maximum(self.edges[:, 0], self.edges[:, 1])
        key = edge_low * n + edge_high
        first = np.searchsorted(half_key, key)
        found = first < half_key.size
        first = np.where(found, first, 0)
        found &= half_key[first] == key
        following = np.minimum(first + 1, half_key.size - 1)
        tied = (
            found
            & (following != first)
            & (half_key[following] == key)
            & (material[following] == material[first])
        )
        ascending = np.where(found & ~tied, forward[first], True)
        given = self.edges[:, 0] <= self.edges[:, 1]
        # An edge no triangle touches keeps the direction it was given.
        ascending = np.where(found, ascending, given)
        oriented = np.where(
            ascending[:, None],
            np.stack([edge_low, edge_high], axis=1),
            np.stack([edge_high, edge_low], axis=1),
        )
        return np.ascontiguousarray(oriented, dtype=np.int64)

    def _validate(self) -> None:
        import numpy as np

        if self.vertices.ndim != 2 or self.vertices.shape[1] != 2:
            raise MeshDataError(
                f"The vertices have the shape {self.vertices.shape}. They must be an (n, 2) "
                "array of (r, z) in nm."
            )
        if self.triangles.ndim != 2 or self.triangles.shape[1] != 3:
            raise MeshDataError(
                f"The triangles have the shape {self.triangles.shape}. They must be an (m, 3) "
                "array."
            )
        if self.edges.ndim != 2 or self.edges.shape[1] != 2:
            raise MeshDataError(
                f"The edges have the shape {self.edges.shape}. They must be a (k, 2) array."
            )
        if self.triangle_material.shape != (self.triangles.shape[0],):
            raise MeshDataError(
                f"triangle_material has {self.triangle_material.shape} entries for "
                f"{self.triangles.shape[0]} triangles. It needs one entry for each triangle."
            )
        if self.edge_group.shape != (self.edges.shape[0],):
            raise MeshDataError(
                f"edge_group has {self.edge_group.shape} entries for {self.edges.shape[0]} "
                "edges. It needs one entry for each edge."
            )
        for table, label in ((self.materials, "material"), (self.boundaries, "boundary")):
            if len(set(table)) != len(table):
                raise MeshDataError(f"The {label} names must be unique. They are {listed(table)}.")
        n = self.vertices.shape[0]
        for index, label, limit in (
            (self.triangles, "triangle", n),
            (self.edges, "edge", n),
            (self.triangle_material, "triangle_material", len(self.materials)),
            (self.edge_group, "edge_group", len(self.boundaries)),
        ):
            if index.size and (int(index.min()) < 0 or int(index.max()) >= limit):
                raise MeshDataError(
                    f"{label} has an index out of range. Its indices span "
                    f"[{int(index.min())}, {int(index.max())}] against {limit} entries."
                )
        if self.triangles.size == 0:
            raise MeshDataError("The mesh has no triangle. It carries no domain to solve on.")
        unused = set(range(len(self.materials))) - set(np.unique(self.triangle_material).tolist())
        if unused:
            named = ", ".join(sorted(self.materials[i] for i in unused))
            raise MeshDataError(
                f"The table of material names holds names that no element uses: {named}."
            )
        unused_bc = set(range(len(self.boundaries))) - set(np.unique(self.edge_group).tolist())
        if unused_bc:
            named = ", ".join(sorted(self.boundaries[i] for i in unused_bc))
            raise MeshDataError(
                f"The table of boundary names holds names that no edge uses: {named}."
            )

    @property
    def element_count(self) -> int:
        """Number of triangles."""
        return int(self.triangles.shape[0])

    @property
    def vertex_count(self) -> int:
        """Number of vertices."""
        return int(self.vertices.shape[0])

    def material_of(self, name: str) -> np.ndarray:
        """Return the boolean mask of triangles carrying the material ``name``."""
        if name not in self.materials:
            raise UnknownNameError(
                f"The mesh has no material {name!r}. It carries {listed(self.materials)}."
            )
        mask: np.ndarray = self.triangle_material == self.materials.index(name)
        return mask

    def edges_of(self, name: str) -> np.ndarray:
        """Return the ``(k, 2)`` edges of the boundary group ``name``."""
        if name not in self.boundaries:
            raise UnknownNameError(
                f"The mesh has no boundary group {name!r}. It carries {listed(self.boundaries)}."
            )
        rows: np.ndarray = self.edges[self.edge_group == self.boundaries.index(name)]
        return rows

    def renamed(
        self, *, materials: dict[str, str] | None = None, boundaries: dict[str, str] | None = None
    ) -> MeshData:
        """Return this mesh with its name tables mapped; groups mapped onto one name merge."""
        import numpy as np

        def remap(
            table: tuple[str, ...], mapping: dict[str, str] | None, tags: np.ndarray
        ) -> tuple[tuple[str, ...], np.ndarray]:
            targets = [(mapping or {}).get(name, name) for name in table]
            merged: list[str] = []
            index = np.empty(len(targets), dtype=np.int64)
            for position, target in enumerate(targets):
                if target not in merged:
                    merged.append(target)
                index[position] = merged.index(target)
            return tuple(merged), index[tags] if tags.size else tags.copy()

        new_materials, triangle_material = remap(self.materials, materials, self.triangle_material)
        new_boundaries, edge_group = remap(self.boundaries, boundaries, self.edge_group)
        return replace(
            self,
            materials=new_materials,
            triangle_material=triangle_material,
            boundaries=new_boundaries,
            edge_group=edge_group,
        )

    def canonical(self) -> MeshData:
        """Return this mesh in the form its content hash is taken over.

        Raises
        ------
        MeshDataError
            If two vertices share a location.
        """
        import numpy as np

        order = np.lexsort((self.vertices[:, 1], self.vertices[:, 0]))
        vertices = self.vertices[order]
        if vertices.shape[0] > 1 and bool(np.any(np.all(np.diff(vertices, axis=0) == 0.0, axis=1))):
            raise MeshDataError(
                "Two vertices of this mesh share a location, so it has no canonical vertex order. "
                "A mesh with coincident vertices is degenerate."
            )
        renumber = np.empty(order.size, dtype=np.int64)
        renumber[order] = np.arange(order.size, dtype=np.int64)

        triangles = renumber[self.triangles]
        roll = np.argmin(triangles, axis=1)
        rows = np.arange(triangles.shape[0])[:, None]
        triangles = triangles[rows, (np.arange(3)[None, :] + roll[:, None]) % 3]
        material_names = np.array(self.materials)[self.triangle_material]
        triangle_order = np.lexsort(
            (triangles[:, 2], triangles[:, 1], triangles[:, 0], material_names)
        )

        edges = np.sort(renumber[self.edges], axis=1)
        group_names = np.array(self.boundaries)[self.edge_group]
        edge_order = np.lexsort((edges[:, 1], edges[:, 0], group_names))

        materials = tuple(sorted(self.materials))
        boundaries = tuple(sorted(self.boundaries))
        return MeshData(
            vertices=vertices,
            triangles=triangles[triangle_order],
            triangle_material=np.array(
                [materials.index(name) for name in material_names[triangle_order]], dtype=np.int64
            ),
            materials=materials,
            edges=edges[edge_order],
            edge_group=np.array(
                [boundaries.index(name) for name in group_names[edge_order]], dtype=np.int64
            ),
            boundaries=boundaries,
        )

    @property
    def content_hash(self) -> str:
        """The sha256 of this mesh's canonical form, as 64 hex characters."""
        form = self.canonical()
        return content_hash(
            MESH_SCHEMA,
            {
                "vertices": form.vertices,
                "triangles": form.triangles,
                "triangle_material": form.triangle_material,
                "materials": list(form.materials),
                "edges": form.edges,
                "edge_group": form.edge_group,
                "boundaries": list(form.boundaries),
            },
        )

    def summary(self) -> dict[str, object]:
        """Return the counts and name tables a manifest records."""
        return {
            "vertices": self.vertex_count,
            "elements": self.element_count,
            "edges": int(self.edges.shape[0]),
            "materials": list(self.materials),
            "boundaries": list(self.boundaries),
            "content_hash": self.content_hash,
        }


def read(path: Path, *, format: str | None = None) -> MeshData:
    """Read a tagged mesh from disk.

    Raises
    ------
    MeshFormatError
        If the format is unknown or the reader refuses the file.
    """
    route = detect_format(path, format)
    if not path.is_file():
        raise MeshFormatError(f"There is no mesh file at {path}.")
    if route == "gmsh":
        return _read_meshio(path)
    return _read_netgen(path)


def _gmsh_mesh(path: Path) -> meshio.Mesh:
    import meshio

    try:
        # Not ``meshio.read``, which ends the process with ``sys.exit(1)`` on a file it cannot
        # read, and tries ANSYS first for ``.msh``, printing an empty line to stdout (IF-02).
        return meshio.gmsh.read(str(path))
    except Exception as error:  # meshio raises a dozen unrelated types
        if "Incompatible cell data 'gmsh:physical'" in str(error):
            # meshio pairs the cell blocks with the groups by position, so one without breaks it.
            raise MeshFormatError(
                f"{path} holds cells in no physical group, points included, as Gmsh writes where "
                f"every element is saved. {SAVE_GROUPED}"
            ) from error
        reason = str(error) or "it is no Gmsh mesh"
        raise MeshFormatError(f"The meshio library cannot read {path}: {reason}") from error


def _read_meshio(path: Path) -> MeshData:
    import numpy as np

    mesh = _gmsh_mesh(path)
    points = np.asarray(mesh.points, dtype=np.float64)
    if points.ndim != 2 or points.shape[1] < 2:
        raise MeshFormatError(f"{path}: expected point coordinates, got shape {points.shape}.")
    if points.shape[1] > 2 and not bool(np.all(np.abs(points[:, 2]) <= TOL_NM)):
        raise MeshFormatError(
            f"{path} is a three-dimensional mesh. nanopnp solves the (r, z) half-plane and "
            "reads a mesh whose third coordinate is zero throughout.",
            rule=("CON-01",),
        )
    vertices = np.ascontiguousarray(points[:, :2])

    names = read_physical_names(path)
    physical = mesh.cell_data.get("gmsh:physical")
    blocks: dict[str, dict[int, list[np.ndarray]]] = {"triangle": {}, "line": {}}
    for position, block in enumerate(mesh.cells):
        if block.type == "vertex":
            _LOGGER.debug("ignoring %d %s cells in %s", len(block.data), block.type, path.name)
            continue
        if block.type not in blocks:
            # A dropped row of quads would leave a hole whose edge takes the free condition.
            raise MeshFormatError(
                f"{path} carries {len(block.data)} {block.type!r} cells. nanopnp solves on "
                "straight-sided triangles bounded by line segments. Without "
                "these cells the mesh has a hole whose edge carries no boundary condition. "
                "Mesh the region with linear triangles.",
                rule=("§5.2.2",),
            )
        connectivity = _whole_cells(block.data, 3 if block.type == "triangle" else 2, path)
        tags = (
            np.asarray(physical[position], dtype=np.int64)
            if physical is not None and position < len(physical)
            else np.zeros(len(connectivity), dtype=np.int64)
        )
        for tag in np.unique(tags):
            blocks[block.type].setdefault(int(tag), []).append(connectivity[tags == tag])

    def unnamed(dim: int, tag: int) -> str:
        # Gmsh numbers the groups of each dimension on its own, and one name for a surface and a
        # curve could only be mapped to a name that both may carry.
        other = 3 - dim
        both = tag in blocks["line" if other == 1 else "triangle"] and (other, tag) not in names
        return f"{_KINDS[dim]}-{tag}" if both and tag else f"group-{tag}"

    def table(kind: str, dim: int, width: int) -> tuple[tuple[str, ...], np.ndarray, np.ndarray]:
        table_names: list[str] = []
        rows: list[np.ndarray] = []
        group: list[np.ndarray] = []
        for tag, chunks in sorted(blocks[kind].items()):
            name = names.get((dim, tag), unnamed(dim, tag))
            if name in table_names:
                raise MeshFormatError(
                    f"{path}: two physical groups of dimension {dim} are both called {name!r}."
                )
            stacked = np.concatenate(chunks)
            table_names.append(name)
            rows.append(stacked)
            group.append(np.full(len(stacked), len(table_names) - 1, dtype=np.int64))
        if not rows:
            return (), np.zeros((0, width), dtype=np.int64), np.zeros(0, dtype=np.int64)
        return tuple(table_names), np.concatenate(rows), np.concatenate(group)

    materials, triangles, triangle_material = table("triangle", 2, 3)
    boundaries, edges, edge_group = table("line", 1, 2)
    if _repeats(triangles) or _repeats(edges) or _entity_in_two_groups(path):
        raise _repeated(path)
    if not materials:
        raise MeshFormatError(f"{path} holds no triangles, so there is nothing to solve on.")
    if not boundaries:
        raise MeshFormatError(
            f"{path} holds no boundary segments. The weak forms have no name to select on. "
            "Each boundary condition is imposed by name.",
            rule=("§5.3.1",),
        )
    return MeshData(
        vertices=vertices,
        triangles=triangles,
        triangle_material=triangle_material,
        materials=materials,
        edges=edges,
        edge_group=edge_group,
        boundaries=boundaries,
    )


def _whole_cells(cells: np.ndarray, width: int, path: Path) -> np.ndarray:
    import numpy as np

    # meshio shapes the cells of a file that is cut short into cells of fewer nodes.
    if cells.shape[1:] != (width,):
        raise MeshFormatError(f"{path} is not a whole Gmsh mesh. Export or copy it again.")
    return np.asarray(cells, dtype=np.int64)


def _repeats(cells: np.ndarray) -> bool:
    import numpy as np

    # MSH 2.2 writes a cell once for each of its groups, and Netgen's reader of it keeps them all.
    return len(np.unique(np.sort(cells, axis=1), axis=0)) != len(cells)


def _repeated(path: Path) -> MeshFormatError:
    return MeshFormatError(
        f"{path} holds cells that are repeated, or are in more than one physical group. Such a "
        "cell is integrated once for each copy, or loses all its names but one. Put each surface "
        "and each curve in one group.",
        rule=("QR-12",),
    )


def _entity_in_two_groups(path: Path) -> bool:
    import numpy as np

    # MSH 4 writes a cell once, on a curve or surface that lists its groups. meshio keeps the
    # first, and finds the others by a name, which a surface and a curve may share.
    with path.open("rb") as handle:
        version, text, word = b"", True, "u8"
        for raw in handle:
            section = raw.strip()
            if section == b"$MeshFormat":
                version, binary, size = handle.readline().split()[:3]
                text, word = binary == b"0", f"u{int(size)}"
            elif section == b"$Entities":
                break
            elif section in {b"$Nodes", b"$Elements"}:
                return False
        else:
            return False

        def take(kind: str, count: int) -> np.ndarray:
            return np.fromfile(handle, dtype=kind, count=count, sep=" " if text else "")

        for dimension, entities in enumerate(take(word, 4)[:3]):
            for _ in range(int(entities)):
                take("i4", 1)
                # A point has its place alone, and in MSH 4.0 a box as the others have.
                take("f8", 3 if dimension == 0 and version != b"4.0" else 6)
                groups = take("i4", int(take(word, 1)[0]))
                if dimension > 0:
                    if len(np.unique(np.abs(groups))) > 1:
                        return True
                    take("i4", int(take(word, 1)[0]))
    return False


def _read_netgen(path: Path) -> MeshData:
    import ngsolve as ngs

    if not _ends_whole(path):
        # Netgen ends the process on a file cut short, and reads a foreign one as no points.
        raise MeshFormatError(
            f"{path} is not a whole Netgen mesh: it has no 'endmesh' line. Export or copy it again."
        )
    try:
        mesh = ngs.Mesh(str(path))
    except Exception as error:
        raise MeshFormatError(f"Netgen cannot read {path}: {error}") from error
    data = from_ngsolve(mesh)
    if _repeats(data.triangles) or _repeats(data.edges):
        raise _repeated(path)
    return data


def _ends_whole(path: Path) -> bool:
    try:
        data = path.read_bytes()
        return b"endmesh" in (gzip.decompress(data) if path.suffix == ".gz" else data)
    except (EOFError, zlib.error, gzip.BadGzipFile):
        return False


def from_ngsolve(mesh: Mesh) -> MeshData:
    """Return the arrays and tag maps of an ``ngsolve.Mesh``."""
    import numpy as np

    ngmesh = mesh.ngmesh
    points = np.array([point.p for point in ngmesh.Points()], dtype=np.float64).reshape(-1, 3)
    if points.shape[1] > 2 and not bool(
        np.all(np.abs(points[:, 2]) <= TOL_NM)
    ):  # pragma: no cover - 3D mesh in ngsolve adapter
        raise MeshFormatError(
            "This is a three-dimensional mesh. nanopnp solves the (r, z) half-plane.",
            rule=("CON-01",),
        )
    vertices = np.ascontiguousarray(points[:, :2])

    elements = list(ngmesh.Elements2D())
    triangles = np.array(
        [[vertex.nr - 1 for vertex in element.vertices] for element in elements], dtype=np.int64
    )
    if not elements:
        raise MeshFormatError("The mesh holds no triangles, so there is nothing to solve on.")
    if triangles.shape[1] != 3:
        raise MeshFormatError("Only straight-sided triangles are supported.", rule=("§5.2.2",))
    material_names = [ngmesh.GetMaterial(element.index) for element in elements]
    segments = list(ngmesh.Elements1D())
    edges = np.array(
        [[vertex.nr - 1 for vertex in segment.vertices] for segment in segments], dtype=np.int64
    )
    boundary_names = [ngmesh.GetBCName(segment.index - 1) for segment in segments]

    def index(names: list[str]) -> tuple[tuple[str, ...], np.ndarray]:
        table: list[str] = []
        for name in names:
            if name not in table:
                table.append(name)
        return tuple(table), np.array([table.index(name) for name in names], dtype=np.int64)

    materials, triangle_material = index(material_names)
    boundaries, edge_group = index(boundary_names)
    return MeshData(
        vertices=vertices,
        triangles=triangles,
        triangle_material=triangle_material,
        materials=materials,
        edges=edges.reshape(-1, 2),
        edge_group=edge_group,
        boundaries=boundaries,
    )


def to_ngsolve(data: MeshData) -> Mesh:
    """Build an ``ngsolve.Mesh`` from ``data``, names and all."""
    import ngsolve as ngs
    from netgen.meshing import Element1D, Element2D, FaceDescriptor, MeshPoint, Pnt
    from netgen.meshing import Mesh as NetgenMesh

    ngmesh = NetgenMesh(dim=2)
    descriptors = []
    for position, name in enumerate(data.materials, start=1):
        descriptors.append(ngmesh.Add(FaceDescriptor(surfnr=position, domin=position, bc=position)))
        ngmesh.SetMaterial(position, name)
    points = [ngmesh.Add(MeshPoint(Pnt(float(r), float(z), 0.0))) for r, z in data.vertices]
    for triangle, material in zip(data.triangles, data.triangle_material, strict=True):
        ngmesh.Add(
            Element2D(descriptors[int(material)], [points[int(vertex)] for vertex in triangle])
        )
    for position, name in enumerate(data.boundaries, start=1):
        ngmesh.Add(FaceDescriptor(surfnr=position, domin=1, bc=position))
        ngmesh.SetBCName(position - 1, name)
    for edge, group in zip(data.oriented_edges(), data.edge_group, strict=True):
        ngmesh.Add(Element1D([points[int(edge[0])], points[int(edge[1])]], index=int(group) + 1))
    return ngs.Mesh(ngmesh)


def write_msh41(data: MeshData, path: Path, *, binary: bool = False) -> Path:
    """Write ``data`` as MSH 4.1 at ``path`` and return the path.

    Parameters
    ----------
    binary
        Whether to write the binary encoding; ASCII round-trips float64 exactly.
    """
    import meshio
    import numpy as np

    cells: list[tuple[str, np.ndarray]] = []
    tags: list[np.ndarray] = []
    entities: list[tuple[int, int, np.ndarray]] = []
    tag = 0
    for name in data.materials:
        tag += 1
        rows = data.triangles[data.material_of(name)]
        cells.append(("triangle", rows))
        tags.append(np.full(len(rows), tag, dtype=np.int64))
        entities.append((2, tag, rows))
    for name in data.boundaries:
        tag += 1
        rows = data.edges_of(name)
        cells.append(("line", rows))
        tags.append(np.full(len(rows), tag, dtype=np.int64))
        entities.append((1, tag, rows))

    mesh = meshio.Mesh(
        points=data.vertices,
        cells=cells,
        cell_data={"gmsh:physical": tags, "gmsh:geometrical": [block.copy() for block in tags]},
        point_data={"gmsh:dim_tags": _node_entities(data.vertex_count, entities)},
    )
    meshio.write(str(path), mesh, file_format="gmsh", binary=binary)
    named = [
        (dim, tag, name)
        for (dim, tag, _rows), name in zip(entities, data.materials + data.boundaries, strict=True)
    ]
    _insert_physical_names(path, named)
    return path


def _physical_names_block(named: list[tuple[int, int, str]]) -> bytes:
    lines = [b"$PhysicalNames", str(len(named)).encode("ascii")]
    lines += [f'{dim} {tag} "{name}"'.encode() for dim, tag, name in named]
    lines.append(b"$EndPhysicalNames")
    return b"\n".join(lines) + b"\n"


def _insert_physical_names(path: Path, named: list[tuple[int, int, str]]) -> None:
    raw = path.read_bytes()
    marker = b"$EndMeshFormat\n"
    start = raw.find(marker)
    if start < 0:
        raise MeshFormatError(
            f"{path}: meshio wrote no $EndMeshFormat, so this is not an MSH file."
        )
    cut = start + len(marker)
    path.write_bytes(raw[:cut] + _physical_names_block(named) + raw[cut:])


def read_physical_names(path: Path) -> dict[tuple[int, int], str]:
    """Return ``{(dimension, tag): name}`` from a file's ``$PhysicalNames`` section."""
    names: dict[tuple[int, int], str] = {}
    with path.open("rb") as handle:
        for raw in handle:
            line = raw.decode("utf-8", errors="replace").strip()
            if line == "$PhysicalNames":
                break
            if line in {"$Nodes", "$Elements"}:
                return names
        else:
            return names
        handle.readline()  # the count; the block ends at its own marker
        for raw in handle:
            line = raw.decode("utf-8", errors="replace").strip()
            if line == "$EndPhysicalNames":
                break
            dimension, tag, quoted = line.split(maxsplit=2)
            names[(int(dimension), int(tag))] = quoted.strip().strip('"')
    return names


def _node_entities(count: int, entities: list[tuple[int, int, np.ndarray]]) -> np.ndarray:
    import numpy as np

    candidates: dict[int, list[tuple[int, int]]] = {}
    members: dict[tuple[int, int], list[int]] = {}
    for dim, tag, rows in entities:
        nodes = [int(node) for node in np.unique(rows)]
        members[(dim, tag)] = nodes
        for node in nodes:
            candidates.setdefault(node, []).append((dim, tag))

    representative: dict[int, tuple[int, int]] = {}

    def augment(entity: tuple[int, int], seen: set[int]) -> bool:
        for node in members[entity]:
            if node in seen:
                continue
            seen.add(node)
            held = representative.get(node)
            if held is None or augment(held, seen):
                representative[node] = entity
                return True
        return False

    for dim, tag, _rows in entities:
        if not augment((dim, tag), set()):
            raise MeshDataError(
                f"The group with tag {tag} in dimension {dim} cannot take a node without "
                "leaving another group with none. This mesh has fewer nodes than groups."
            )

    assigned: dict[int, tuple[int, int]] = {
        node: min(options) for node, options in candidates.items()
    }
    assigned.update(representative)
    orphans = sorted(set(range(count)) - set(assigned))
    if orphans:
        raise MeshDataError(
            f"{len(orphans)} vertices belong to no element (first: {orphans[0]}). A mesh with "
            "unused vertices cannot be written as MSH, because every node needs an entity."
        )
    return np.array([assigned[node] for node in range(count)], dtype=np.int64)
