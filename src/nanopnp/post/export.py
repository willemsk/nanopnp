"""IF-07 field export: XDMF with HDF5 heavy data at the P2 nodes, VTK XML at the P3 nodes."""

from __future__ import annotations

import dataclasses
import json
import logging
import math
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nanopnp.charge.stage import ResolvedFields, fixed_charge_density, read_fields
from nanopnp.core.constants import FARADAY
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.hashing import canonical, decode_floats
from nanopnp.core.scaling import Scales
from nanopnp.core.typing import Expression, FESpace, Mesh
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
    concentration_field_name,
)
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS
from nanopnp.physics.interface import DIRICHLET_BULK, ModelSolution, PhysicsModel
from nanopnp.physics.registry import solves_transport, splits_pressure, transport_model
from nanopnp.post.fields import (
    FIELDS_FILE_SCHEMA,
    FieldInfo,
    SolutionFields,
    read_solution_fields,
    write_solution_fields,
)
from nanopnp.post.qoi import current_densities
from nanopnp.solve.state import STATE_FILENAME, STATE_KEY, check_corrections, restore

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.artefact import Artefact, StageInputs
    from nanopnp.io.resolved import ResolvedCase

__all__ = [
    "EXPORT_SCHEMA",
    "FIELDS_FILE_SCHEMA",
    "FIXED_CHARGE_ATTRIBUTE",
    "OMEGA_STEM",
    "OMEGA_W_STEM",
    "WALL_CURRENT_ORDER",
    "CellNodes",
    "ExportMetadata",
    "ExportedField",
    "FieldExport",
    "FieldInfo",
    "SampledFields",
    "SolutionFields",
    "attribute_name",
    "check_recorded",
    "current_density_name",
    "excess",
    "export_fields",
    "export_solution",
    "field_keys",
    "field_scale",
    "fields_of",
    "logarithmic_fields",
    "lumen_extent_nm",
    "osmotic_factor",
    "p2_nodes",
    "p3_nodes",
    "read_export_metadata",
    "read_solution_fields",
    "restored",
    "sample_at",
    "sampled_fields",
    "solution_fields",
    "wall_current_shares",
    "wall_currents",
    "write_solution_fields",
]

logger = logging.getLogger(__name__)

EXPORT_SCHEMA = "nanopnp/export/v0.10"

OMEGA_STEM = "fields_omega"

OMEGA_W_STEM = "fields_omega_w"

FIXED_CHARGE_ATTRIBUTE = "rho_fixed_C_m3"

MATERIAL_ID = "material_id"

WALL_DISTANCE = "wall_distance_nm"

_EDGES: tuple[tuple[int, int], ...] = ((0, 1), (1, 2), (2, 0))

WALL_CURRENT_ORDER = 6
"""The least quadrature order of each species' current into the wall."""

# The order NGSolve integrates a coefficient on the cells' edges at, at least, before a bonus.
_ELEMENT_BOUNDARY_ORDER = 5


class ExportedField(BaseModel):
    """One sampled field of an export: how it is read between its nodes, as `FieldInfo` states."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    order: int = Field(ge=1, le=3)
    logarithmic: bool
    osmotic_Pa_m3_mol: float = 0.0


class ExportMetadata(BaseModel):
    """The attributes of one exported pair, held in its ``.h5`` root or its ``.json`` file.

    Parameters
    ----------
    scales
        The §6.3 scale set, as :meth:`~nanopnp.core.scaling.Scales.summary` gives it.
    domain_materials
        The materials of the pair's own domain, ``omega`` or ``omega_w``.
    fields
        How each sampled field is read between its nodes, by attribute name.
    wall_current_A
        Each species' current into the boundary ``wall``; None where the model solves no
        transport.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    schema_: str = Field(default=EXPORT_SCHEMA, alias="schema")
    coordinate_units: Literal["nm"] = "nm"
    two_pi_applied: Literal[0] = 0
    scales: dict[str, float]
    materials: list[str]
    model: str
    domain: Literal["omega", "omega_w"]
    domain_materials: list[str]
    fields: dict[str, ExportedField]
    wall_current_A: dict[str, float] | None = None


