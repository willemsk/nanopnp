"""A run's solved fields, read at points and on a grid, and two runs' difference."""

from __future__ import annotations

import dataclasses
import json
import math
import threading
import uuid
import weakref
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.hashing import canonical, decode_floats
from nanopnp.core.quantities import FIELDS
from nanopnp.core.quantities import quantity as catalogue_quantity
from nanopnp.mesh.locate import locate_points

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = [
    "FIELDS_FILENAME",
    "FIELDS_FILE_SCHEMA",
    "FIELD_ALIASES",
    "GRID_CELLS",
    "LOCATE_BUCKETS",
    "RELATIVE_FLOOR_SHARE",
    "FieldDifference",
    "FieldEntry",
    "FieldInfo",
    "FieldSplit",
    "FieldsHeader",
    "Located",
    "SolutionFields",
    "VectorFieldError",
    "field_at",
    "field_difference",
    "field_difference_at",
    "field_grid",
    "field_split",
    "field_unit",
    "field_values",
    "fluid_box_nm",
    "joint_range",
    "quantity_name",
    "read_solution_fields",
    "subdivided",
    "write_solution_fields",
]

GRID_CELLS = 1_000_000
"""The number of cells a grid over a field's box aims at."""

FIELD_ALIASES: dict[str, tuple[str, int | None]] = {
    field.alias: (field.key, field.component) for field in FIELDS if field.alias
}
"""Quantity names a field panel takes beside the attribute keys, as ``(key, component)``."""

_NM = 1e-9

Window = tuple[float, float, float, float]
"""``(r_min, r_max, z_min, z_max)`` in nm."""

ORDERS = (1, 2, 3)
"""The element orders a solved field may have."""

Domain = Literal["whole", "fluid"]
"""A node set of a run's fields."""

DOMAINS: tuple[Domain, ...] = ("whole", "fluid")

CELL_NODES = (6, 10)
"""The nodes a cell of a node set may hold: the quadratic triangle's and the cubic's."""


@dataclass(frozen=True)
class FieldInfo:
    """How one solved field is read between its nodes.

    Parameters
    ----------
    order
        The element order the field was solved at.
    logarithmic
        Whether the solver's unknown is ``ln c``, the logarithmic branch's; the nodal values
        hold ``c``.
    osmotic_Pa_m3_mol
        On a pressure solved without the ions' osmotic part, ``R T``: between the nodes, that part
        follows the concentrations as each is read there. 0 on every other field.
    """

    order: int
    logarithmic: bool = False
    osmotic_Pa_m3_mol: float = 0.0

    def __post_init__(self) -> None:
        if self.order not in ORDERS:
            raise InvalidValueError(
                f"The field's order is {self.order!r}. A field's order is one of "
                f"{', '.join(map(str, ORDERS))}."
            )