@dataclass(frozen=True)
class CellNodes:
    """The nodes of a mesh's cells at order 2 or 3, or of a selection of its materials.

    Parameters
    ----------
    points_nm
        ``(n, 2)`` node coordinates in nm: vertices, then edge nodes, then centroids.
    cells
        ``(m, 6)`` or ``(m, 10)``, in the columns' order of
        :class:`~nanopnp.post.fields.SolutionFields`.
    """

    points_nm: np.ndarray
    cells: np.ndarray
    elements: tuple[int, ...]
    materials: tuple[str, ...]


@dataclass(frozen=True)
class FieldExport:
    """What one ``export_fields`` call wrote: the whole-domain and fluid-only pairs.

    A pair is ``(.xdmf, .h5)`` for six-node cells and ``(.vtu, .json)`` for ten-node cells.
    """

    omega: tuple[Path, Path]
    omega_w: tuple[Path, Path] | None
    attributes: dict[str, tuple[str, ...]]

    def paths(self) -> tuple[Path, ...]:
        """Return every file written, in a stable order."""
        written = list(self.omega)
        if self.omega_w is not None:
            written.extend(self.omega_w)
        return tuple(written)


def attribute_name(field: str) -> str:
    """Return the SI attribute name of a model field, unit included."""
    if field == POTENTIAL:
        return "phi_V"
    if field == VELOCITY:
        return "u_m_s"
    if field == PRESSURE:
        return "p_Pa"
    return f"{field}_mol_m3"


def current_density_name(species: str) -> str:
    """Return the SI attribute name of one species' current density, ``j_<species>_A_m2``."""
    return f"j_{species}_A_m2"


def field_keys(model: PhysicsModel) -> dict[str, int]:
    """Return each key a solved state's fields file stores, with its number of components."""
    keys = {
        attribute_name(field.name): 2 if field.element == "vector_h1" else 1
        for field in model.fields
        if field.element != "number"
    }
    if solves_transport(model):
        keys.update({current_density_name(species): 2 for species in model.species})
    return keys


def field_scale(field: str, scales: Scales) -> float:
    """Return the scale that takes one field from nondimensional to SI."""
    if field == POTENTIAL:
        return scales.potential_V
    if field == VELOCITY:
        return scales.velocity_m_s
    if field == PRESSURE:
        return scales.pressure_Pa
    return scales.concentration_mol_m3


def logarithmic_fields(model: PhysicsModel) -> frozenset[str]:
    """Return the fields that hold ln c, the unknowns of the logarithmic branch; else none."""
    if not model.species or not transport_model(model).log_variables:
        return frozenset()
    return frozenset(concentration_field_name(species) for species in model.species)


def osmotic_factor(model: PhysicsModel) -> float:
    """Return ``F V_T``, the pressure in Pa of 1 mol/m^3 of ions, where the solve left it out.

    0 where the solved pressure is the physical one.
    """
    if not splits_pressure(model):
        return 0.0
    return FARADAY * model.scales.potential_V


def excess(concentrations: Sequence[np.ndarray], scales: Scales) -> np.ndarray:
    """Return ``sum_i (c_i - c_0)`` in mol/m^3, what the ions' osmotic pressure is of."""
    total = concentrations[0] - scales.concentration_mol_m3
    for values in concentrations[1:]:
        total = total + (values - scales.concentration_mol_m3)
    return total


def p2_nodes(mesh: Mesh, *, materials: str | None = None) -> CellNodes:
    """Return the P2 node set and six-node cells of ``mesh``."""
    return _cell_nodes(mesh, materials, 2)


def p3_nodes(mesh: Mesh, *, materials: str | None = None) -> CellNodes:
    """Return the P3 node set and ten-node cells of ``mesh``.

    Each edge holds two nodes at its thirds, and each cell one at its centroid.
    """
    return _cell_nodes(mesh, materials, 3)


def _cell_nodes(mesh: Mesh, materials: str | None, order: int) -> CellNodes:
    import ngsolve as ngs
    import numpy as np

    # Before compression vertex v is node v; edge e holds order - 1 nodes from nv + (order - 1) e,
    # from its lower-numbered vertex on; cell k holds nv + (order - 1) nedge + k at order 3.
    per_edge = order - 1
    vertices = np.array([vertex.point for vertex in mesh.vertices], dtype=float)
    on_edges = np.empty((mesh.nedge * per_edge, vertices.shape[1]), dtype=float)
    pair_to_edge: dict[frozenset[int], int] = {}
    for edge in mesh.edges:
        low, high = sorted(vertex.nr for vertex in edge.vertices)
        pair_to_edge[frozenset((low, high))] = edge.nr
        if order == 2:
            on_edges[edge.nr] = 0.5 * (vertices[low] + vertices[high])
        else:
            on_edges[2 * edge.nr] = (2.0 * vertices[low] + vertices[high]) / 3.0
            on_edges[2 * edge.nr + 1] = (vertices[low] + 2.0 * vertices[high]) / 3.0
    first_centroid = mesh.nv + per_edge * mesh.nedge

    keep = None if materials is None else mesh.Materials(materials).Mask()
    rows: list[list[int]] = []
    elements: list[int] = []
    centroids: list[np.ndarray] = []
    for element in mesh.Elements(ngs.VOL):
        if keep is not None and not keep[element.index]:
            continue
        ends = [vertex.nr for vertex in element.vertices]
        row = list(ends)
        for a, b in _EDGES:
            first = mesh.nv + per_edge * pair_to_edge[frozenset((ends[a], ends[b]))]
            nodes = [first + step for step in range(per_edge)]
            row.extend(nodes if ends[a] < ends[b] else nodes[::-1])
        if order == 3:
            row.append(first_centroid + element.nr)
        rows.append(row)
        elements.append(element.nr)
        centroids.append(vertices[ends].mean(axis=0))
    if not rows:
        raise InvalidValueError(
            f"No element of the mesh carries a material matching {materials!r}. "
            f"The mesh has {', '.join(mesh.GetMaterials())}."
        )

    names = mesh.GetMaterials()
    connectivity = np.array(rows, dtype=np.int64)
    points = [vertices, on_edges]
    if order == 3:
        held = np.full((mesh.ne, vertices.shape[1]), np.nan)
        held[elements] = centroids
        points.append(held)
    used = np.unique(connectivity)
    lookup = np.full(first_centroid + (mesh.ne if order == 3 else 0), -1, dtype=np.int64)
    lookup[used] = np.arange(used.size, dtype=np.int64)
    return CellNodes(
        points_nm=np.vstack(points)[used],
        cells=lookup[connectivity].astype(np.int32),
        elements=tuple(elements),
        materials=tuple(name for index, name in enumerate(names) if keep is None or keep[index]),
    )


def sample_at(
    mesh: Mesh,
    expression: Expression,
    points_nm: np.ndarray,
    *,
    order: int,
    dimension: int = 1,
    materials: str | None = None,
    carriers: dict[tuple[int, int], FESpace] | None = None,
) -> np.ndarray:
    """Return ``expression`` at ``points_nm``, through a whole-domain carrier.

    Parameters
    ----------
    dimension
        1 for a scalar, 2 for the ``(r, z)`` velocity.
    materials
        Region the field is defined on; None for all of Omega.
    """
    import ngsolve as ngs
    import numpy as np

    # A space with ``definedon`` returns zero at an interface node whose point search lands outside
    # the region; a whole-domain carrier is exact
    # (knowledge/07-software-stack/04-geometry-meshing-and-io.md).
    if carriers is None:
        carriers = {}
    space = carriers.get((order, dimension))
    if space is None:
        space = ngs.VectorH1(mesh, order=order) if dimension > 1 else ngs.H1(mesh, order=order)
        carriers[(order, dimension)] = space
    carrier = ngs.GridFunction(space)
    if materials is None:
        carrier.Set(expression)
    else:
        carrier.Set(expression, definedon=mesh.Materials(materials))
    sampled = np.asarray(carrier(mesh(points_nm[:, 0], points_nm[:, 1])))
    return sampled.reshape(points_nm.shape[0], dimension)


def _sample_cells(mesh: Mesh, expression: Expression, nodes: CellNodes) -> np.ndarray:
    import numpy as np

    corners = nodes.points_nm[nodes.cells[:, :3]]
    centres = corners.mean(axis=1)
    return np.asarray(expression(mesh(centres[:, 0], centres[:, 1]))).reshape(-1)


def _material_ids(mesh: Mesh, nodes: CellNodes) -> np.ndarray:
    import ngsolve as ngs
    import numpy as np

    index = {element.nr: element.index for element in mesh.Elements(ngs.VOL)}
    return np.array([index[number] for number in nodes.elements], dtype=np.int32)