@dataclass(frozen=True)
class SolutionFields:
    """The solved fields in SI at the nodes of the whole domain and of the fluid.

    Parameters
    ----------
    wall_extent_nm
        The lumen's largest ``r`` and the boundary ``wall``'s largest ``|z|``, in nm, where the mesh
        names one.
    bulk_mol_m3
        Each species' value on the cis boundary, and on trans where the reservoirs are equal,
        in mol/m^3, by attribute name.
    trans_bulk_mol_m3
        Each species' value on the trans boundary where the reservoirs differ, in mol/m^3, by
        attribute name; empty where they are equal.
    whole, fluid
        ``(points_m, cells, fields)``. A six-node cell holds its corners in columns 0 to 2 and the
        midsides of edges (0, 1), (1, 2), (2, 0) in columns 3 to 5; a ten-node cell its corners,
        then each of those edges' two third-points, the one nearer the edge's first corner first,
        then its centroid. A vector field is ``(n, 2)`` in ``(r, z)``.
    info
        How each field is read between its nodes, by attribute name.
    wall_current_A
        Each species' current into the boundary ``wall``, ``2π ∫ |j_i · n| r ds``, zero in the
        model; empty where the mesh names no wall, None for a model that solves no transport or
        fields sampled before it was measured.

    Raises
    ------
    InvalidValueError
        A field without info, info without a field, a field in both sets, cells of neither six
        nor ten nodes or naming a node the set lacks, a field without one value per node, a
        field of order 3 on six-node cells, a pressure whose osmotic part has no ion beside it,
        or a trans bulk for species other than the cis bulk's.
    """

    model: str
    whole: tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]
    fluid: tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]
    wall_extent_nm: tuple[float, float] | None = None
    bulk_mol_m3: dict[str, float] = dataclasses.field(default_factory=dict)
    info: dict[str, FieldInfo] = dataclasses.field(default_factory=dict)
    trans_bulk_mol_m3: dict[str, float] = dataclasses.field(default_factory=dict)
    wall_current_A: dict[str, float] | None = None

    @property
    def species(self) -> tuple[str, ...]:
        """Return each species' attribute name, in the order the fields record its bulk."""
        return tuple(self.bulk_mol_m3)

    def bulk_at(self, key: str, z_m: np.ndarray | float) -> np.ndarray:
        """Return ``key``'s bulk at each height: trans's below the membrane's mid-plane.

        The reservoirs meet at ``z = 0``, cis above and trans below; a point on the plane takes
        cis's. Where the reservoirs are equal, every point takes the one bulk.

        Raises
        ------
        KeyError
            The fields record no bulk for ``key``.
        """
        import numpy as np

        cis = self.bulk_mol_m3[key]
        trans = self.trans_bulk_mol_m3.get(key, cis)
        return np.where(np.asarray(z_m, dtype=np.float64) < 0.0, trans, cis)

    def __post_init__(self) -> None:
        import numpy as np

        if self.trans_bulk_mol_m3 and set(self.trans_bulk_mol_m3) != set(self.bulk_mol_m3):
            raise InvalidValueError(
                f"The trans bulk names {', '.join(sorted(self.trans_bulk_mol_m3))}, and the cis "
                f"bulk names {', '.join(sorted(self.bulk_mol_m3)) or 'none'}. They must name the "
                "same species."
            )

        held: set[str] = set()
        for name, (points, cells, values) in (("whole", self.whole), ("fluid", self.fluid)):
            shape = np.shape(cells)
            columns = shape[1] if len(shape) == 2 else None
            if columns not in CELL_NODES:
                raise InvalidValueError(
                    f"The {name} set's cells have the shape {shape}. A cell holds 6 nodes or 10."
                )
            nodes = len(points)
            if np.size(cells) and not (np.min(cells) >= 0 and np.max(cells) < nodes):
                raise InvalidValueError(
                    f"The {name} set's cells name nodes outside its {nodes} points."
                )
            for key in values:
                if key in held:
                    raise InvalidValueError(f"The field {key!r} is held by both sets.")
                if len(values[key]) != nodes:
                    raise InvalidValueError(
                        f"The {name} set's field {key!r} holds {len(values[key])} values for "
                        f"{nodes} points."
                    )
                info = self.info.get(key)
                if info is None:
                    raise InvalidValueError(f"The {name} set's field {key!r} has no info.")
                if info.order == 3 and columns == 6:
                    raise InvalidValueError(
                        f"The {name} set's field {key!r} is of order 3 on six-node cells. It "
                        "needs ten."
                    )
                if info.osmotic_Pa_m3_mol and not (
                    self.bulk_mol_m3 and set(self.bulk_mol_m3) <= set(values)
                ):
                    raise InvalidValueError(
                        f"The {name} set's field {key!r} holds the ions' osmotic pressure, and the "
                        "set does not hold each ion's concentration."
                    )
            held.update(values)
        unheld = sorted(set(self.info) - held)
        if unheld:
            raise InvalidValueError(
                f"The info names fields that neither set holds: {', '.join(unheld)}."
            )

    def locate(self, r_nm: np.ndarray, z_nm: np.ndarray) -> Located:
        """Locate the points ``(r_nm, z_nm)`` once, to read any quantity there."""
        import numpy as np

        shape = np.broadcast_shapes(np.shape(r_nm), np.shape(z_nm))
        return Located(self, shape, _points(r_nm, z_nm))


_SPLIT_6 = ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))
_SPLIT_10 = (
    (0, 3, 8),
    (3, 4, 9),
    (4, 1, 5),
    (3, 9, 8),
    (4, 5, 9),
    (8, 9, 7),
    (9, 5, 6),
    (9, 6, 7),
    (7, 6, 2),
)


def subdivided(cells: np.ndarray) -> np.ndarray:
    """Split each cell into the linear triangles between its nodes.

    A six-node cell gives four, ``(n, 6)`` to ``(4n, 3)``; a ten-node cell nine, ``(n, 10)`` to
    ``(9n, 3)``. The triangles are grouped by their place in the cell, each group in the cells'
    order.
    """
    import numpy as np

    split = _SPLIT_6 if cells.shape[1] == 6 else _SPLIT_10
    return np.concatenate([cells[:, list(triangle)] for triangle in split])