def _as_vector(values: np.ndarray) -> np.ndarray:
    import numpy as np

    # u_theta is zero by the axisymmetric ansatz; an XDMF Vector needs three components.
    return np.column_stack([values, np.zeros(values.shape[0], dtype=values.dtype)])


def _write_pair(
    path: Path,
    nodes: CellNodes,
    *,
    point_data: dict[str, np.ndarray],
    cell_data: dict[str, np.ndarray],
    metadata: ExportMetadata,
) -> tuple[Path, Path]:
    import meshio
    import numpy as np

    ten_node = nodes.cells.shape[1] == 10
    # A folder exported into before keeps no pair of the other format under this stem, which a
    # reader of the folder would take for this export's.
    for suffix in (".xdmf", ".h5") if ten_node else (".vtu", ".json"):
        path.with_suffix(suffix).unlink(missing_ok=True)
    document = metadata.model_dump(by_alias=True, exclude_none=True)
    if ten_node:
        # XDMF names no ten-node triangle; VTK's cubic Lagrange triangle takes the cells' columns
        # in its own node order. Its XML writer keeps no field data, so the metadata go beside it.
        points = np.column_stack([nodes.points_nm, np.zeros(nodes.points_nm.shape[0])])
        grid = meshio.Mesh(
            points,
            [("VTK_LAGRANGE_TRIANGLE", nodes.cells)],
            point_data=point_data,
            cell_data={name: [values] for name, values in cell_data.items()},
        )
        heavy = path.with_suffix(".vtu")
        meshio.vtu.write(heavy, grid, binary=True, compression="zlib")
        sidecar = path.with_suffix(".json")
        sidecar.write_bytes(canonical(document))
        return (heavy, sidecar)

    import h5py

    grid = meshio.Mesh(
        nodes.points_nm,
        [("triangle6", nodes.cells)],
        point_data=point_data,
        cell_data={name: [values] for name, values in cell_data.items()},
    )
    xdmf = path.with_suffix(".xdmf")
    # Compression is explicit so a change of meshio's default cannot multiply a sweep's storage.
    meshio.xdmf.write(xdmf, grid, data_format="HDF", compression="gzip")
    heavy = xdmf.with_suffix(".h5")
    # HDF5 root attributes: meshio cannot read a float set from an XDMF Information element.
    with h5py.File(heavy, "a") as handle:
        for key, value in document.items():
            handle.attrs[key] = (
                json.dumps(value, sort_keys=True) if isinstance(value, dict | list) else value
            )
    return (xdmf, heavy)


# The HDF5 root attributes held as JSON text.
_JSON_ATTRIBUTES = frozenset(
    {"scales", "materials", "domain_materials", "fields", "wall_current_A"}
)


def _drop_earlier(path: Path) -> None:
    # The pair of either format an earlier export wrote under this stem, which a reader of the
    # folder would take for this export's. A file that names no schema of an export stays, and
    # so does the one beside it.
    for heavy, beside in ((".h5", ".xdmf"), (".json", ".vtu")):
        if _is_export(path.with_suffix(heavy)):
            path.with_suffix(beside).unlink(missing_ok=True)
            path.with_suffix(heavy).unlink()


def _is_export(path: Path) -> bool:
    # By its schema's family: an earlier version's export is this program's too.
    if not path.is_file():
        return False
    try:
        if path.suffix == ".json":
            schema = json.loads(path.read_text(encoding="utf-8")).get("schema")
        else:
            import h5py

            with h5py.File(path, "r") as handle:
                schema = handle.attrs.get("schema")
    except (OSError, ValueError, AttributeError):
        return False
    text = schema.decode("utf-8", "replace") if isinstance(schema, bytes) else schema
    return isinstance(text, str) and text.startswith(EXPORT_SCHEMA.rpartition("/")[0] + "/")


def read_export_metadata(path: Path) -> ExportMetadata:
    """Return the metadata of an exported pair, from its ``.h5`` or its ``.json`` file.

    Raises
    ------
    InvalidValueError
        The file holds no metadata of an export under this version's schema.
    """
    if path.suffix == ".json":
        found: Canonicalisable = decode_floats(json.loads(path.read_text(encoding="utf-8")))
    else:
        import h5py

        held: dict[str, Canonicalisable] = {}
        with h5py.File(path, "r") as handle:
            for key, value in handle.attrs.items():
                text = value.decode("utf-8") if isinstance(value, bytes) else value
                if key in _JSON_ATTRIBUTES:
                    held[key] = json.loads(str(text))
                else:
                    held[key] = text.item() if hasattr(text, "item") else text
        found = held
    schema = found.get("schema") if isinstance(found, dict) else None
    if schema != EXPORT_SCHEMA:
        raise InvalidValueError(
            f"The file is not an export of {EXPORT_SCHEMA}, the schema this version reads. It "
            f"names {schema or 'no schema'}.",
            file=str(path),
        )
    try:
        return ExportMetadata.model_validate(found)
    except ValidationError as error:
        raise InvalidValueError(
            f"The file holds export metadata that this version refuses: {error}", file=str(path)
        ) from error


def check_recorded(resolved: ResolvedCase, artefacts: Mapping[str, Artefact]) -> None:
    """Refuse to read a finished run whose own correction files the store no longer records.

    Parameters
    ----------
    artefacts
        The run's artefacts by stage, less those the store lost.

    Raises
    ------
    LostRecordError
        If the case names a correction file by path and the stage-8 artefact is not there.
    """
    if "materials" not in artefacts:
        check_corrections(resolved, None)


def restored(
    inputs: StageInputs, solution: Artefact
) -> tuple[ModelSolution, ResolvedFields | None]:
    """Restore the converged state of ``solution``; also return the supplied fields, if any.

    Raises
    ------
    UnknownNameError
        The solve artefact carries no state record.
    StateMismatchError
        A correction file of the case changed since the solve, or the state is another case's.
    """
    state_path = solution.payload.get(STATE_KEY)
    if state_path is None:
        carried = ", ".join(sorted(solution.payload)) or "nothing"
        raise UnknownNameError(
            f"The solve artefact carries no {STATE_KEY!r} payload (the {STATE_FILENAME} "
            f"record). It carries {carried}, so there is no converged state to read the "
            "fields from."
        )
    resolved = inputs.resolved
    materials = inputs.upstream.get("materials")
    if materials is not None:
        # Stage 12 is not handed it: its walk has just read the files that the solve read.
        check_corrections(resolved, materials)
    supplied = (
        read_fields(resolved) if resolved.charge is not None or resolved.eps_r is not None else None
    )
    state = restore(
        Path(state_path),
        resolved=resolved,
        mesh_artefact=inputs.upstream.get("mesh"),
        fields=supplied,
        charge_artefact=inputs.upstream.get("charge"),
    )
    return state, supplied


@dataclass(frozen=True)
class SampledFields:
    """Every solved field in SI at the nodes of the whole domain or of the fluid.

    Parameters
    ----------
    whole, restricted
        Field arrays by attribute name; ``(n,)`` for a scalar and ``(n, 2)`` for the
        ``(r, z)`` velocity.
    info
        How each field is read between its nodes, by attribute name.
    carriers
        The carrier spaces built on the way, for the caller to reuse.
    """

    omega: CellNodes
    omega_w: CellNodes
    whole: dict[str, np.ndarray]
    restricted: dict[str, np.ndarray]
    info: dict[str, FieldInfo]
    carriers: dict[tuple[int, int], FESpace]