def field_values(
    fields: SolutionFields, quantity: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return ``(points_m, cells, values)`` of one quantity, on the domain it is solved on.

    Parameters
    ----------
    quantity
        An attribute key of the fields (``phi_V``, ``c_Na_mol_m3``, ``p_Pa``), or
        ``"potential"``, ``"u_r"`` or ``"u_z"``.

    Raises
    ------
    UnknownNameError
        No field of that name, or a vector named without its component.
    """
    domain, _, values = _held(fields, quantity)
    points, cells, _ = getattr(fields, domain)
    return points, cells, values


class VectorFieldError(UnknownNameError):
    """A vector field is named where a scalar is read, without its component."""


def _held(
    fields: SolutionFields, quantity: str, component: int | None = None
) -> tuple[Domain, str, np.ndarray]:
    import numpy as np

    if component is None:
        key, component = FIELD_ALIASES.get(quantity, (quantity, None))
    elif component in (0, 1):
        key = quantity
    else:
        raise InvalidValueError(
            f"The component is {component!r}. A vector's component is 0, r, or 1, z."
        )
    for domain in DOMAINS:
        values = getattr(fields, domain)[2]
        if key not in values:
            continue
        found = np.asarray(values[key], dtype=np.float64)
        if component is not None:
            if found.ndim != 2:
                raise UnknownNameError(f"{quantity!r} is no vector, so it has no component.")
            return domain, key, found[:, component]
        if found.ndim != 1:
            raise VectorFieldError(f"{quantity!r} is a vector. Name a component, 'u_r' or 'u_z'.")
        return domain, key, found
    raise UnknownNameError(
        f"The run holds no field {quantity!r}. It holds {', '.join(_quantities(fields))}."
    )


def _quantities(fields: SolutionFields) -> list[str]:
    return sorted({*fields.whole[2], *fields.fluid[2], *FIELD_ALIASES})


def field_unit(quantity: str) -> str:
    """Return the SI unit of a quantity from its attribute key's suffix; ``""`` for none."""
    unit = catalogue_quantity(quantity).unit
    return "" if unit is None else unit.symbol


def quantity_name(quantity: str) -> str:
    """Return a quantity as a reader names it, ``potential φ`` for ``phi_V``; else the key."""
    return catalogue_quantity(quantity).label


@dataclass(frozen=True)
class FieldSplit:
    """A node set's cells in nm: the linear triangles they are drawn on, and their corners.

    Parameters
    ----------
    triangles
        The linear triangles the cells are drawn on, four of a six-node cell and nine of a
        ten-node one.
    box_nm
        ``(r_min, r_max, z_min, z_max)`` of the vertices.
    corners
        ``(n, 3)``: each cell's corners, the triangle a point is located in.
    corner_nm
        The largest bucket size of ``corners``: their median edge, or larger where that would
        give the box more than :data:`LOCATE_BUCKETS` buckets.
    """

    vertices_nm: np.ndarray
    triangles: np.ndarray
    box_nm: tuple[float, float, float, float]
    corners: np.ndarray
    corner_nm: float


LOCATE_BUCKETS = 4_000_000
"""The most buckets a split's box is cut into to locate points; it bounds the bucket table."""

_POINT_SPACINGS = 2.0
"""The largest bucket, in the mean spacing of the points located over their own box."""

_SPLITS: list[
    tuple[weakref.ReferenceType[np.ndarray], weakref.ReferenceType[np.ndarray], FieldSplit]
] = []
_SPLIT_LOCK = threading.Lock()
_KEPT_SPLITS = 4


def _bucket_nm(vertices_nm: np.ndarray, triangles: np.ndarray, area_nm2: float) -> float:
    import numpy as np

    corners = vertices_nm[triangles]
    edges = np.linalg.norm(corners - np.roll(corners, 1, axis=1), axis=2)
    return max(float(np.median(edges)), math.sqrt(area_nm2 / LOCATE_BUCKETS))


def field_split(points_m: np.ndarray, cells: np.ndarray) -> FieldSplit:
    """Return the split of a node set in nm; the last few are kept.

    The arrays are matched by identity, so a map and a cut that read the same fields build it
    once. An entry never keeps its arrays alive: it is dropped when either is collected.
    """
    import numpy as np

    with _SPLIT_LOCK:
        _SPLITS[:] = [
            entry for entry in _SPLITS if entry[0]() is not None and entry[1]() is not None
        ]
        for held_points, held_cells, held in _SPLITS:
            if held_points() is points_m and held_cells() is cells:
                return held
    vertices = np.ascontiguousarray(points_m[:, :2], dtype=np.float64) / _NM
    connectivity = np.asarray(cells, dtype=np.int64)
    triangles = subdivided(connectivity)
    corners = np.ascontiguousarray(connectivity[:, :3])
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    area = float(np.prod(np.maximum(high - low, np.finfo(np.float64).tiny)))
    built = FieldSplit(
        vertices,
        triangles,
        (float(low[0]), float(high[0]), float(low[1]), float(high[1])),
        corners,
        _bucket_nm(vertices, corners, area),
    )
    with _SPLIT_LOCK:
        _SPLITS.append((weakref.ref(points_m), weakref.ref(cells), built))
        del _SPLITS[:-_KEPT_SPLITS]
    return built


def _parents(split: FieldSplit, points_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    # A point off the mesh's box, or not finite, is outside; the bucket table spans the points
    # located, so one far point would size it to the gap.
    r_low, r_high, z_low, z_high = split.box_nm
    margin = split.corner_nm
    near = (
        np.isfinite(points_nm).all(axis=1)
        & (points_nm[:, 0] >= r_low - margin)
        & (points_nm[:, 0] <= r_high + margin)
        & (points_nm[:, 1] >= z_low - margin)
        & (points_nm[:, 1] <= z_high + margin)
    )
    owner = np.full(points_nm.shape[0], -1, dtype=np.int64)
    # A coarse mesh's median edge gathers thousands of a dense grid's points in one bucket, each
    # tested against every cell that reaches it. The bucket's size alters the cost alone.
    located = points_nm[near]
    if located.shape[0]:
        across, along = np.ptp(located, axis=0)
        spacing = max(
            math.sqrt(across * along / located.shape[0]), max(across, along) / located.shape[0]
        )
        bucket = max(
            min(split.corner_nm, _POINT_SPACINGS * spacing or split.corner_nm),
            math.sqrt(across * along / LOCATE_BUCKETS),
        )
        owner[near] = locate_points(split.vertices_nm, split.corners, located, cell_nm=bucket)
    found = owner >= 0
    corners = split.vertices_nm[split.corners[owner[found]]]
    v0 = corners[:, 0]
    e1, e2 = corners[:, 1] - v0, corners[:, 2] - v0
    relative = points_nm[found] - v0
    determinant = e1[:, 0] * e2[:, 1] - e2[:, 0] * e1[:, 1]
    l1 = (relative[:, 0] * e2[:, 1] - relative[:, 1] * e2[:, 0]) / determinant
    l2 = (e1[:, 0] * relative[:, 1] - e1[:, 1] * relative[:, 0]) / determinant
    return owner, np.column_stack([1.0 - l1 - l2, l1, l2])


def _basis(barycentric: np.ndarray, nodes: int) -> np.ndarray:
    import numpy as np

    # The Lagrange basis of the cell's nodes, in its columns' order.

    l0, l1, l2 = barycentric[:, 0], barycentric[:, 1], barycentric[:, 2]
    if nodes == 6:
        return np.column_stack(
            [
                l0 * (2.0 * l0 - 1.0),
                l1 * (2.0 * l1 - 1.0),
                l2 * (2.0 * l2 - 1.0),
                4.0 * l0 * l1,
                4.0 * l1 * l2,
                4.0 * l2 * l0,
            ]
        )
    return np.column_stack(
        [
            0.5 * l0 * (3.0 * l0 - 1.0) * (3.0 * l0 - 2.0),
            0.5 * l1 * (3.0 * l1 - 1.0) * (3.0 * l1 - 2.0),
            0.5 * l2 * (3.0 * l2 - 1.0) * (3.0 * l2 - 2.0),
            4.5 * l0 * l1 * (3.0 * l0 - 1.0),
            4.5 * l0 * l1 * (3.0 * l1 - 1.0),
            4.5 * l1 * l2 * (3.0 * l1 - 1.0),
            4.5 * l1 * l2 * (3.0 * l2 - 1.0),
            4.5 * l2 * l0 * (3.0 * l2 - 1.0),
            4.5 * l2 * l0 * (3.0 * l0 - 1.0),
            27.0 * l0 * l1 * l2,
        ]
    )


def _points(r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
    import numpy as np

    r, z = np.broadcast_arrays(
        np.asarray(r_nm, dtype=np.float64), np.asarray(z_nm, dtype=np.float64)
    )
    return np.column_stack([r.ravel(), z.ravel()])


def _between(basis: np.ndarray, nodal: np.ndarray, *, logarithmic: bool = False) -> np.ndarray:
    import numpy as np

    # A field at each point from its cell's nodal values, by the basis of ln c on that branch.
    if logarithmic:
        nodal = np.log(np.maximum(nodal, np.finfo(np.float64).tiny))
    found: np.ndarray = np.einsum("nk,nk->n", basis, nodal)
    return np.exp(found) if logarithmic else found


@dataclass(frozen=True, eq=False)
class Located:
    """Points located once in a run's node sets; each quantity is read there by its cells' basis.

    A value between nodes is the solved field's own: the quadratic or cubic of its cell, of
    ``ln c`` on the logarithmic branch, and for a pressure solved without the ions' osmotic part
    the polynomial with that part added. It may leave the range of its cell's nodal values.

    Parameters
    ----------
    shape
        The shape of every array read.
    points_nm
        ``(n, 2)`` in ``(r, z)``.
    """

    fields: SolutionFields
    shape: tuple[int, ...]
    points_nm: np.ndarray
    _table: dict[str, tuple[np.ndarray, np.ndarray]] = dataclasses.field(
        default_factory=dict, init=False, repr=False
    )

    def _located(self, domain: Domain) -> tuple[np.ndarray, np.ndarray]:
        held = self._table.get(domain)
        if held is None:
            points, cells, _ = getattr(self.fields, domain)
            held = _parents(field_split(points, cells), self.points_nm)
            self._table[domain] = held
        return held

    def inside(self, domain: Domain) -> np.ndarray:
        """Return whether each point lies in the node set ``"whole"`` or ``"fluid"``."""
        if domain not in DOMAINS:
            raise InvalidValueError(f"The domain is {domain!r}. A domain is 'whole' or 'fluid'.")
        return (self._located(domain)[0] >= 0).reshape(self.shape)

    def read(self, quantity: str, component: int | None = None) -> np.ndarray:
        """Return one quantity at the points, NaN outside the set that holds it.

        Parameters
        ----------
        component
            With a vector's key, the column read: 0 for ``r``, 1 for ``z``.

        Raises
        ------
        UnknownNameError
            No field of that name, a vector named without its component, or a component of a
            field that is no vector.
        """
        import numpy as np

        domain, key, values = _held(self.fields, quantity, component)
        owner, barycentric = self._located(domain)
        cells = np.asarray(getattr(self.fields, domain)[1])
        basis = _basis(barycentric, int(cells.shape[1]))
        found = owner >= 0
        nodal = values[cells[owner[found]]]
        out = np.full(owner.shape[0], np.nan)
        info = self.fields.info[key]
        out[found] = _between(basis, nodal, logarithmic=info.logarithmic)
        if info.osmotic_Pa_m3_mol:
            # The nodal values hold the whole pressure, so what the basis makes of the ions' part
            # is taken out and the part put back as the concentrations have it at the point.
            # Sorted, so a file's key order moves no last digit of the sum.
            for species in sorted(self.fields.bulk_mol_m3):
                ions = _held(self.fields, species)[2][cells[owner[found]]]
                exact = _between(basis, ions, logarithmic=self.fields.info[species].logarithmic)
                out[found] += info.osmotic_Pa_m3_mol * (exact - _between(basis, ions))
        return out.reshape(self.shape)


def field_at(
    fields: SolutionFields, quantity: str, r_nm: np.ndarray, z_nm: np.ndarray
) -> np.ndarray:
    """Return one field at the points ``(r_nm, z_nm)``, NaN outside the field's domain.

    The value is the solved field's own, read by the basis of the cell that holds the point.
    """
    return fields.locate(r_nm, z_nm).read(quantity)


def _box_nm(points_m: np.ndarray) -> Window:
    r = points_m[:, 0] / _NM
    z = points_m[:, 1] / _NM
    return max(0.0, float(r.min())), float(r.max()), float(z.min()), float(z.max())


def _intersected(*boxes: Window | None) -> Window:
    held = [box for box in boxes if box is not None]
    return (
        max(box[0] for box in held),
        min(box[1] for box in held),
        max(box[2] for box in held),
        min(box[3] for box in held),
    )


def fluid_box_nm(*fields: SolutionFields) -> Window:
    """Return the box at ``r >= 0`` that every run's fluid spans, ``(r, r, z, z)`` in nm."""
    return _intersected(*(_box_nm(each.fluid[0]) for each in fields))


def _grid(box: Window, cells: int) -> tuple[np.ndarray, np.ndarray]:
    """Return the cell centres of a grid over ``box`` of at least ``cells`` near-square cells."""
    import numpy as np

    r_low, r_high, z_low, z_high = box
    width, height = r_high - r_low, z_high - z_low
    if not (width > 0.0 and height > 0.0):
        raise InvalidValueError(
            f"The window r {r_low:g} to {r_high:g} nm, z {z_low:g} to {z_high:g} nm holds no "
            "part of the fields' domain."
        )
    if cells < 1:
        raise InvalidValueError(f"A grid needs at least one cell. It has {cells}.")
    spacing = math.sqrt(width * height / cells)
    n_r = max(1, math.ceil(width / spacing))
    n_z = max(1, math.ceil(height / spacing))
    r = r_low + (np.arange(n_r) + 0.5) * width / n_r
    z = z_low + (np.arange(n_z) + 0.5) * height / n_z
    return r, z


def field_grid(
    fields: SolutionFields,
    quantity: str,
    *,
    window_nm: Window | None = None,
    cells: int = GRID_CELLS,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return ``(r_nm, z_nm, values)`` of one run's field over its box, ``values[iz, ir]``.

    The box is the field's domain's, at ``r >= 0``, cut to ``window_nm``; a cell whose centre
    lies outside the field's domain is NaN.
    """
    import numpy as np

    points, _, _ = field_values(fields, quantity)
    r, z = _grid(_intersected(_box_nm(points), window_nm), cells)
    grid_r, grid_z = np.meshgrid(r, z)
    return r, z, field_at(fields, quantity, grid_r, grid_z)


RELATIVE_FLOOR_SHARE = 1e-3
"""A relative difference's floor by default, as a share of the largest ``|first|`` on the grid."""


@dataclass(frozen=True)
class FieldDifference:
    """Two runs' field on one grid over their fluids' overlap, and ``second - first``.

    Parameters
    ----------
    unit
        The SI unit of every array.
    first, second, difference
        ``[iz, ir]`` arrays, NaN where either run's fluid lacks the cell's centre; at points,
        arrays of the points' shape.
    """

    quantity: str
    unit: str
    r_nm: np.ndarray
    z_nm: np.ndarray
    first: np.ndarray
    second: np.ndarray
    difference: np.ndarray

    def largest(self) -> float:
        """Return the largest ``|first|`` on the grid, 0 where no cell holds a value.

        A relative difference counts its floor by default from it.
        """
        import numpy as np

        size = np.abs(self.first)
        return float(np.max(size, initial=0.0, where=np.isfinite(size)))

    def relative(
        self, floor: float | None = None, *, largest: float | None = None
    ) -> tuple[np.ndarray, float]:
        """Return ``(second - first) / max(|first|, floor)`` on the grid, and the floor used.

        Parameters
        ----------
        floor
            The floor in the quantity's SI unit; None takes :data:`RELATIVE_FLOOR_SHARE` of
            ``largest``.
        largest
            The :meth:`largest` of the grid that a map draws, for a few points to read what the
            map draws there; None takes this grid's own.

        Returns
        -------
        tuple
            The fraction, NaN where :attr:`difference` is and everywhere when ``largest`` is
            zero, and the floor.

        Raises
        ------
        InvalidValueError
            The floor given is not a finite number above zero.
        """
        import numpy as np

        if floor is not None and not (math.isfinite(floor) and floor > 0.0):
            raise InvalidValueError(
                f"A relative difference's floor must be a finite number above zero, not {floor}. "
                "Floor > 0.",
                rule=("FR-32",),
            )
        reach = self.largest() if largest is None else largest
        used = RELATIVE_FLOOR_SHARE * reach if floor is None else float(floor)
        if reach == 0.0:
            return np.full(self.difference.shape, np.nan), used
        return self.difference / np.maximum(np.abs(self.first), used), used


def _carried(first: SolutionFields, second: SolutionFields, quantity: str) -> None:
    missing = []
    for which, fields in (("first", first), ("second", second)):
        try:
            field_values(fields, quantity)
        except VectorFieldError:
            raise
        except UnknownNameError:
            missing.append(which)
    if missing:
        lacking = (
            "The first and the second run hold"
            if len(missing) == 2
            else f"The {missing[0]} run holds"
        )
        raise UnknownNameError(
            f"{lacking} no field {quantity!r}. The first holds "
            f"{', '.join(_quantities(first))}. The second holds "
            f"{', '.join(_quantities(second))}."
        )


def field_difference(
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    window_nm: Window | None = None,
    cells: int = GRID_CELLS,
) -> FieldDifference:
    """Sample two runs onto one grid over their fluids' overlap; return each and their difference.

    The grid spans the overlap of the two fluids' boxes, at ``r >= 0``, cut to ``window_nm``. Each
    run is read on the domain its field is solved on; a cell is kept where its centre lies in both
    fluids.

    Raises
    ------
    UnknownNameError
        Either run lacks the quantity; both runs' quantities are named.
    """
    import numpy as np

    _carried(first, second, quantity)
    r, z = _grid(_intersected(fluid_box_nm(first, second), window_nm), cells)
    grid_r, grid_z = np.meshgrid(r, z)
    return replace(field_difference_at(first, second, quantity, grid_r, grid_z), r_nm=r, z_nm=z)


def field_difference_at(
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    r_nm: np.ndarray,
    z_nm: np.ndarray,
) -> FieldDifference:
    """Read two runs at the points ``(r_nm, z_nm)``; return each and their difference.

    Each run is read on the domain its field is solved on; a point is kept where it lies in both
    fluids, and is NaN elsewhere.

    Raises
    ------
    UnknownNameError
        Either run lacks the quantity; both runs' quantities are named.
    """
    import numpy as np

    _carried(first, second, quantity)
    kept = np.ones(np.broadcast_shapes(np.shape(r_nm), np.shape(z_nm)), dtype=bool)
    sampled = []
    for fields in (first, second):
        located = fields.locate(r_nm, z_nm)
        kept &= located.inside("fluid")
        sampled.append(located.read(quantity))
    first_values, second_values = (np.where(kept, values, np.nan) for values in sampled)
    return FieldDifference(
        quantity=quantity,
        unit=field_unit(quantity),
        r_nm=r_nm,
        z_nm=z_nm,
        first=first_values,
        second=second_values,
        difference=second_values - first_values,
    )


def joint_range(
    first: SolutionFields, second: SolutionFields, quantity: str
) -> tuple[float, float]:
    """Return the lowest and highest nodal value of one quantity over both runs."""
    import numpy as np

    _carried(first, second, quantity)
    values = np.concatenate([field_values(fields, quantity)[2] for fields in (first, second)])
    return float(np.nanmin(values)), float(np.nanmax(values))


FIELDS_FILE_SCHEMA = "nanopnp/solved-fields/v0.10"
"""The schema a fields file is written under."""

FIELDS_FILENAME = "fields.npz"
"""The file in a run's directory holding its solved fields at their nodes."""

_HEADER = "header"


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)


class FieldEntry(_Frozen):
    """One field of a fields file: the node set holding it, and what `FieldInfo` states of it."""

    domain: Domain
    order: Literal[1, 2, 3]
    logarithmic: bool
    osmotic_Pa_m3_mol: float = 0.0


class FieldsHeader(_Frozen):
    """The header of a fields file: what its arrays are and the solve that made them.

    Parameters
    ----------
    solve
        The hash of the solve artefact the fields were sampled from.
    wall_extent_nm
        As `SolutionFields`'s, or None where the mesh names no wall.
    bulk_mol_m3, trans_bulk_mol_m3, fields
        By attribute name; the trans bulk is empty where the reservoirs are equal.
    wall_current_A
        As `SolutionFields`'s, by species; None in a file written before it was measured.
    """

    schema_: str = Field(default=FIELDS_FILE_SCHEMA, alias="schema")
    solve: str
    model: str
    wall_extent_nm: tuple[float, float] | None
    bulk_mol_m3: dict[str, float]
    trans_bulk_mol_m3: dict[str, float] = Field(default_factory=dict)
    fields: dict[str, FieldEntry]
    wall_current_A: dict[str, float] | None = None


def write_solution_fields(fields: SolutionFields, path: Path, *, solve: str) -> Path:
    """Write ``fields`` and the hash of the solve that made them to one ``.npz``; return it.

    Written beside and renamed, so a write stopped part-way leaves no file a reader takes.
    """
    import numpy as np

    entries: dict[str, FieldEntry] = {}
    arrays: dict[str, Any] = {}
    for name, (points, cells, values) in zip(DOMAINS, (fields.whole, fields.fluid), strict=True):
        arrays[f"{name}_points_m"] = np.asarray(points, dtype=np.float64)
        arrays[f"{name}_cells"] = np.asarray(cells, dtype=np.int64)
        for attribute, held in values.items():
            arrays[f"{name}:{attribute}"] = np.asarray(held, dtype=np.float64)
            info = fields.info[attribute]
            entries[attribute] = FieldEntry(
                domain=name,
                order=info.order,  # type: ignore[arg-type]  # FieldInfo checks it is 1, 2 or 3
                logarithmic=info.logarithmic,
                osmotic_Pa_m3_mol=info.osmotic_Pa_m3_mol,
            )
    header = FieldsHeader(
        solve=solve,
        model=fields.model,
        wall_extent_nm=fields.wall_extent_nm,
        bulk_mol_m3=fields.bulk_mol_m3,
        trans_bulk_mol_m3=fields.trans_bulk_mol_m3,
        fields=entries,
        wall_current_A=fields.wall_current_A,
    )
    arrays[_HEADER] = np.array(canonical(header.model_dump(by_alias=True)).decode("ascii"))
    path.parent.mkdir(parents=True, exist_ok=True)
    # A name of its own, so two writers of one run do not move each other's partial file.
    partial = path.with_name(f".{path.stem}.{uuid.uuid4().hex}.partial.npz")
    try:
        np.savez(partial, **arrays)
        partial.replace(path)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise
    return path


def _header(held: dict[str, np.ndarray], path: Path) -> FieldsHeader:
    def refused(found: str) -> InvalidValueError:
        return InvalidValueError(
            f"The file is not a fields file of {FIELDS_FILE_SCHEMA}, the schema this version "
            f"reads. {found} Ask for the run's fields again to write it anew.",
            file=str(path),
        )

    if _HEADER not in held:
        raise refused("It holds no header.")
    try:
        document = decode_floats(json.loads(str(held.pop(_HEADER))))
    except (ValueError, OverflowError) as error:
        raise refused(f"Its header is not JSON in the canonical encoding ({error}).") from error
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema != FIELDS_FILE_SCHEMA:
        raise refused(f"It names {schema or 'no schema'}.")
    try:
        return FieldsHeader.model_validate(document)
    except ValidationError as error:
        raise refused(f"Its header is refused: {error}.") from error


def read_solution_fields(path: Path) -> tuple[SolutionFields, str]:
    """Return the fields of a fields file and the hash of the solve that made them.

    Raises
    ------
    InvalidValueError
        The file has no header, is of another schema, or its arrays are not those its header
        names or do not fit together.
    """
    import numpy as np

    with np.load(path, allow_pickle=False) as handle:
        held = {key: handle[key] for key in handle.files}
    header = _header(held, path)
    named = {f"{entry.domain}:{attribute}" for attribute, entry in header.fields.items()}
    expected = named | {f"{name}_{part}" for name in DOMAINS for part in ("points_m", "cells")}
    if set(held) != expected:
        missing = ", ".join(sorted(expected - set(held))) or "none"
        unnamed = ", ".join(sorted(set(held) - expected)) or "none"
        raise InvalidValueError(
            f"The file holds arrays its header does not name ({unnamed}), or lacks arrays it "
            f"names ({missing}).",
            file=str(path),
        )
    sets = {
        name: (
            held[f"{name}_points_m"],
            held[f"{name}_cells"],
            {
                attribute: held[f"{name}:{attribute}"]
                for attribute, entry in header.fields.items()
                if entry.domain == name
            },
        )
        for name in DOMAINS
    }
    try:
        fields = SolutionFields(
            model=header.model,
            whole=sets["whole"],
            fluid=sets["fluid"],
            wall_extent_nm=header.wall_extent_nm,
            bulk_mol_m3=dict(header.bulk_mol_m3),
            trans_bulk_mol_m3=dict(header.trans_bulk_mol_m3),
            wall_current_A=(None if header.wall_current_A is None else dict(header.wall_current_A)),
            info={
                attribute: FieldInfo(entry.order, entry.logarithmic, entry.osmotic_Pa_m3_mol)
                for attribute, entry in header.fields.items()
            },
        )
    except InvalidValueError as error:
        raise InvalidValueError(
            f"The file holds arrays that are no run's fields: {error}", file=str(path)
        ) from error
    return fields, header.solve