def sampled_fields(
    solution: ModelSolution,
    scales: Scales,
    *,
    fluid: str = ELECTROLYTE_DOMAINS,
    own_nodes: bool = False,
) -> SampledFields:
    """Sample every field of ``solution`` at its set's nodes, exponentiated and scaled to SI.

    Parameters
    ----------
    own_nodes
        Lay out each set, the whole domain's and the fluid's, on the P3 nodes where a field of
        the set is of order 3; otherwise every set is on the P2 nodes.
    """
    import numpy as np

    mesh = solution.space.mesh
    model = solution.model
    spatial = [field for field in model.fields if field.element != "number"]

    def nodes(materials: str | None) -> CellNodes:
        cubic = own_nodes and any(
            field.order == 3 for field in spatial if (field.domain is None) == (materials is None)
        )
        return (p3_nodes if cubic else p2_nodes)(mesh, materials=materials)

    omega = nodes(None)
    omega_w = nodes(fluid)

    # One set of carrier spaces for the whole export.
    carriers: dict[tuple[int, int], FESpace] = {}
    whole: dict[str, np.ndarray] = {}
    restricted: dict[str, np.ndarray] = {}
    info: dict[str, FieldInfo] = {}
    # The logarithmic branch solves ln c. Its nodal values are exponentiated after sampling:
    # sampling exp(ln c) through a carrier projects it and does not reproduce c at the nodes.
    logarithmic = logarithmic_fields(model)
    for field in model.fields:
        if field.element == "number":
            continue
        name = attribute_name(field.name)
        values = sample_at(
            mesh,
            solution.solved(field.name),
            omega.points_nm if field.domain is None else omega_w.points_nm,
            order=field.order,
            dimension=2 if field.element == "vector_h1" else 1,
            materials=field.domain,
            carriers=carriers,
        )
        if field.name in logarithmic:
            values = np.exp(values)
        values = values * field_scale(field.name, scales)
        target = whole if field.domain is None else restricted
        target[name] = values if field.element == "vector_h1" else values[:, 0]
        info[name] = FieldInfo(field.order, field.name in logarithmic)
    osmotic = osmotic_factor(model)
    if osmotic:
        name = attribute_name(PRESSURE)
        ions = [
            restricted[attribute_name(concentration_field_name(species))]
            for species in model.species
        ]
        restricted[name] = restricted[name] + osmotic * excess(ions, scales)
        info[name] = dataclasses.replace(info[name], osmotic_Pa_m3_mol=osmotic)
    return SampledFields(omega, omega_w, whole, restricted, info, carriers)


_RESTORED_FIELDS: dict[str, SolutionFields] = {}
_RESTORE_LOCK = threading.Lock()
_KEPT_RESTORES = 2


LUMEN_BIN_NM = 1.0
"""The height of a slice of the pore wall; its lumen side is the point nearest the axis."""


def lumen_extent_nm(wall_points_nm: np.ndarray) -> tuple[float, float] | None:
    """Return the largest ``r`` of the lumen side and the largest ``|z|`` of a pore wall, in nm.

    A protein's boundary beside the electrolyte holds its outer face in the reservoirs as well as
    the lumen, so the lumen side is the point nearest the axis in each slice of the wall.
    ``wall_points_nm`` is ``(n, 2)`` in ``(r, z)``; ``None`` where it is empty.
    """
    import numpy as np

    if len(wall_points_nm) == 0:
        return None
    r, z = np.abs(wall_points_nm[:, 0]), wall_points_nm[:, 1]
    slices = np.floor((z - z.min()) / LUMEN_BIN_NM).astype(int)
    nearest = np.full(slices.max() + 1, np.inf)
    np.minimum.at(nearest, slices, r)
    return float(nearest[np.isfinite(nearest)].max()), float(np.abs(z).max())


def wall_extent_nm(mesh: Mesh) -> tuple[float, float] | None:
    """Return the lumen's largest ``r`` and the wall's largest ``|z|`` of ``mesh``, in nm.

    ``None`` where the mesh names no boundary ``wall``.
    """
    import ngsolve as ngs
    import numpy as np

    if "wall" not in mesh.GetBoundaries():
        return None
    keep = mesh.Boundaries("wall").Mask()
    points = [
        mesh.vertices[vertex.nr].point
        for element in mesh.Elements(ngs.BND)
        if keep[element.index]
        for vertex in element.vertices
    ]
    return lumen_extent_nm(np.asarray(points, dtype=np.float64).reshape(-1, 2))


def solution_fields(inputs: StageInputs, artefact: Artefact) -> SolutionFields:
    """Restore the converged state of a solve artefact and sample its fields at their nodes.

    The last two restores are kept by the artefact's hash, so a figure and a run's ``fields``
    restore a solve once.
    """
    kept = _RESTORED_FIELDS.get(artefact.hash)
    if kept is not None:
        return kept
    state, _ = restored(inputs, artefact)
    fields = fields_of(state, reservoir_ratio=inputs.resolved.reservoir_ratio)
    with _RESTORE_LOCK:
        while len(_RESTORED_FIELDS) >= _KEPT_RESTORES:
            del _RESTORED_FIELDS[next(iter(_RESTORED_FIELDS))]
        _RESTORED_FIELDS[artefact.hash] = fields
    return fields


def fields_of(state: ModelSolution, *, reservoir_ratio: float | None = None) -> SolutionFields:
    """Sample every field of a solved state at its own set's nodes, in SI.

    Parameters
    ----------
    reservoir_ratio
        ``c_trans / c_cis`` where the reservoirs differ, the case's; None where they are equal.
        A model that solves no transport holds one bulk and ignores it.
    """
    sampled, wall = _sampled_with_densities(state, state.model.scales, fluid=ELECTROLYTE_DOMAINS)
    bulk = {
        attribute_name(concentration_field_name(species)): field_scale(
            concentration_field_name(species), state.model.scales
        )
        * DIRICHLET_BULK
        for species in state.model.species
    }
    return SolutionFields(
        model=state.model.name,
        whole=(sampled.omega.points_nm * 1e-9, sampled.omega.cells, sampled.whole),
        fluid=(sampled.omega_w.points_nm * 1e-9, sampled.omega_w.cells, sampled.restricted),
        wall_extent_nm=wall_extent_nm(state.space.mesh),
        bulk_mol_m3=bulk,
        # The ratio reaches only a model that solves transport, as the solve's rungs give it.
        trans_bulk_mol_m3=(
            {}
            if reservoir_ratio is None or not solves_transport(state.model)
            else {key: value * reservoir_ratio for key, value in bulk.items()}
        ),
        info=sampled.info,
        wall_current_A=wall,
    )


def _sampled_with_densities(
    state: ModelSolution, scales: Scales, *, fluid: str
) -> tuple[SampledFields, dict[str, float] | None]:
    # The one sampling of a run's fields: the fields file and the export hold these arrays.
    sampled = sampled_fields(state, scales, fluid=fluid, own_nodes=True)
    mesh = state.space.mesh
    declared = {field.name: field for field in state.model.fields}
    densities = current_densities(state)
    for species, density in densities.items():
        # A flux jumps between cells: its carrier of the concentration's order projects it.
        concentration = declared[concentration_field_name(species)]
        order = concentration.order
        name = current_density_name(species)
        sampled.restricted[name] = sample_at(
            mesh,
            density,
            sampled.omega_w.points_nm,
            order=order,
            dimension=2,
            materials=concentration.domain,
            carriers=sampled.carriers,
        )
        sampled.info[name] = FieldInfo(order, False)
    wall = wall_currents(state, densities) if solves_transport(state.model) else None
    return sampled, wall


def wall_currents(state: ModelSolution, densities: dict[str, Expression]) -> dict[str, float]:
    """Return each species' current into the boundary ``wall``, ``2π ∫ |j_i · n| r ds``, in A.

    The model holds it at zero; the sampled density's remainder there is the discretisation's.
    Empty where the mesh names no ``wall``.

    Parameters
    ----------
    densities
        Each species' current density in A/m^2, as ``post.qoi.current_densities`` gives it.
    """
    import ngsolve as ngs

    mesh = state.space.mesh
    if "wall" not in mesh.GetBoundaries() or not densities:
        return {}
    # Each wall edge is read from the fluid's cell beside it: across an interface either cell
    # may be taken for the boundary's, and the solid's holds no concentration.
    marker = ngs.GridFunction(ngs.FacetFESpace(mesh, order=0))
    marker.Set(ngs.CF(1.0), definedon=mesh.Boundaries("wall"))
    concentrations = {field.name: field for field in state.model.fields}
    normal = ngs.specialcf.normal(2)
    found: dict[str, float] = {}
    for species, density in densities.items():
        domain = concentrations[concentration_field_name(species)].domain
        edges = ngs.dx(
            definedon=mesh.Materials(domain if domain is not None else ".*"),
            element_boundary=True,
            bonus_intorder=WALL_CURRENT_ORDER - _ELEMENT_BOUNDARY_ORDER,
        )
        # Coordinates in nm: the measure r ds is in nm^2.
        integral = ngs.Integrate(marker * ngs.Norm(density * normal) * ngs.x * edges, mesh)
        found[species] = 2.0 * math.pi * 1e-18 * float(integral)
    return found


def wall_current_shares(
    wall_current_A: Mapping[str, float], currents_A: Mapping[str, object]
) -> dict[str, float]:
    """Return each species' current into the wall over the size of its recorded current.

    A species whose recorded current is zero, or not a number, has none.
    """
    shares: dict[str, float] = {}
    for species, wall in sorted(wall_current_A.items()):
        recorded = currents_A.get(species)
        if isinstance(recorded, bool) or not isinstance(recorded, int | float) or recorded == 0:
            continue
        shares[species] = wall / abs(float(recorded))
    return shares


def export_solution(inputs: StageInputs, solution: Artefact, directory: Path) -> FieldExport:
    """Restore the converged state of a solve artefact and export its fields into ``directory``.

    The fixed charge is the one the run carried, through stage 7's loader, and the permittivity
    the one its forms used.
    """
    state, supplied = restored(inputs, solution)
    model = state.model
    return export_fields(
        state,
        directory,
        scales=model.scales,
        relative_permittivity=model.relative_permittivity(state),
        fixed_charge_C_m3=fixed_charge_density(
            inputs.resolved, supplied, inputs.upstream.get("charge"), state.space.mesh
        ),
    )


def export_fields(
    solution: ModelSolution,
    directory: Path,
    *,
    scales: Scales,
    fluid: str = ELECTROLYTE_DOMAINS,
    fixed_charge_C_m3: Expression | None = None,
    relative_permittivity: Expression | None = None,
) -> FieldExport:
    """Write the solved fields in SI as the fields file samples them; return what was written.

    A set on six-node cells is written as XDMF with HDF5 data, one on ten-node cells as VTK's
    XML unstructured grid of cubic Lagrange triangles with its metadata in JSON beside it. A
    state without fields on the fluid removes the fluid's pair that an earlier export left in
    ``directory``.

    Parameters
    ----------
    fixed_charge_C_m3
        The supplied fixed charge in C/m^3, if any; written node-centred.
    relative_permittivity
        ``eps_r`` as the form used it, if buildable; written cell-centred.
    """
    directory.mkdir(parents=True, exist_ok=True)
    mesh = solution.space.mesh
    model = solution.model

    sampled, wall = _sampled_with_densities(solution, scales, fluid=fluid)
    omega, omega_w = sampled.omega, sampled.omega_w
    carriers = sampled.carriers
    whole = {
        name: _as_vector(values) if values.ndim == 2 else values
        for name, values in sampled.whole.items()
    }
    restricted = {
        name: _as_vector(values) if values.ndim == 2 else values
        for name, values in sampled.restricted.items()
    }

    if fixed_charge_C_m3 is not None:
        whole[FIXED_CHARGE_ATTRIBUTE] = sample_at(
            mesh,
            fixed_charge_C_m3,
            omega.points_nm,
            order=model.fields[0].order,
            carriers=carriers,
        )[:, 0]
    restricted[WALL_DISTANCE] = sample_at(
        mesh,
        solution.wall_distance_nm,
        omega_w.points_nm,
        order=model.fields[0].order,
        carriers=carriers,
    )[:, 0]

    cells: dict[str, np.ndarray] = {MATERIAL_ID: _material_ids(mesh, omega)}
    if relative_permittivity is not None:
        cells["eps_r"] = _sample_cells(mesh, relative_permittivity, omega)

    def metadata(
        domain: Literal["omega", "omega_w"], nodes: CellNodes, held: dict[str, np.ndarray]
    ) -> ExportMetadata:
        return ExportMetadata(
            scales=scales.summary(),
            materials=list(mesh.GetMaterials()),
            model=model.name,
            domain=domain,
            domain_materials=list(nodes.materials),
            fields={
                name: ExportedField(**dataclasses.asdict(info))
                for name, info in sorted(sampled.info.items())
                if name in held
            },
            wall_current_A=None if wall is None else dict(wall),
        )

    written_omega = _write_pair(
        directory / OMEGA_STEM,
        omega,
        point_data=whole,
        cell_data=cells,
        metadata=metadata("omega", omega, sampled.whole),
    )
    attributes = {OMEGA_STEM: tuple(sorted(whole)) + tuple(sorted(cells))}

    written_omega_w: tuple[Path, Path] | None = None
    if len(restricted) > 1:
        written_omega_w = _write_pair(
            directory / OMEGA_W_STEM,
            omega_w,
            point_data=restricted,
            cell_data={},
            metadata=metadata("omega_w", omega_w, sampled.restricted),
        )
        attributes[OMEGA_W_STEM] = tuple(sorted(restricted))
    else:
        _drop_earlier(directory / OMEGA_W_STEM)
    logger.info(
        "wrote %d nodes on Omega and %d on Omega_w to %s",
        omega.points_nm.shape[0],
        omega_w.points_nm.shape[0],
        directory,
    )
    return FieldExport(omega=written_omega, omega_w=written_omega_w, attributes=attributes)
