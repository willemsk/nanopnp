"""Arrays for every figure, read from stored artefacts in SI and the model frame; no drawing."""

from __future__ import annotations

import dataclasses
import json
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

from nanopnp.charge.kernel import check_charged, check_spacing, source_atoms, volume_density
from nanopnp.charge.protonation import PAYLOAD_NAME as PROTONATION_PAYLOAD
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.charge.stage import CHARGE_PAYLOAD, EPS_R_PAYLOAD, frame_shift_nm, stored_lattice
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import decode_floats
from nanopnp.core.quantities import DISPLAY, UNITS, Display, Unit, shown, unit_of
from nanopnp.density.grid import read_grid
from nanopnp.density.map import PAYLOAD_NAME as DENSITY_PAYLOAD
from nanopnp.density.map import DensityMap
from nanopnp.density.radii import KERNEL_RADII, resolve_protonated_radii, resolve_radii
from nanopnp.geometry.outlines import Stage5Region
from nanopnp.geometry.profile import PAYLOAD_NAME as PROFILE_PAYLOAD
from nanopnp.geometry.profile import load_profile
from nanopnp.geometry.region import PAYLOAD_NAME as REGION_PAYLOAD
from nanopnp.geometry.region import read_region
from nanopnp.geometry.shapes import CHAIN_TOL_NM, edge_points
from nanopnp.io.artefact import SWEEP_SCHEMA, Artefact, StageInputs
from nanopnp.io.results import Cut
from nanopnp.materials.electrolyte import MOLAR_PER_SI, CorrectionSwitches
from nanopnp.mesh.adapter import MeshData
from nanopnp.mesh.adapter import read as read_mesh
from nanopnp.mesh.ingest import FLUID_MATERIALS, MESH_PAYLOAD, deployed_mesh
from nanopnp.mesh.quality import QualityReport, element_quality
from nanopnp.post.export import lumen_extent_nm
from nanopnp.post.fields import (
    FIELD_ALIASES,
    FieldDifference,
    Window,
    field_at,
    field_difference_at,
    field_unit,
    field_values,
    fluid_box_nm,
    subdivided,
)
from nanopnp.post.streamlines import Streamlines, trace
from nanopnp.solve.state import NEWTON_HISTORY_KEY
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble, EnsembleFormatError, chain_characters
from nanopnp.symmetry.reduce import PAYLOAD_NAME as REDUCED_PAYLOAD
from nanopnp.symmetry.reduce import ReducedMap

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Shape
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.materials.electrolyte import Electrolyte
    from nanopnp.materials.models import CorrectionModel
    from nanopnp.post.fields import SolutionFields

__all__ = [
    "ARROWS_ACROSS",
    "CENTRED_KINDS",
    "CLIP_PERCENTILE",
    "CUTLINE_POINTS",
    "DIFFERENCE_CELLS",
    "DISPLAY",
    "DOMAIN_ORDER",
    "FIELD_ALIASES",
    "LUMEN_NM",
    "MAP_PERCENTILE",
    "OVERLAY_LEVEL",
    "OVERLAY_SMOOTHING_NM",
    "OVERLAY_SPACING_NM",
    "QOI_UNITS",
    "SCALE_KINDS",
    "SCALE_TICKS",
    "SECTION_SAMPLES",
    "SICN_FLOOR",
    "SYMLOG_SHARE",
    "Arrows",
    "ChargeProbe",
    "ChargeVolumes",
    "ColourScale",
    "CorrectionCurves",
    "Count",
    "DensityAtoms",
    "DifferenceGrid",
    "Display",
    "MapScale",
    "MeshElements",
    "Moved",
    "NewtonRung",
    "ProtonationCharges",
    "RegionDrawing",
    "ResidueAtoms",
    "ResidueCharges",
    "ResidueCopies",
    "Revolved",
    "RevolvedSurface",
    "ScaleKind",
    "StoredGrid",
    "SweepCurves",
    "SweepLine",
    "atoms_r_z_m",
    "axial_cutline",
    "axial_cuts",
    "axial_section",
    "axis_label",
    "boundary_edges",
    "case_correction_curves",
    "case_curves",
    "cell_materials",
    "chain_letters",
    "charge_grids",
    "charge_volumes",
    "cis_referenced_bias_V",
    "colour_scale",
    "contour_polygon_m",
    "correction_curves",
    "cut_samples",
    "density_section",
    "difference_grid",
    "element_sizes_m",
    "field_arrows",
    "field_menu",
    "field_streamlines",
    "field_values",
    "fields_lumen_nm",
    "fluid_outline_nm",
    "grid_contours",
    "in_window",
    "inside_outline",
    "lumen_window_nm",
    "map_scale",
    "mesh_elements",
    "muted_curves",
    "newton_history",
    "pore_window",
    "protonation_charges",
    "qoi_rows",
    "radial_cutline",
    "read_newton_history",
    "reduced_map",
    "region_drawing",
    "region_edges",
    "region_faces",
    "residue_key",
    "revolved",
    "sampled",
    "section_heights_nm",
    "section_words",
    "segment_cutline",
    "structure_atoms",
    "subdivided",
    "sweep_curves",
    "sweep_lines",
    "table_letters",
]

SICN_FLOOR = 0.3
"""The mesh gate's quality floor, marked on the SICN panel (SPECIFICATION.md NUM-14)."""

MAX_ATOMS_DRAWN = 40000

_NM = 1e-9

_BIAS = "boundary_conditions.bias_V"
"""The case path of the bias, the axis a sweep's points are placed on as the current reports it."""


def axis_label(name: str, quantity: str) -> str:
    """Return ``name (unit)`` for a quantity of :data:`DISPLAY`."""
    return f"{name} ({DISPLAY[quantity].unit})"


def _payload(artefact: Artefact, key: str) -> Path | None:
    return artefact.payload.get(key)


# --- stage 1 ---------------------------------------------------------------------------------


def atoms_r_z_m(positions_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(r, z)`` in m of ``(..., 3)`` positions in nm, with ``r = hypot(x, y)``."""
    import numpy as np

    points = np.asarray(positions_nm, dtype=np.float64).reshape(-1, 3)
    return np.hypot(points[:, 0], points[:, 1]) * _NM, points[:, 2] * _NM


def structure_atoms(artefact: Artefact) -> tuple[np.ndarray, np.ndarray] | None:
    """Return the ensemble's atoms as ``(r, z)`` in m, thinned to a drawable count."""
    path = _payload(artefact, ENSEMBLE_PAYLOAD)
    if path is None:
        return None
    r, z = atoms_r_z_m(AlignedEnsemble.read(path).positions_nm)
    stride = max(1, r.size // MAX_ATOMS_DRAWN)
    return r[::stride], z[::stride]


# --- stages 2 and 3 --------------------------------------------------------------------------


def axial_section(
    values: np.ndarray, x_nm: np.ndarray, z_nm: np.ndarray, half_width: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the ``y = 0`` section of a ``[z, y, x]`` map as ``(x, z, values[z, x])``, in m."""
    import numpy as np

    return x_nm * _NM, z_nm * _NM, np.asarray(values[:, half_width, :], dtype=np.float64)


def density_section(artefact: Artefact) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    """Return the density map's axial section, or None without its payload."""
    path = _payload(artefact, DENSITY_PAYLOAD)
    if path is None:
        return None
    density = DensityMap.read(path)
    grid = density.grid
    return axial_section(density.values, grid.axis_nm("x"), grid.axis_nm("z"), grid.half_width)


def reduced_map(artefact: Artefact) -> ReducedMap | None:
    """Return the stage-3 map (axes in nm, as stored), or None without its payload."""
    path = _payload(artefact, REDUCED_PAYLOAD)
    return None if path is None else ReducedMap.read(path)


# --- stages 4 and 5 --------------------------------------------------------------------------


def contour_polygon_m(artefact: Artefact) -> np.ndarray | None:
    """Return the conditioned contour as an ``(n, 2)`` array of ``(r, z)`` in m."""
    path = _payload(artefact, PROFILE_PAYLOAD)
    if path is None:
        return None
    return load_profile(path).as_array() * _NM


@dataclass(frozen=True)
class RegionDrawing:
    """Stage 5's named regions as outlines in m, in the model frame."""

    pore_m: np.ndarray
    membrane_m: np.ndarray
    exclusion_m: np.ndarray | None
    membrane_half_thickness_m: float
    reservoir_radius_m: float
    z_extent_m: tuple[float, float]
    record: Stage5Region


def region_drawing(artefact: Artefact) -> RegionDrawing | None:
    """Return the region record's outlines, or None without its payload."""
    path = _payload(artefact, REGION_PAYLOAD)
    if path is None:
        return None
    record = read_region(path)
    outlines = record.outlines_nm()
    z_low, z_high = outlines.z_extent_nm
    return RegionDrawing(
        pore_m=outlines.pore_nm * _NM,
        membrane_m=outlines.membrane_nm * _NM,
        exclusion_m=None if outlines.exclusion_nm is None else outlines.exclusion_nm * _NM,
        membrane_half_thickness_m=outlines.membrane_half_thickness_nm * _NM,
        reservoir_radius_m=outlines.reservoir_radius_nm * _NM,
        z_extent_m=(z_low * _NM, z_high * _NM),
        record=record,
    )


DOMAIN_ORDER = ("protein", "exclusion", "membrane", "electrolyte")
"""The faces :func:`region_faces` names, in its order: the smallest first, as a pick finds them."""


def _region_shape(record: Stage5Region) -> Shape:
    from nanopnp.geometry.pore import IdealisedRegionRecord
    from nanopnp.geometry.region import RegionRecord, build_region

    if isinstance(record, IdealisedRegionRecord):
        return record.shape(name_mouths=True)
    if isinstance(record, RegionRecord):
        return build_region(record)
    raise InvalidValueError(f"A region record of the type {type(record).__name__} has no shape.")


def region_faces(record: Stage5Region) -> dict[str, list[np.ndarray]]:
    """Return each named face of a stage-5 region as its closed rings in nm, in the model frame.

    The faces are the region's own shape's, as the mesher meshes them, so that a drawing of the
    domains is the region the record measures. The fluid's faces, ``electrolyte``, ``cis`` and
    ``trans``, are one, ``electrolyte``; the ion-exclusion shell is the face ``exclusion``. Each
    ring is an ``(n, 2)`` array whose last point repeats its first, a curve sampled as
    :func:`~nanopnp.geometry.shapes.edge_points` samples it; a face's rings fill it even-odd.
    The names are in :data:`DOMAIN_ORDER`'s order, any other after them.

    Raises
    ------
    InvalidValueError
        If ``record`` is neither of the two region records, or a face's edges do not chain
        into closed rings.
    """
    import numpy as np

    found: dict[str, list[np.ndarray]] = {}
    for face in _region_shape(record).faces:
        name = "electrolyte" if face.name in FLUID_MATERIALS else str(face.name)
        found.setdefault(name, []).extend(
            np.asarray(ring, dtype=np.float64) for ring in _rings_of(face, name)
        )
    order = {name: k for k, name in enumerate(DOMAIN_ORDER)}
    return dict(sorted(found.items(), key=lambda item: order.get(item[0], len(order))))


def _rings_of(face: Shape, name: str) -> list[list[tuple[float, float]]]:
    # A face's edges chained into closed loops, each closed by its first point repeated.
    pieces = [edge_points(edge) for edge in face.edges]
    rings = []
    while pieces:
        ring = pieces.pop(0)
        while not _joined(ring[0], ring[-1]) or len(ring) < 3:
            for index, piece in enumerate(pieces):
                if _joined(piece[0], ring[-1]):
                    ring += piece[1:]
                elif _joined(piece[-1], ring[-1]):
                    ring += piece[-2::-1]
                else:
                    continue
                pieces.pop(index)
                break
            else:
                raise InvalidValueError(
                    f"The region's face {name} has edges that do not chain into closed rings. "
                    "Build the region again."
                )
        ring[-1] = ring[0]
        rings.append(ring)
    return rings


def _joined(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return math.dist(a, b) <= CHAIN_TOL_NM


def region_edges(record: Stage5Region) -> dict[str, np.ndarray]:
    """Return each named boundary of a stage-5 region as ``(k, 2, 2)`` segments in nm.

    The boundaries are the region's own shape's, named as the mesher reads them, so they show
    before a mesh is built.

    Raises
    ------
    InvalidValueError
        If ``record`` is neither of the two region records.
    """
    import numpy as np

    shape = _region_shape(record)
    found: dict[str, list[np.ndarray]] = {}
    for edge in shape.edges:
        if edge.name is None:
            continue
        # A straight edge is its two ends; a curve, as the reservoir's arc, is sampled.
        points = np.array(edge_points(edge))
        found.setdefault(str(edge.name), []).append(np.stack((points[:-1], points[1:]), axis=1))
    return {name: np.concatenate(parts) for name, parts in found.items()}


# --- stage 6 ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class MeshElements:
    """A mesh's vertices in m, its triangles, and per element a size, two qualities and a material.

    Parameters
    ----------
    material
        Each triangle's index into ``materials``.
    """

    vertices_m: np.ndarray
    triangles: np.ndarray
    size_m: np.ndarray
    sicn: np.ndarray
    gamma: np.ndarray
    material: np.ndarray
    materials: tuple[str, ...]
    lumen_nm: tuple[float, float] = (5.0, 10.0)


def element_sizes_m(vertices_nm: np.ndarray, triangles: np.ndarray) -> np.ndarray:
    """Return each triangle's longest edge in m."""
    import numpy as np

    corners = vertices_nm[triangles]
    edges = np.stack(
        [
            np.linalg.norm(corners[:, 1] - corners[:, 0], axis=1),
            np.linalg.norm(corners[:, 2] - corners[:, 1], axis=1),
            np.linalg.norm(corners[:, 0] - corners[:, 2], axis=1),
        ]
    )
    return np.asarray(edges.max(axis=0) * _NM)


def mesh_elements(data: MeshData, quality: QualityReport | None = None) -> MeshElements:
    """Return the per-element size, quality and material of ``data``; quality from ``quality``."""
    report = element_quality(data) if quality is None else quality
    extent = None
    if "wall" in data.boundaries:
        extent = lumen_extent_nm(data.vertices[data.edges_of("wall").ravel()])
    return MeshElements(
        vertices_m=data.vertices * _NM,
        triangles=data.triangles,
        size_m=element_sizes_m(data.vertices, data.triangles),
        sicn=report.sicn,
        gamma=report.gamma,
        material=data.triangle_material,
        materials=data.materials,
        lumen_nm=lumen_window_nm(extent),
    )


def boundary_edges(data: MeshData) -> dict[str, np.ndarray]:
    """Return each boundary group's ``(k, 2, 2)`` segments in nm, by name."""
    return {name: data.vertices[data.edges_of(name)] for name in data.boundaries}


def mesh_of(artefact: Artefact, inputs: StageInputs | None) -> MeshElements | None:
    """Return the mesh a run solves on: deployed with inputs, else the stage-6 payload."""
    if inputs is not None:
        ingested = deployed_mesh(inputs.resolved, artefact, solved=True)
        return mesh_elements(ingested.data, ingested.quality)
    path = _payload(artefact, MESH_PAYLOAD)
    return None if path is None else mesh_elements(read_mesh(path, format="msh41"))


# --- stage 7 ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class ProtonationCharges:
    """Each titratable residue's charge, mean over the frames, in e."""

    label: tuple[str, ...]
    charge_e: np.ndarray


def protonation_charges(artefact: Artefact) -> ProtonationCharges | None:
    """Return the residues' charges, or None without the table."""
    import numpy as np

    path = _payload(artefact, PROTONATION_PAYLOAD)
    if path is None:
        return None
    table = ProtonationTable.read(path)
    charge = np.asarray(table.residue_charge_e, dtype=np.float64)
    if charge.ndim == 2:
        charge = charge.mean(axis=0)
    labels = tuple(
        f"{name}{resid}{chain}"
        for name, resid, chain in zip(
            table.residue_name, table.residue_resid, table.residue_chain, strict=True
        )
    )
    return ProtonationCharges(labels, charge)


STRIP_MIN_CHARGE_E = 0.5
"""A residue is listed among the charged ones when its charge is at least this, in e."""

REACH_WIDTHS = 4.0
"""The distance, in smearing widths, beyond which an atom's density is not summed at a point."""


def chain_letters(chains: Iterable[str]) -> dict[str, str]:
    """Return the one PDB character each chain is written as, which Mol* reads back.

    Chains of one character keep it; where any key is longer (a segment id, ``PROA``), every chain
    takes ``A``, ``B``, … in order of first appearance, as the protonation stage writes its PQR.
    """
    ordered = list(dict.fromkeys(str(chain) for chain in chains))
    try:
        return chain_characters(ordered)
    except EnsembleFormatError:
        return {chain: chain.strip()[:1] or "A" for chain in ordered}


def table_letters(table: ProtonationTable) -> dict[str, str]:
    """Return the chain characters a protonation table's PQR was written with."""
    recorded = table.header.get("chains")
    if isinstance(recorded, Mapping):
        return {str(chain): str(letter) for chain, letter in recorded.items()}
    return chain_letters(table.chain.tolist())


def residue_key(chain: str, resid: int, icode: str) -> str:
    """Return the name a residue goes by on the molecule and on the map, ``<chain>:<resid><icode>``.

    The chain is its one PDB column (:func:`chain_letters`), which is all Mol* reads back; a blank
    chain is ``A``.
    """
    return f"{chain.strip()[:1] or 'A'}:{resid}{icode.strip()[:1]}"


class ResidueCopies:
    """Which residues are copies of one another: the chains at one position of the ring's units.

    Under Cn, n ≥ 2, stage 1 checked that the chains at one position of their units hold
    the same residue at a shared number, so a residue is named once, under its first unit's
    chain, or under the first unit's that holds it where :meth:`among` names the residues
    present. Under C1, without stage 1, or where the header's units cannot be read so, each
    chain's residue stands alone.
    """

    def __init__(self, groups: Mapping[str, tuple[str, ...]] | None = None) -> None:
        self._members: dict[str, tuple[str, ...]] = dict(groups or {})
        self._group: dict[str, str] = {
            member: first for first, members in self._members.items() for member in members
        }
        self._first: dict[str, str] = {}

    def among(self, present: Iterable[str]) -> ResidueCopies:
        """Return these copies, each residue named by its first copy among the keys ``present``."""
        held = set(present)
        named = ResidueCopies(self._members)
        for key in held:
            base = self._base(key)
            if base not in named._first:
                named._first[base] = next(copy for copy in self.copies(base) if copy in held)
        return named

    def _base(self, key: str) -> str:
        chain, _, rest = key.partition(":")
        return f"{self._group.get(chain, chain)}:{rest}"

    @classmethod
    def of(
        cls, structure: Artefact | None, letters: Mapping[str, str] | None = None
    ) -> ResidueCopies:
        """Return the copies stage 1's header names, the chains named by ``letters``.

        Parameters
        ----------
        letters
            Each chain's PDB character; by default :func:`chain_letters` of the header's chains.
        """
        header = structure.summary if structure is not None else {}
        n, units = header.get("n"), header.get("chains_cyclic_order")
        if not (isinstance(n, int) and n >= 2 and isinstance(units, list) and len(units) == n):
            return cls()
        chains = [str(unit).split("+") for unit in units]
        if len({len(unit) for unit in chains}) != 1:
            return cls()
        if letters is None:
            listed = header.get("chains_file_order")
            letters = chain_letters(
                listed if isinstance(listed, list) else [c for unit in chains for c in unit]
            )
        named = [
            [letters.get(chain, chain.strip()[:1] or "A") for chain in unit] for unit in chains
        ]
        flat = [letter for unit in named for letter in unit]
        if len(set(flat)) != len(flat):
            return cls()
        return cls(
            {
                named[0][position]: tuple(unit[position] for unit in named)
                for position in range(len(named[0]))
            }
        )

    def group(self, key: str) -> str:
        """Return the key a residue is named by: its first present copy's, else its first unit's."""
        base = self._base(key)
        return self._first.get(base, base)

    def copies(self, key: str) -> tuple[str, ...]:
        """Return the keys of every copy of a residue, its first unit's first."""
        chain, _, rest = self._base(key).partition(":")
        return tuple(f"{member}:{rest}" for member in self._members.get(chain, (chain,)))


@dataclass(frozen=True)
class ChargeProbe:
    """The deposit's charge density at a point and the residues adding most of it.

    Each row is a residue's key, its signed density in e nm^-3 and its share: its magnitude over
    the sum of every residue's, None where that sum is zero. The rows and *Others* sum to the
    density.
    """

    r_nm: float
    z_nm: float
    density_e_nm3: float
    rows: tuple[tuple[str, float, float | None], ...]
    others_e_nm3: float
    others_share: float | None


class ResidueCharges:
    """Each charged atom of a deposit, by residue: where it sits in (r, z) and what it carries.

    The atoms are the deposit's own, in the model frame, so a residue's markers fall where its
    charge is on the map, and a point on the map names the residues whose charge is there. A
    residue is named once with its copies (:class:`ResidueCopies`).
    """

    @classmethod
    def of(
        cls,
        protonation: Artefact,
        charge: Artefact,
        resolved: ResolvedCase,
        structure: Artefact | None = None,
    ) -> ResidueCharges | None:
        """Return the charges of a walk's stage-7 deposit, or None where it deposits none."""
        if CHARGE_PAYLOAD not in charge.payload or stored_lattice(charge) is None:
            return None
        table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
        return cls(table, resolved, ResidueCopies.of(structure, table_letters(table)))

    def __init__(
        self,
        table: ProtonationTable,
        resolved: ResolvedCase,
        copies: ResidueCopies | None = None,
    ) -> None:
        import numpy as np

        atoms = source_atoms(
            table,
            sharpness=resolved.smearing.sharpness,
            shift_z_nm=frame_shift_nm(resolved),
        )
        self._r, self._z = atoms.r_nm, atoms.z_nm
        self._width, self._weight = atoms.width_nm, atoms.weight_e
        letters = table_letters(table)
        held = (
            residue_key(letters[str(c)], int(r), str(i))
            for c, r, i in zip(
                table.residue_chain.tolist(),
                table.residue_resid.tolist(),
                table.residue_icode.tolist(),
                strict=True,
            )
        )
        self._copies = (copies if copies is not None else ResidueCopies()).among(held)
        # Every charged atom of every frame (an ensemble is tens of frames of tens of thousands of
        # atoms), keyed through plain lists and grouped in one pass in order of first appearance,
        # which the list's order follows.
        chain, resid, icode = table.chain.tolist(), table.resid.tolist(), table.icode.tolist()
        resname = table.resname.tolist()
        rows = atoms.atom.tolist()
        own = [residue_key(letters[str(chain[i])], int(resid[i]), str(icode[i])) for i in rows]
        self._keys: list[str] = [self._copies.group(key) for key in own]
        self._names = [str(resname[i]).strip() for i in rows]
        grouped: dict[str, list[int]] = {}
        present: dict[str, dict[str, None]] = {}
        for position, key in enumerate(self._keys):
            grouped.setdefault(key, []).append(position)
            present.setdefault(key, {})[own[position]] = None
        self._rows: dict[str, np.ndarray] = {
            key: np.array(found, dtype=np.intp) for key, found in grouped.items()
        }
        self._present: dict[str, tuple[str, ...]] = {
            key: tuple(member for member in self._copies.copies(key) if member in present[key])
            or tuple(present[key])
            for key in grouped
        }

    def __contains__(self, key: object) -> bool:
        """Say whether a residue key names a residue, or a copy of one, that carries charge."""
        return isinstance(key, str) and self._copies.group(key) in self._rows

    def group(self, key: str) -> str:
        """Return the key a residue is listed by, its copies together."""
        return self._copies.group(key)

    def copies(self, key: str) -> tuple[str, ...]:
        """Return the keys of a residue's copies that carry charge, its first unit's first."""
        return self._present.get(self._copies.group(key), ())

    def name(self, key: str) -> str:
        """Return the residue name of a charged residue, as ``ASP``; "" for a key not listed."""
        rows = self._rows.get(self._copies.group(key))
        return "" if rows is None else self._names[int(rows[0])]

    def residues(self) -> list[tuple[str, str, float, int]]:
        """Return ``(key, name, charge_e, copies)`` of each strongly charged residue, named once.

        ``charge_e`` is one copy's: the residue's atoms of every frame and every copy, summed and
        divided by its copies.
        """
        found = []
        for key, rows in self._rows.items():
            count = len(self._present[key])
            charge = float(self._weight[rows].sum()) / count
            if abs(charge) >= STRIP_MIN_CHARGE_E:
                found.append((key, self._names[int(rows[0])], charge, count))
        return found

    def markers(self, key: str) -> list[tuple[float, float, float]]:
        """Return the ``(r_nm, z_nm, q_e)`` of each charged atom of a residue, every copy's."""
        return [
            (float(self._r[i]), float(self._z[i]), float(self._weight[i]))
            for i in self._rows[self._copies.group(key)]
        ]

    def at(self, r_nm: float, z_nm: float, n: int = 5) -> list[tuple[str, float]]:
        """Return the ``n`` residues adding most charge density at a point, as ``(key, e/nm^3)``.

        A residue's density is its copies' sum.
        """
        return [(key, density) for key, density, _ in self.probe(r_nm, z_nm, n).rows]

    def probe(self, r_nm: float, z_nm: float, n: int = 5) -> ChargeProbe:
        """Return the charge density at a point and the ``n`` residues adding most of it.

        The density sums every charged atom within :data:`REACH_WIDTHS` widths of the point; the
        rest of the residues are summed as *Others*. A point at negative r reads as at ``|r|``.
        """
        import numpy as np

        radius = abs(r_nm)
        reach = REACH_WIDTHS * self._width
        near = np.flatnonzero((np.abs(self._z - z_nm) < reach) & (np.abs(self._r - radius) < reach))
        densities = volume_density(
            np.array(radius), np.array(z_nm), self._r[near], self._z[near], self._width[near]
        )
        totals: dict[str, float] = {}
        for i, density in zip(near, np.atleast_1d(densities), strict=True):
            key = self._keys[i]
            totals[key] = totals.get(key, 0.0) + float(self._weight[i]) * float(density)
        ranked = sorted(totals.items(), key=lambda item: -abs(item[1]))
        magnitude = math.fsum(abs(value) for value in totals.values())

        def share(value: float) -> float | None:
            return abs(value) / magnitude if magnitude > 0.0 else None

        shown, rest = ranked[:n], [value for _, value in ranked[n:]]
        return ChargeProbe(
            r_nm=r_nm,
            z_nm=z_nm,
            density_e_nm3=math.fsum(totals.values()),
            rows=tuple((key, value, share(value)) for key, value in shown),
            others_e_nm3=math.fsum(rest),
            others_share=(math.fsum(abs(value) for value in rest) / magnitude)
            if magnitude > 0.0
            else None,
        )


def inside_outline(loop: np.ndarray, r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
    """Return whether each point ``(r_nm[i], z_nm[i])`` lies inside a closed ``(n, 2)`` loop.

    The even-odd rule, an edge counted where ``z0 <= z < z1`` and it crosses below ``r``, as the
    solid fraction's own test: a point on an edge facing larger ``r``, or on a lower edge, is
    inside.
    """
    import numpy as np

    points = np.asarray(loop, dtype=np.float64)
    r = np.asarray(r_nm, dtype=np.float64)
    z = np.asarray(z_nm, dtype=np.float64)
    inside = np.zeros(r.shape, dtype=bool)
    for start, end in zip(points, np.roll(points, -1, axis=0), strict=True):
        low, high = min(start[1], end[1]), max(start[1], end[1])
        crossing = (low <= z) & (z < high)
        if not bool(crossing.any()):
            continue
        at = start[0] + (z[crossing] - start[1]) * (end[0] - start[0]) / (end[1] - start[1])
        inside[crossing] ^= at < r[crossing]
    return inside


@dataclass(frozen=True)
class Count:
    """A residue's atoms an edit moves and their charge, each per copy and per frame."""

    atoms: float
    charge_e: float


@dataclass(frozen=True)
class Moved:
    """The residues whose atoms an edit moves, each way, keyed as :class:`ResidueCopies` names them.

    Parameters
    ----------
    out
        Atoms inside the outline the edit started from and outside the edit: into the water.
    in_
        Atoms outside the outline the edit started from and inside the edit: into the protein.
    """

    out: dict[str, Count]
    in_: dict[str, Count]


class ResidueAtoms:
    """Every atom of the protonation table, every frame, in stage 1's frame reduced to (r, z).

    The outlines, built or supplied, are in stage 1's frame, so an atom's side of an outline is
    read without the model frame's shift.
    """

    @classmethod
    def of(cls, protonation: Artefact, structure: Artefact | None = None) -> ResidueAtoms:
        """Return the atoms of a protonation artefact, named with stage 1's copies."""
        table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
        return cls(table, ResidueCopies.of(structure, table_letters(table)))

    def __init__(self, table: ProtonationTable, copies: ResidueCopies | None = None) -> None:
        import numpy as np

        positions = np.asarray(table.positions_nm, dtype=np.float64)
        self._r = np.hypot(positions[:, 0], positions[:, 1])
        self._z = positions[:, 2].copy()
        self._charge = np.asarray(table.charge_e, dtype=np.float64)
        self._frames = table.frames
        letters = table_letters(table)
        chain, resid, icode = table.chain.tolist(), table.resid.tolist(), table.icode.tolist()
        own = [
            residue_key(letters[str(c)], int(r), str(i))
            for c, r, i in zip(chain, resid, icode, strict=True)
        ]
        self._copies = (copies if copies is not None else ResidueCopies()).among(own)
        keys = [self._copies.group(key) for key in own]
        index = {key: number for number, key in enumerate(dict.fromkeys(keys))}
        self._keys = list(index)
        self._key_of = np.array([index[key] for key in keys], dtype=np.intp)
        present: dict[str, dict[str, None]] = {}
        self._names: dict[str, str] = {}
        for key, member, name in zip(keys, own, table.resname.tolist(), strict=True):
            present.setdefault(key, {})[member] = None
            self._names.setdefault(key, str(name).strip())
        self._present = {key: tuple(members) for key, members in present.items()}
        self._count = np.array([len(present[key]) for key in self._keys], dtype=np.float64)

    @property
    def r_nm(self) -> np.ndarray:
        """Return every atom's distance from the axis, in nm."""
        return self._r

    def group(self, key: str) -> str:
        """Return the key a residue is named by, its copies together."""
        return self._copies.group(key)

    def copies(self, key: str) -> tuple[str, ...]:
        """Return the keys of a residue's copies the table holds, its first unit's first."""
        return self._present.get(self._copies.group(key), ())

    def name(self, key: str) -> str:
        """Return a residue's name as the table writes it, or empty where it holds none."""
        return self._names.get(self._copies.group(key), "")

    @property
    def z_nm(self) -> np.ndarray:
        """Return every atom's height in stage 1's frame, in nm."""
        return self._z

    def moved(self, before: np.ndarray, after: np.ndarray) -> Moved:
        """Return the residues whose atoms ``after`` puts across ``before``, each way."""
        import numpy as np

        was = inside_outline(before, self._r, self._z)
        now = inside_outline(after, self._r, self._z)
        found = []
        for mask in (was & ~now, ~was & now):
            atoms = np.bincount(self._key_of[mask], minlength=len(self._keys)).astype(np.float64)
            charge = np.bincount(
                self._key_of[mask], weights=self._charge[mask], minlength=len(self._keys)
            )
            scale = self._frames * self._count
            found.append(
                {
                    self._keys[k]: Count(float(atoms[k] / scale[k]), float(charge[k] / scale[k]))
                    for k in np.flatnonzero(atoms)
                }
            )
        return Moved(found[0], found[1])

    def markers(self, key: str) -> list[tuple[float, float, float]]:
        """Return the ``(r_nm, z_nm, q_e)`` of a residue's atoms, every copy's and frame's."""
        import numpy as np

        group = self._copies.group(key)
        if group not in self._keys:
            return []
        rows = np.flatnonzero(self._key_of == self._keys.index(group))
        return [(float(self._r[i]), float(self._z[i]), float(self._charge[i])) for i in rows]


class DensityAtoms:
    """Stage 2's atoms and kernel widths, as the density stage smears them, by residue."""

    @classmethod
    def of(
        cls,
        resolved: ResolvedCase,
        structure: Artefact,
        protonation: Artefact | None = None,
    ) -> DensityAtoms:
        """Return the atoms ``geometry.density.atoms`` names: the protonation table's, or stage 1's.

        Raises
        ------
        InvalidValueError
            If the case carries no density block, or names the protonated atoms without a table.
        """
        import numpy as np

        spec = resolved.density
        if spec is None:
            raise InvalidValueError(
                f"The case {resolved.name!r} carries no density block. Add geometry.density.",
                case_paths=("geometry.density",),
            )
        if spec.atoms == "protonated":
            if protonation is None:
                raise InvalidValueError(
                    "The density smears the protonated atoms, and none are built.",
                    case_paths=("geometry.density.atoms",),
                )
            table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
            letters = table_letters(table)
            radii = resolve_protonated_radii(KERNEL_RADII[spec.kernel], table).radii_nm
            positions = np.asarray(table.positions_nm, dtype=np.float64)
            chain, resid, icode = table.chain, table.resid, table.icode
        else:
            ensemble = AlignedEnsemble.read(structure.payload[ENSEMBLE_PAYLOAD])
            letters = chain_letters(ensemble.chain.tolist())
            radii = resolve_radii(
                KERNEL_RADII[spec.kernel],
                resname=ensemble.resname,
                atom=ensemble.name,
                chain=ensemble.chain,
                resid=ensemble.resid,
                icode=ensemble.icode,
            ).radii_nm
            frames = ensemble.frames
            positions = np.asarray(ensemble.positions_nm, dtype=np.float64).reshape(-1, 3)
            radii = np.tile(np.asarray(radii, dtype=np.float64), frames)
            chain, resid, icode = (
                np.tile(column, frames)
                for column in (ensemble.chain, ensemble.resid, ensemble.icode)
            )
        own = [
            residue_key(letters[str(c)], int(r), str(i))
            for c, r, i in zip(chain.tolist(), resid.tolist(), icode.tolist(), strict=True)
        ]
        copies = ResidueCopies.of(structure, letters).among(own)
        keys = [copies.group(key) for key in own]
        return cls(
            np.hypot(positions[:, 0], positions[:, 1]),
            positions[:, 2],
            spec.sharpness * np.asarray(radii, dtype=np.float64),
            keys,
        )

    def __init__(
        self, r_nm: np.ndarray, z_nm: np.ndarray, width_nm: np.ndarray, keys: Sequence[str]
    ) -> None:
        import numpy as np

        self._r, self._z, self._width = r_nm, z_nm, width_nm
        index = {key: number for number, key in enumerate(dict.fromkeys(keys))}
        self._keys = list(index)
        self._key_of = np.array([index[key] for key in keys], dtype=np.intp)

    @property
    def width_nm(self) -> np.ndarray:
        """Return every atom's kernel width, in nm, in the order stage 2 deposits them."""
        return self._width

    def nearest(self, r_nm: float, z_nm: float, n: int = 5) -> list[tuple[str, float]]:
        """Return the ``n`` residues nearest a point, as ``(key, distance in kernel widths)``.

        Stage 2's density is a union of its atoms, not a sum, so a point is named by the atoms
        whose kernel reaches it first: each residue's least ``|(r, z) - (r_i, z_i)| / w_i``.
        """
        import numpy as np

        scaled = np.hypot(self._r - r_nm, self._z - z_nm) / self._width
        least = np.full(len(self._keys), np.inf)
        np.minimum.at(least, self._key_of, scaled)
        order = np.argsort(least, kind="stable")[:n]
        return [(self._keys[k], float(least[k])) for k in order if np.isfinite(least[k])]


CLIP_PERCENTILE = 90.0
"""The share of a charge's size, in percent, its colour scale opens on: a few atoms near the axis
set the largest value, so a scale to it leaves the bulk of a map at its middle colour."""


@dataclass(frozen=True)
class ColourScale:
    """A charge's colour scale each side of zero: its largest size, and the size it opens on."""

    largest: float
    clip: float

    def reach(self, span: float | None = None) -> float:
        """Return how far the scale runs each side of zero, ``span`` where given.

        The first of ``span``, the clip and the largest size that is above zero; 1 where none
        is, a range a colour map can divide by.
        """
        for value in (span, self.clip, self.largest):
            if value is not None and value > 0.0:
                return value
        return 1.0

    def full(self) -> tuple[float, float]:
        """Return the range symmetric about zero to the largest size; ``(-1, 1)`` where it is 0."""
        if self.largest > 0.0:
            return -self.largest, self.largest
        return -1.0, 1.0


def colour_scale(values: np.ndarray) -> ColourScale:
    """Return the colour scale of a charge's values: the :data:`CLIP_PERCENTILE` of its size.

    The percentile is of the values that are not zero, so the space no charge reaches does not
    pull it down; a charge with none opens on 0.
    """
    import numpy as np

    sizes = np.abs(np.asarray(values, dtype=np.float64))
    sizes = sizes[np.isfinite(sizes)]
    carried = sizes[sizes > 0.0]
    if not carried.size:
        return ColourScale(0.0, 0.0)
    return ColourScale(float(carried.max()), float(np.percentile(carried, CLIP_PERCENTILE)))


MAP_PERCENTILE = 99.0
"""The percentile of a quantity's size a field map's scale across zero opens on: a few nodes beside
a charged atom then do not wash out the rest."""

SCALE_KINDS: tuple[ScaleKind, ...] = ("linear", "log", "symlog")
"""The colour scales a map's bar takes: linear, log, and a symmetric log linear about zero."""

CENTRED_KINDS: tuple[ScaleKind, ...] = ("linear", "symlog")
"""The colour scales a map centred on zero takes: a log scale holds no zero."""

SYMLOG_SHARE = 1e-3
"""A symmetric log's linear width by default, as a share of the larger end's magnitude."""

SCALE_TICKS = 9
"""The most ticks a bar's log or symmetric log scale stands."""

type ScaleKind = Literal["linear", "log", "symlog"]


@dataclass(frozen=True)
class MapScale:
    """A field map's colour scale: its ends, whether it clips the values, and whether it is signed.

    The colours are spread evenly over the scale's coordinate: the value itself on a linear
    scale, log10 of the value, at least the low end, on a log scale, and
    sign(v)·log10(1 + |v|/w) on a symmetric log of linear width ``width``.

    Parameters
    ----------
    signed
        The scale is centred on zero and takes a diverging map.
    """

    low: float
    high: float
    clipped: bool
    signed: bool
    kind: ScaleKind = "linear"
    width: float | None = None

    @property
    def ends(self) -> tuple[float, float]:
        """The scale's ``(low, high)``."""
        return self.low, self.high

    @property
    def span(self) -> tuple[float, float]:
        """The coordinate's ``(low, high)``, the ends a colour table spans."""
        low, high = self.coordinate([self.low, self.high])
        return float(low), float(high)

    def coordinate(self, values: object) -> np.ndarray:
        """Return each value in the scale's coordinate, a NaN kept."""
        import numpy as np

        array = np.asarray(values, dtype=np.float64)
        if self.kind == "log":
            found: np.ndarray = np.log10(np.maximum(array, self.low))
            return found
        if self.kind == "symlog":
            width = self._width()
            with np.errstate(invalid="ignore"):
                found = np.sign(array) * np.log10(1.0 + np.abs(array) / width)
            return found
        return array.copy()

    def values_of(self, coordinates: object) -> np.ndarray:
        """Return the values at points of the scale's coordinate, :meth:`coordinate`'s inverse."""
        import numpy as np

        array = np.asarray(coordinates, dtype=np.float64)
        if self.kind == "log":
            found: np.ndarray = 10.0**array
            return found
        if self.kind == "symlog":
            found = np.sign(array) * self._width() * (10.0 ** np.abs(array) - 1.0)
            return found
        return array.copy()

    def value_of(self, coordinate: float) -> float:
        """Return the value at one point of the scale's coordinate, as :meth:`values_of` does."""
        return float(self.values_of(coordinate))

    def ticks(self) -> list[float]:
        """Return the values the bar's ticks stand at, ascending; none on a linear scale.

        A log scale's stand at each power of ten within the ends, a symmetric log's at 0 and at
        ±w·10^k within them; every other is dropped until at most :data:`SCALE_TICKS` remain.
        """
        if self.kind == "linear":
            return []
        low, high = self.low, self.high
        # A power of ten computed in floating point may land a rounding off an end it equals.
        slack = 1e-12 * max(abs(low), abs(high))
        found: list[float] = []
        if self.kind == "log":
            power = math.ceil(math.log10(low) - 1e-12)
            # 10.0**309 overflows a float.
            while power < 309 and 10.0**power <= high + slack:
                found.append(float(10.0**power))
                power += 1
        else:
            width = self._width()
            found = [0.0] if low <= 0.0 <= high else []
            power = 0
            # 10.0**309 overflows a float.
            while power < 309 and (step := width * 10.0**power) <= max(-low, high) + slack:
                found += [value for value in (-step, step) if low - slack <= value <= high + slack]
                power += 1
            found.sort()
        while len(found) > SCALE_TICKS:
            found = found[::2]
        return found

    def _width(self) -> float:
        return self.width if self.width is not None else 1.0


def _linear_scale(
    values: np.ndarray,
    nodal: tuple[float, float],
    typed: tuple[float, float] | None,
    centred: bool,
) -> MapScale:
    import numpy as np

    if typed is not None:
        return MapScale(typed[0], typed[1], False, typed[0] < 0.0 < typed[1])
    finite = values[np.isfinite(values)]
    if not finite.size:
        return MapScale(-0.5, 0.5, False, True) if centred else MapScale(0.0, 1.0, False, False)
    low, high = float(finite.min()), float(finite.max())
    largest = max(-low, high)
    if centred and largest == 0.0:
        return MapScale(-0.5, 0.5, False, True)
    if centred or (low < 0.0 < high and nodal[0] < 0.0 < nodal[1]):
        top = float(np.percentile(np.abs(finite), MAP_PERCENTILE))
        top = top if top > 0.0 else largest
        return MapScale(-top, top, top < largest, True)
    if high > low:
        return MapScale(low, high, False, False)
    return MapScale(low - 0.5, high + 0.5, False, False)


def map_scale(
    values: np.ndarray,
    nodal: tuple[float, float],
    *,
    typed: tuple[float, float] | None = None,
    kind: ScaleKind = "linear",
    width: float | None = None,
    centred: bool = False,
) -> MapScale:
    """Return a field map's colour scale over ``values``, the field read on the map's grid.

    A typed range is taken as given, signed where it crosses zero. Otherwise the scale is signed
    where the values cross zero and the field's nodal range ``nodal`` does too, and spans the
    :data:`MAP_PERCENTILE` of every finite size, zeros included; a value read between nodes can
    cross zero where the nodes keep one sign. A one-signed scale spans the values, widened by
    0.5 each side where they are one number; no finite value gives ``(0, 1)``.

    Where ``centred``, as for a difference of two runs, a scale with no typed range is signed
    whatever the values' signs, reads no nodal range, and is ``(-0.5, 0.5)`` where no value
    differs from zero. A log scale holds no zero, so a centred one is drawn as a symmetric log.

    A symmetric log takes the linear scale's ends, its linear width ``width`` or by default
    :data:`SYMLOG_SHARE` of the larger end's magnitude. A log scale's low end is the typed one
    where above zero, else the least value above zero, and is clipped where a value lies below
    it; its high end is the typed one, else the largest value, a decade above the low where not
    above it. With no low end above zero the scale stays linear.
    """
    import numpy as np

    if kind not in SCALE_KINDS:
        raise InvalidValueError(f"A colour scale is linear, log or symlog, not {kind}.")
    array = np.asarray(values, dtype=np.float64)
    linear = _linear_scale(array, nodal, typed, centred)
    if kind == "symlog" or (centred and kind == "log"):
        larger = max(abs(linear.low), abs(linear.high))
        if width is None:
            width = SYMLOG_SHARE * larger if larger > 0.0 else 1.0
        if not (math.isfinite(width) and width > 0.0):
            raise InvalidValueError(f"A symmetric log's linear width is above zero, not {width:g}.")
        return dataclasses.replace(linear, kind="symlog", width=width)
    if kind == "linear":
        return linear
    finite = array[np.isfinite(array)]
    above = finite[finite > 0.0]
    if typed is not None and typed[0] > 0.0:
        low = typed[0]
    elif above.size:
        low = float(above.min())
    else:
        return linear
    high = typed[1] if typed is not None else float(above.max()) if above.size else low
    if high <= low:
        high = 10.0 * low
    return MapScale(low, high, bool((finite < low).any()), False, "log")


def grid_contours(
    r_nm: np.ndarray, z_nm: np.ndarray, values: np.ndarray, levels: Sequence[float]
) -> np.ndarray:
    """Return the contour lines of a grid's values as segments ``[n, 2, 2]`` of points ``(r, z)``.

    ``values`` is ``[iz, ir]`` at the cells' centres ``r_nm`` and ``z_nm``, read straight between
    them; a cell with no value ends the lines beside it.
    """
    import numpy as np
    from skimage.measure import find_contours

    array = np.asarray(values, dtype=np.float64)
    found = [np.empty((0, 2, 2))]
    if min(array.shape) < 2:
        return found[0]
    rows, columns = np.arange(len(z_nm)), np.arange(len(r_nm))
    for level in levels:
        for line in find_contours(array, level):  # type: ignore[no-untyped-call]
            at = np.column_stack(
                [np.interp(line[:, 1], columns, r_nm), np.interp(line[:, 0], rows, z_nm)]
            )
            found.append(np.stack([at[:-1], at[1:]], axis=1))
    return np.concatenate(found)


OVERLAY_SPACING_NM = 0.2
"""The overlay's grid spacing, in nm (§8.2.44 AT4)."""

OVERLAY_SMOOTHING_NM = 0.4
"""The least kernel width the overlay spreads an atom's charge over, in nm (§8.2.44 AT4)."""

OVERLAY_LEVEL = 0.1
"""The fraction of a volume's largest magnitude its isosurfaces are first drawn at."""


class ChargeVolumes:
    """The deposit's charge density on one 3D grid, and its mean about the axis, in e/nm^3.

    Both are indexed ``[ix, iy, iz]`` in stage 1's frame from ``origin_nm`` at ``spacing_nm``.
    Each atom's charge is spread over a Gaussian of width at least ``smoothing_nm``, so the grid
    resolves it; ``revolved`` is the closed-form mean about the axis of the same Gaussians, so it
    is the mean of ``full`` over the azimuth but for each Gaussian's cut-off at
    :data:`REACH_WIDTHS` widths, where it is 1.1 x 10^-7 of its peak.
    """

    def __init__(
        self,
        origin_nm: tuple[float, float, float],
        spacing_nm: float,
        smoothing_nm: float,
        full: np.ndarray,
        revolved: np.ndarray,
        atoms: tuple[np.ndarray, np.ndarray, np.ndarray],
    ) -> None:
        self.origin_nm = origin_nm
        self.spacing_nm = spacing_nm
        self.smoothing_nm = smoothing_nm
        self.full = full
        self.revolved = revolved
        self._positions, self._width, self._weight = atoms

    def peak(self, which: str) -> float:
        """Return the largest magnitude of ``full`` or ``revolved``, in e/nm^3."""
        return float(abs(self.full if which == "full" else self.revolved).max())

    def level(self, which: str) -> float:
        """Return the level a volume's isosurfaces are first drawn at, in e/nm^3."""
        return OVERLAY_LEVEL * self.peak(which)

    def axes_nm(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return the grid's x, y and z, in nm."""
        import numpy as np

        return cast(
            "tuple[np.ndarray, np.ndarray, np.ndarray]",
            tuple(
                self.origin_nm[axis] + self.spacing_nm * np.arange(self.full.shape[axis])
                for axis in range(3)
            ),
        )

    def full_at(self, points_nm: np.ndarray) -> np.ndarray:
        """Return the 3D charge density at ``(k, 3)`` points in stage 1's frame, in e/nm^3."""
        import numpy as np

        points = np.asarray(points_nm, dtype=np.float64).reshape(-1, 3)
        found = np.zeros(len(points))
        for i in range(len(self._weight)):
            width = float(self._width[i])
            squared = np.sum((points - self._positions[i]) ** 2, axis=1) / width**2
            near = squared <= REACH_WIDTHS**2
            found[near] += (
                float(self._weight[i]) * math.pi**-1.5 * width**-3 * np.exp(-squared[near])
            )
        return found


def charge_volumes(
    table: ProtonationTable,
    resolved: ResolvedCase,
    spacing_nm: float = OVERLAY_SPACING_NM,
    smoothing_nm: float = OVERLAY_SMOOTHING_NM,
) -> ChargeVolumes:
    """Return the deposit's charge in 3D and its mean about the axis, smoothed for the picture.

    Each charged atom of every frame carries ``q / frames``, as stage 7 deposits it, spread over a
    Gaussian of width ``max(w_i, smoothing_nm)``, ``w_i`` stage 7's own, and summed within
    :data:`REACH_WIDTHS` widths; the box spans every charged atom by as many widths.

    Raises
    ------
    ChargeFieldError
        If the table holds no charged atom, or the spacing exceeds half the narrowest width.
    """
    import numpy as np
    from scipy.special import i0e

    source = source_atoms(table, sharpness=resolved.smearing.sharpness)
    check_charged(source)
    width = np.maximum(source.width_nm, smoothing_nm)
    check_spacing(dataclasses.replace(source, width_nm=width), spacing_nm)
    positions = np.asarray(table.positions_nm, dtype=np.float64)[source.atom]
    weight = source.weight_e
    reach = REACH_WIDTHS * width
    # The grid is symmetric about the axis, so its columns share their distances from it.
    half = float(np.max(np.hypot(positions[:, 0], positions[:, 1]) + reach))
    across = math.ceil(half / spacing_nm)
    low_z = float(np.min(positions[:, 2] - reach))
    high_z = float(np.max(positions[:, 2] + reach))
    along = math.ceil((high_z - low_z) / spacing_nm) + 1
    origin = (-across * spacing_nm, -across * spacing_nm, low_z)
    shape = (2 * across + 1, 2 * across + 1, along)
    x = origin[0] + spacing_nm * np.arange(shape[0])
    z = origin[2] + spacing_nm * np.arange(shape[2])

    full = np.zeros(shape)
    y = x
    for i in range(len(weight)):
        # Each atom's Gaussian is the product of one per axis, added over the cube of its reach
        # with the points beyond the reach left out.
        w, limit = float(width[i]), float(reach[i])
        window = []
        for axis, values in enumerate((x, y, z)):
            first = max(0, math.floor((positions[i, axis] - limit - origin[axis]) / spacing_nm))
            last = min(
                shape[axis], math.ceil((positions[i, axis] + limit - origin[axis]) / spacing_nm) + 1
            )
            window.append((first, last, (values[first:last] - positions[i, axis]) ** 2))
        (x0, x1, dx), (y0, y1, dy), (z0, z1, dz) = window
        squared = dx[:, None, None] + dy[None, :, None] + dz[None, None, :]
        factor = float(weight[i]) * math.pi**-1.5 * w**-3
        gaussian = np.multiply.outer(
            np.multiply.outer(factor * np.exp(-dx / w**2), np.exp(-dy / w**2)), np.exp(-dz / w**2)
        )
        full[x0:x1, y0:y1, z0:z1] += np.where(squared <= limit**2, gaussian, 0.0)

    # The mean about the axis depends on (r, z) alone: summed once per distinct column radius.
    columns = np.hypot(x[:, None], x[None, :]).ravel()
    radii, column_radius = np.unique(columns, return_inverse=True)
    source_r = np.hypot(positions[:, 0], positions[:, 1])
    plane = np.zeros((len(radii), shape[2]))
    for i in range(len(weight)):
        w, r_i, z_i, limit = (
            float(width[i]),
            float(source_r[i]),
            float(positions[i, 2]),
            float(reach[i]),
        )
        r0, r1 = np.searchsorted(radii, [r_i - limit, r_i + limit], side="left")
        z0 = max(0, math.floor((z_i - limit - origin[2]) / spacing_nm))
        z1 = min(shape[2], math.ceil((z_i + limit - origin[2]) / spacing_nm) + 1)
        r_near, z_near = radii[r0:r1], z[z0:z1]
        if r_near.size == 0 or z_near.size == 0:
            continue
        dr, dz = (r_near - r_i) ** 2, (z_near - z_i) ** 2
        # volume_density, its radial and axial factors apart.
        radial = (
            float(weight[i])
            * math.pi**-1.5
            * w**-3
            * np.exp(-dr / w**2)
            * i0e(2.0 * r_near * r_i / w**2)
        )
        values = np.multiply.outer(radial, np.exp(-dz / w**2))
        plane[r0:r1, z0:z1] += np.where(dr[:, None] + dz[None, :] <= limit**2, values, 0.0)
    revolved = plane[column_radius].reshape(shape)
    return ChargeVolumes(
        origin_nm=origin,
        spacing_nm=spacing_nm,
        smoothing_nm=smoothing_nm,
        full=full.reshape(shape),
        revolved=revolved,
        atoms=(positions, width, weight),
    )


@dataclass(frozen=True)
class StoredGrid:
    """One stored stage-7 lattice: axes in m, ``values[z, r]`` as stored, and what they are."""

    r_m: np.ndarray
    z_m: np.ndarray
    values: np.ndarray
    quantity: str
    unit: str


def charge_grids(artefact: Artefact) -> dict[str, StoredGrid]:
    """Return the stored charge lattice and solid-fraction grid, each with its quantity."""
    found = {}
    lattice = stored_lattice(artefact)
    if lattice is not None:
        grid = lattice.grid
        found["charge"] = StoredGrid(
            grid.r_nm * _NM, grid.z_nm * _NM, grid.values, lattice.quantity, lattice.units
        )
    path = _payload(artefact, EPS_R_PAYLOAD)
    if path is not None:
        # The ``eps_r`` payload holds the solid fraction chi, not a permittivity
        # (charge/dielectric.py SOLID_FRACTION).
        grid = read_grid(path, format="npz")
        found["solid_fraction"] = StoredGrid(
            grid.r_nm * _NM, grid.z_nm * _NM, grid.values, "solid fraction χ", "1"
        )
    return found


# --- stage 8 ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class CorrectionCurves:
    """One correction against the declared driver and against the wall distance.

    Parameters
    ----------
    driver
        ``"average"`` or ``"ionic_strength"``: which quantity ``driver_M`` is.
    driver_M
        Driver values in mol/L; the factor is evaluated far from the wall.
    validity_M
        The fit's range in mol/L, which the figure shades.
    distance_m
        Distances to the nearest pore boundary, from 0.
    at_driver_M
        The driver value the distance curve is drawn at.
    wall_factor
        The wall part alone, f^w(d), at ``distance_m``: 1 where the wall part is off.
    """

    name: str
    model: str
    driver: str
    driver_M: np.ndarray
    factor_vs_driver: np.ndarray
    validity_M: tuple[float, float]
    distance_m: np.ndarray
    factor_vs_distance: np.ndarray
    at_driver_M: float
    wall_factor: np.ndarray

    @property
    def driver_label(self) -> str:
        """The x-axis name: ⟨c⟩ or I, from the declared driver."""
        return (
            "ionic strength I" if self.driver == "ionic_strength" else "average concentration ⟨c⟩"
        )


FAR_FROM_WALL_NM = 50.0
CURVE_POINTS = 120
DISTANCE_RANGE_NM = 3.0


def correction_curves(
    corrections: Mapping[str, CorrectionModel],
    *,
    driver: str,
    concentration_M: float,
    validity_M: tuple[float, float],
    walls: Mapping[str, CorrectionModel] | None = None,
) -> list[CorrectionCurves]:
    """Return every non-trivial correction's curves, evaluated by the model itself.

    Parameters
    ----------
    walls
        Each correction built with its concentration part off, whose factor is the wall part
        alone; without them each wall factor is 1.
    """
    import numpy as np

    curves = []
    for name, model in corrections.items():
        if model.name == "none":
            continue
        low, high = getattr(model, "validity_M", validity_M)
        # Past the fitted range the model clamps its driver, and the curve shows it going flat.
        # Even steps in the square root of the driver, as the corrections go with it.
        x = 1.25 * high * np.linspace(0.0, 1.0, CURVE_POINTS) ** 2
        d_nm = np.linspace(0.0, DISTANCE_RANGE_NM, CURVE_POINTS)
        curves.append(
            CorrectionCurves(
                name=name,
                model=model.name,
                driver=driver,
                driver_M=x,
                factor_vs_driver=np.asarray(model.evaluate(x, np.full_like(x, FAR_FROM_WALL_NM))),
                validity_M=(low, high),
                distance_m=d_nm * _NM,
                factor_vs_distance=np.asarray(
                    model.evaluate(np.full_like(d_nm, concentration_M), d_nm)
                ),
                at_driver_M=concentration_M,
                wall_factor=np.broadcast_to(
                    np.asarray(
                        1.0 if walls is None else walls[name].evaluate(concentration_M, d_nm),
                        dtype=np.float64,
                    ),
                    d_nm.shape,
                ).copy(),
            )
        )
    return curves


def case_correction_curves(resolved: ResolvedCase) -> list[CorrectionCurves]:
    """Return a resolved case's correction curves, drawn at the driver its bulk forms."""
    return case_curves(resolved.electrolyte, resolved.concentration_M)


def case_curves(electrolyte: Electrolyte, concentration_M: float) -> list[CorrectionCurves]:
    """Return an electrolyte's correction curves, drawn at the driver a bulk salt forms."""
    # Every species sits at the concentration in the bulk; the driver is formed from them as
    # the solve forms it: <c> = (1/n) sum c_i, or I, clamped to the fitted range.
    bulk_SI = concentration_M / MOLAR_PER_SI
    driver_M = float(electrolyte.average_concentration([bulk_SI] * len(electrolyte.species)))
    return correction_curves(
        electrolyte.corrections,
        driver=electrolyte.driver,
        concentration_M=driver_M,
        validity_M=electrolyte.validity_M,
        walls=_wall_parts(electrolyte),
    )


def _wall_parts(electrolyte: Electrolyte) -> dict[str, CorrectionModel]:
    # PHY-10 writes X = X0 f^c f^w, so the wall part reads no concentration: each correction
    # built with its concentration part off is its wall factor alone.
    switches = electrolyte.switches
    walls: dict[str, CorrectionModel] = {
        kind: dataclasses.replace(getattr(switches, kind), concentration=False).build(kind)
        for kind in ("viscosity", "density", "permittivity")
    }
    for ion in electrolyte.species:
        for kind in ("diffusivity", "mobility"):
            choice = dataclasses.replace(getattr(switches, kind), concentration=False)
            walls[f"{kind}:{ion.name}"] = choice.build(kind, ion.name)
    return walls


def muted_curves(
    electrolyte: Electrolyte, properties: Iterable[str], concentration_M: float
) -> list[CorrectionCurves]:
    """Return the parameter set's own curves of the named properties, as if each were applied.

    The workbench draws them faded where a correction is not applied, so a chart is never blank.
    """
    named = set(properties)
    applied = electrolyte.with_switches(CorrectionSwitches.for_model(electrolyte.parameter_file))
    return [
        curve
        for curve in case_curves(applied, concentration_M)
        if curve.name.partition(":")[0] in named
    ]


# --- stage 10 --------------------------------------------------------------------------------


@dataclass(frozen=True)
class NewtonRung:
    """One continuation rung's Newton steps.

    Parameters
    ----------
    forced
        Whether each step was forced; None where a step does not say.
    reporting
        Whether the rung's model takes a Newton callback; None where the history predates it.
    tolerance
        The rung's relative tolerance; None where the history predates it.
    """

    name: str
    iteration: np.ndarray
    residual: np.ndarray
    update: np.ndarray
    damping: np.ndarray
    stage: int = 0
    trials: np.ndarray | None = None
    forced: np.ndarray | None = None
    reporting: bool | None = None
    tolerance: float | None = None


def newton_history(artefact: Artefact) -> list[NewtonRung] | None:
    """Return the recorded rungs; None for a solve cached before the history was written."""
    path = _payload(artefact, NEWTON_HISTORY_KEY)
    if path is None:
        return None
    return read_newton_history(path)


def read_newton_history(path: Path) -> list[NewtonRung]:
    """Return the rungs of a solve's ``newton_history.json``."""
    import numpy as np

    record = cast("dict[str, Any]", decode_floats(json.loads(path.read_text(encoding="utf-8"))))
    rungs = []
    for rung in record["rungs"]:
        steps = rung["steps"]
        reporting = rung.get("reporting")
        tolerance = rung.get("tolerance")
        rungs.append(
            NewtonRung(
                name=rung["name"],
                iteration=np.array([s["iteration"] for s in steps], dtype=np.int64),
                residual=np.array([s["residual"] for s in steps], dtype=np.float64),
                update=np.array([s["update"] for s in steps], dtype=np.float64),
                damping=np.array([s["damping"] for s in steps], dtype=np.float64),
                stage=int(rung.get("stage", 0)),
                trials=np.array([s.get("trials", 1) for s in steps], dtype=np.int64),
                # A step that does not say whether it was forced cannot be credited to the
                # update test (NUM-16), so the rung keeps no forced record at all.
                forced=(
                    np.array([bool(s["forced"]) for s in steps], dtype=bool)
                    if all("forced" in s for s in steps)
                    else None
                ),
                reporting=None if reporting is None else bool(reporting),
                tolerance=None if tolerance is None else float(tolerance),
            )
        )
    return rungs


QOI_UNITS: dict[str, str | None] = {suffix: unit.kind for suffix, unit in UNITS.items()}
"""Every key suffix and the :data:`DISPLAY` quantity that shows it; ``None`` shows it as written."""


def _qoi_value(value: object, per: float) -> str | None:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int | float):
        return f"{value * per:.4g}"
    if isinstance(value, list) and value and all(isinstance(item, int | float) for item in value):
        return " to ".join(f"{item * per:.4g}" for item in value)
    return None


def _split_unit(key: str) -> tuple[str, Unit | None]:
    unit = unit_of(key)
    stem = key if unit is None else key.removesuffix(unit.suffix)
    return stem.replace("_", " "), unit


def qoi_rows(summary: Mapping[str, Any]) -> list[dict[str, str]]:
    """Return the quantities of interest as rows of ``quantity``, ``value`` and ``unit``.

    A key's suffix (:data:`QOI_UNITS`) sets the display unit; a mapping gives one row per
    entry, each entry taking its own suffix or, without one, its mapping's.
    """
    rows: list[dict[str, str]] = []

    def visit(label: str, unit: Unit | None, value: object) -> None:
        if isinstance(value, Mapping):
            for key, inner in value.items():
                name, own = _split_unit(str(key))
                visit(f"{label} ({name})" if label else name, own or unit, inner)
            return
        symbol, per = shown(unit) if unit is not None else ("", 1.0)
        text = _qoi_value(value, per)
        if text is not None:
            rows.append({"quantity": label, "value": text, "unit": symbol})

    visit("", None, summary)
    return rows


LUMEN_NM = (5.0, 10.0)
"""The ``(r, |z|)`` window of a close-up of the pore, in nm, where the mesh names no pore wall."""

_MOLAR_SUFFIX = "_mol_m3"

LUMEN_RADII = 2.5
LUMEN_VESTIBULE_RADII = 2.0


def lumen_window_nm(wall_extent_nm: tuple[float, float] | None) -> tuple[float, float]:
    """Return the ``(r, |z|)`` close-up of a pore from its lumen's largest ``r`` and wall's ``|z|``.

    The window reaches 2.5 lumen radii out and two lumen radii past the wall's ends, in nm;
    :data:`LUMEN_NM` where there is no wall.
    """
    if wall_extent_nm is None:
        return LUMEN_NM
    radius, half_length = wall_extent_nm
    return LUMEN_RADII * radius, half_length + LUMEN_VESTIBULE_RADII * radius


CUTLINE_POINTS = 400


def field_menu(fields: SolutionFields, *, radial: bool = True) -> dict[str, str]:
    """Return the fields the solve holds, by label, in the panels' quantity names.

    A model without flow offers neither velocity nor pressure.
    """
    held = {*fields.whole[2], *fields.fluid[2]}
    menu = {"potential φ": "potential"} if "phi_V" in held else {}
    concentrations = sorted(key for key in held if key.endswith(_MOLAR_SUFFIX))
    menu.update(
        {f"{key.removesuffix(_MOLAR_SUFFIX)} against the bulk": key for key in concentrations}
    )
    if "u_m_s" in held:
        menu["axial velocity u_z"] = "u_z"
        if radial:
            menu["radial velocity u_r"] = "u_r"
    if "p_Pa" in held:
        menu["pressure p"] = "p_Pa"
    return menu


def fluid_outline_nm(fields: SolutionFields) -> np.ndarray:
    """Return the fluid's boundary off the axis as segments, rows ``(r0, z0, r1, z1)`` in nm.

    An edge of the fluid's cells that only one cell holds bounds the fluid: the pore's wall, the
    membrane's faces and the box. The axis is a boundary of the mesh, not of the fluid.
    """
    import numpy as np

    points_m, cells, _ = fields.fluid
    points_nm = np.asarray(points_m, dtype=np.float64)[:, :2] * 1e9
    corners = np.asarray(cells, dtype=np.int64)[:, :3]
    edges = np.sort(
        np.concatenate([corners[:, [0, 1]], corners[:, [1, 2]], corners[:, [2, 0]]]), axis=1
    )
    unique, counts = np.unique(edges, axis=0, return_counts=True)
    bounding = unique[counts == 1]
    ends = points_nm[bounding]
    # Each end on the axis to a thousandth of the smallest edge: the axis is not drawn.
    tolerance = 1e-3 * float(np.min(np.linalg.norm(ends[:, 1] - ends[:, 0], axis=1)))
    on_axis = (np.abs(ends[:, 0, 0]) <= tolerance) & (np.abs(ends[:, 1, 0]) <= tolerance)
    segments: np.ndarray = ends[~on_axis].reshape(-1, 4)
    return segments


ARROWS_ACROSS = 24
"""The arrows a map draws along its window's shorter side."""


@dataclass(frozen=True)
class Arrows:
    """A vector field read at the centres of square cells over a window.

    Parameters
    ----------
    r_nm, z_nm
        Each arrow's point.
    v_r, v_z
        The vector's two components there, in SI.
    """

    r_nm: np.ndarray
    z_nm: np.ndarray
    v_r: np.ndarray
    v_z: np.ndarray


def field_arrows(
    fields: SolutionFields,
    vector: str,
    window_nm: tuple[float, float, float, float],
    across: int = ARROWS_ACROSS,
) -> Arrows:
    """Return a vector field at the centres of square cells over ``(r0, r1, z0, z1)`` in nm.

    ``across`` cells span the window's shorter side, and the grid is centred on the longer one.
    Each component is the located read of the field at the point; a point where either reads
    NaN, outside the set the field is solved on, gives no arrow.
    """
    import numpy as np

    r0, r1, z0, z1 = window_nm
    side = min(r1 - r0, z1 - z0) / across
    counts = [max(1, int(np.floor(span / side + 1e-9))) for span in (r1 - r0, z1 - z0)]
    centres = [
        low + 0.5 * (span - count * side) + side * (np.arange(count) + 0.5)
        for low, span, count in ((r0, r1 - r0, counts[0]), (z0, z1 - z0, counts[1]))
    ]
    r_nm, z_nm = (grid.ravel() for grid in np.meshgrid(*centres, indexing="xy"))
    located = fields.locate(r_nm, z_nm)
    v_r, v_z = located.read(vector, 0), located.read(vector, 1)
    kept = np.isfinite(v_r) & np.isfinite(v_z)
    return Arrows(r_nm[kept], z_nm[kept], v_r[kept], v_z[kept])


def field_streamlines(
    fields: SolutionFields, vector: str, window_nm: tuple[float, float, float, float]
) -> Streamlines:
    """Return a vector field's streamlines over ``(r0, r1, z0, z1)`` in nm, as a map draws them.

    The field is read where each step lands by the located read, NaN outside the set it is
    solved on, where a line stops; each step is within a ten-thousandth of the window's shorter
    side.
    """

    def direction(r_nm: np.ndarray, z_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        located = fields.locate(r_nm, z_nm)
        return located.read(vector, 0), located.read(vector, 1)

    return trace(direction, window_nm)


@dataclass(frozen=True)
class RevolvedSurface:
    """Triangles in 3D, in nm, with a value at each point or none."""

    points: np.ndarray
    triangles: np.ndarray
    values: np.ndarray | None


@dataclass(frozen=True)
class Revolved:
    """A map revolved about the axis: its two cut faces, and the fluid's boundary swept between.

    Parameters
    ----------
    faces
        The map's nodes at 0° and at the sweep's end, with its triangles and values.
    shell
        The outline swept through the angle in bands, with no value.
    """

    faces: RevolvedSurface
    shell: RevolvedSurface


def revolved(
    points_nm: np.ndarray,
    triangles: np.ndarray,
    values: np.ndarray,
    outline_nm: np.ndarray,
    sweep_deg: float = 270.0,
    steps: int = 48,
) -> Revolved:
    """Return a map, ``(r, z)`` nodes in nm with its triangles, revolved about the axis.

    A point ``(r, z)`` at the angle θ is ``(r cos θ, r sin θ, z)``. The faces hold the map at 0°
    and at ``sweep_deg``; the shell sweeps each outline segment, a row ``(r0, z0, r1, z1)``,
    through ``sweep_deg`` in ``steps`` bands of two triangles each.
    """
    import numpy as np

    points = np.asarray(points_nm, dtype=np.float64)[:, :2]
    cells = np.asarray(triangles, dtype=np.int64)
    angle = np.deg2rad(sweep_deg)

    def turned(r: np.ndarray, z: np.ndarray, theta: np.ndarray) -> np.ndarray:
        r, z, theta = np.broadcast_arrays(r, z, theta)
        return np.stack([r * np.cos(theta), r * np.sin(theta), z], axis=-1)

    count = len(points)
    faces = RevolvedSurface(
        np.concatenate(
            [
                turned(points[:, 0], points[:, 1], np.zeros(count)),
                turned(points[:, 0], points[:, 1], np.full(count, angle)),
            ]
        ),
        np.concatenate([cells, cells + count]),
        np.concatenate([np.asarray(values, dtype=np.float64)] * 2),
    )
    segments = np.asarray(outline_nm, dtype=np.float64).reshape(-1, 4)
    ends = segments.reshape(-1, 2, 2)  # (segment, end, (r, z))
    thetas = angle * np.arange(steps + 1) / steps
    # (segment, step, end, xyz): each index is ((segment * (steps + 1)) + step) * 2 + end.
    rings = turned(ends[:, None, :, 0], ends[:, None, :, 1], thetas[None, :, None])
    index = np.arange(len(ends) * (steps + 1) * 2).reshape(len(ends), steps + 1, 2)
    a, b = index[:, :-1, 0], index[:, :-1, 1]
    c, d = index[:, 1:, 1], index[:, 1:, 0]
    bands = np.concatenate(
        [np.stack([a, b, c], axis=-1).reshape(-1, 3), np.stack([a, c, d], axis=-1).reshape(-1, 3)]
    )
    shell = RevolvedSurface(rings.reshape(-1, 3), bands, None)
    return Revolved(faces, shell)


def cell_materials(points_nm: np.ndarray, cells: np.ndarray, mesh: MeshElements) -> np.ndarray:
    """Return each cell's material, an index into ``mesh.materials``.

    A cell's corners, its first three nodes, are the vertices of one of the mesh's elements: the
    cell takes the material of the element whose centroid is nearest its own.
    """
    import numpy as np
    from scipy.spatial import KDTree

    points = np.asarray(points_nm, dtype=np.float64)[:, :2]
    centres = points[np.asarray(cells, dtype=np.int64)[:, :3]].mean(axis=1)
    vertices = np.asarray(mesh.vertices_m, dtype=np.float64)[:, :2] / _NM
    elements = vertices[np.asarray(mesh.triangles, dtype=np.int64)].mean(axis=1)
    _, nearest = KDTree(elements).query(centres)
    found: np.ndarray = np.asarray(mesh.material, dtype=np.int64)[nearest]
    return found


def fields_lumen_nm(fields: SolutionFields) -> tuple[float, float]:
    """Return the ``(r, |z|)`` close-up of the pore that solved ``fields``, in nm."""
    return lumen_window_nm(fields.wall_extent_nm)


def sampled(
    fields: SolutionFields, quantity: str, r_nm: np.ndarray, z_nm: np.ndarray
) -> np.ndarray:
    """Return one field at the points ``(r_nm, z_nm)``, NaN outside the field's domain."""
    return field_at(fields, quantity, r_nm, z_nm)


def axial_cutline(
    fields: SolutionFields, quantity: str, *, r_nm: float = 0.0, z_nm: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(z_nm, values)`` along the line ``r = r_nm``, NaN outside the field's domain.

    ``z_nm`` defaults to :data:`CUTLINE_POINTS` points over the field's axial extent.
    """
    import numpy as np

    if z_nm is None:
        points = field_values(fields, quantity)[0]
        z_nm = np.linspace(points[:, 1].min() / _NM, points[:, 1].max() / _NM, CUTLINE_POINTS)
    z = np.asarray(z_nm, dtype=np.float64)
    return z, sampled(fields, quantity, np.full_like(z, r_nm), z)


def axial_cuts(
    runs: Sequence[SolutionFields],
    quantity: str,
    *,
    r_nm: float,
    window_nm: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, tuple[np.ndarray, ...]]:
    """Return ``(z_nm, values)`` along ``r = r_nm`` for several runs, a row of values per run.

    The :data:`CUTLINE_POINTS` samples span the z every run's whole domain and the window,
    ``(r0, r1, z0, z1)`` in nm, share; a point outside a run's domain is NaN.
    """
    import numpy as np

    lows, highs = [], []
    for fields in runs:
        z_of = np.asarray(fields.whole[0], dtype=np.float64)[:, 1] * 1e9
        lows.append(float(z_of.min()))
        highs.append(float(z_of.max()))
    if window_nm is not None:
        lows.append(window_nm[2])
        highs.append(window_nm[3])
    z_nm = np.linspace(max(lows), min(highs), CUTLINE_POINTS)
    return z_nm, tuple(axial_cutline(fields, quantity, r_nm=r_nm, z_nm=z_nm)[1] for fields in runs)


def radial_cutline(
    fields: SolutionFields, quantity: str, *, z_nm: float = 0.0, r_nm: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(r_nm, values)`` along the line ``z = z_nm``, NaN outside the field's domain.

    ``r_nm`` defaults to :data:`CUTLINE_POINTS` points from the axis to the field's outer edge.
    """
    import numpy as np

    if r_nm is None:
        points = field_values(fields, quantity)[0]
        r_nm = np.linspace(0.0, points[:, 0].max() / _NM, CUTLINE_POINTS)
    r = np.asarray(r_nm, dtype=np.float64)
    return r, sampled(fields, quantity, r, np.full_like(r, z_nm))


def segment_cutline(
    fields: SolutionFields,
    quantity: str,
    ends_nm: tuple[tuple[float, float], tuple[float, float]],
    points: int = CUTLINE_POINTS,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return ``(s_nm, r_nm, z_nm, values)`` along the segment between two ``(r, z)`` ends in nm.

    ``s_nm`` is each sample's distance from the first end; a sample outside the field's domain
    is NaN.
    """
    import numpy as np

    (r0, z0), (r1, z1) = ends_nm
    length = math.hypot(r1 - r0, z1 - z0)
    s = np.linspace(0.0, length, points)
    share = s / length if length > 0.0 else np.zeros_like(s)
    r = r0 + share * (r1 - r0)
    z = z0 + share * (z1 - z0)
    return s, r, z, sampled(fields, quantity, r, z)


def cut_samples(
    runs: Sequence[SolutionFields],
    quantity: str,
    cut: Cut,
    window_nm: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, tuple[np.ndarray, ...]]:
    """Return ``(along_nm, values)`` along a cut for several runs, a row of SI values per run.

    A cut along ``r`` is sampled along z over the z every run's domain and the window share; one
    along ``z`` along r from the axis to the widest run's edge; one between two points along its
    distance from the first end. A sample outside a run's domain is NaN.
    """
    import numpy as np

    if cut.axis == "points":
        if cut.ends_nm is None:  # pragma: no cover - the results file refuses it
            raise InvalidValueError(f"The cut {cut.id} names no ends.")
        found = [segment_cutline(fields, quantity, cut.ends_nm) for fields in runs]
        along = found[0][0] if found else np.zeros(0)
        return along, tuple(each[3] for each in found)
    at = 0.0 if cut.at_nm is None else cut.at_nm
    if cut.axis == "r":
        return axial_cuts(runs, quantity, r_nm=at, window_nm=window_nm)
    edge = max(float(np.max(field_values(fields, quantity)[0][:, 0])) for fields in runs)
    along = np.linspace(0.0, edge / _NM, CUTLINE_POINTS)
    return along, tuple(radial_cutline(fields, quantity, z_nm=at, r_nm=along)[1] for fields in runs)


SECTION_SAMPLES = 200
"""How many sections a section plot reads, evenly over a field's axial extent."""


_SAMPLED_SUM_UNITS = ("A/m²", "m/s")
# A current density's and a velocity's integral over a section is a sum of the sampled field,
# not the current or the flow (NUM-23; RUL-7.05-5).


def section_words(quantity: str, measure: str) -> str:
    """Return what a section plot's axis says after its quantity's name, as ``, average over it``.

    An average is over the section's area; an integral of a current density or a velocity is a
    sum of the sampled field over the section, which is not the run's current or flow.
    """
    if measure == "average":
        return ", section average"
    if field_unit(quantity) in _SAMPLED_SUM_UNITS:
        return ", section sum of samples"
    return ", section integral"


def section_heights_nm(
    fields: SolutionFields, quantity: str, count: int = SECTION_SAMPLES
) -> np.ndarray:
    """Return ``count`` heights at the middles of even steps over a field's axial extent, in nm."""
    import numpy as np

    z_nm = field_values(fields, quantity)[0][:, 1] / _NM
    low, high = float(z_nm.min()), float(z_nm.max())
    return low + (np.arange(count) + 0.5) * (high - low) / count


def pore_window(*fields: SolutionFields) -> Window:
    """Return the close-up of the pore that holds each run's: ``(0, r, -z, z)`` in nm."""
    windows = [fields_lumen_nm(one) for one in fields]
    r_nm = max(r for r, _ in windows)
    z_nm = max(z for _, z in windows)
    return (0.0, r_nm, -z_nm, z_nm)


DIFFERENCE_CELLS = 750_000
"""The most cells a difference of two runs is sampled on."""

_COARSER = 1.02
"""The step by which :func:`difference_grid` coarsens its cells until they fit."""


@dataclass(frozen=True)
class DifferenceGrid:
    """The cells a difference of two runs is sampled on, small over the close-up of the pore.

    Parameters
    ----------
    r_edges_nm, z_edges_nm
        The cells' edges along each axis, one more than the cells. The cells between two edges
        along one axis have one width; a cell's area is the product of its two widths.
    r_parts, z_parts
        The cells along each axis in each of its parts, whose cells have one size: beyond, within
        and beyond the close-up, without a part that holds none.
    """

    r_edges_nm: np.ndarray
    z_edges_nm: np.ndarray
    r_parts: tuple[int, ...]
    z_parts: tuple[int, ...]

    @property
    def box_nm(self) -> Window:
        """The box the cells fill, ``(r, r, z, z)`` in nm."""
        r, z = self.r_edges_nm, self.z_edges_nm
        return float(r[0]), float(r[-1]), float(z[0]), float(z[-1])

    def sample(
        self, first: SolutionFields, second: SolutionFields, quantity: str
    ) -> FieldDifference:
        """Read two runs at the cells' centres; return each and their difference.

        Its ``r_nm`` and ``z_nm`` are the centres along each axis.
        """
        import numpy as np

        r, z = (0.5 * (edges[:-1] + edges[1:]) for edges in (self.r_edges_nm, self.z_edges_nm))
        # Each block of equal cells is located by itself. Over the whole box at once, the points of
        # the close-up fall in a few buckets, and each is tested against thousands of triangles.
        blocks = [
            [
                field_difference_at(first, second, quantity, *np.meshgrid(at_r, at_z))
                for at_r in np.split(r, np.cumsum(self.r_parts)[:-1])
            ]
            for at_z in np.split(z, np.cumsum(self.z_parts)[:-1])
        ]
        return dataclasses.replace(
            blocks[0][0],
            r_nm=r,
            z_nm=z,
            first=np.block([[each.first for each in row] for row in blocks]),
            second=np.block([[each.second for each in row] for row in blocks]),
            difference=np.block([[each.difference for each in row] for row in blocks]),
        )


def _pieces(
    ends: tuple[float, float], close: tuple[float, float], fine: float, coarse: float
) -> list[tuple[float, float, int]]:
    """Return an axis's parts, each ``(from, to, cells)``: beyond, within and beyond ``close``."""
    low, high = ends
    # A part beyond the close-up narrower than one of its cells is taken into it.
    start = low if close[0] - low < fine else min(close[0], high)
    stop = high if high - close[1] < fine else max(close[1], low)
    parts = ((low, start, coarse), (start, stop, fine), (stop, high, coarse))
    return [(a, b, math.ceil((b - a) / step)) for a, b, step in parts if b > a]


def _edges_along(pieces: Sequence[tuple[float, float, int]]) -> np.ndarray:
    import numpy as np

    parts = [np.linspace(a, b, count + 1)[:-1] for a, b, count in pieces]
    return np.append(np.concatenate(parts), pieces[-1][1])


def difference_grid(first: SolutionFields, second: SolutionFields, cells: int) -> DifferenceGrid:
    """Return the cells that a difference of two runs samples: ``cells`` of them in the close-up.

    They fill the box that both fluids span, in r and in z. Those beyond the close-up are as
    small as :data:`DIFFERENCE_CELLS` in all allows, and no smaller than the close-up's.

    Raises
    ------
    InvalidValueError
        The two fluids share no box, or ``cells`` is under one.
    """
    box, window = fluid_box_nm(first, second), pore_window(first, second)
    if not (box[1] > box[0] and box[3] > box[2]):
        raise InvalidValueError("The fluids of the two runs share no part of the (r, z) plane.")
    if cells < 1:
        raise InvalidValueError(f"A grid needs at least one cell. It has {cells}.")
    fine = math.sqrt((window[1] - window[0]) * (window[3] - window[2]) / cells)
    coarse, longest = fine, max(box[1] - box[0], box[3] - box[2])
    while True:
        along_r = _pieces((box[0], box[1]), (window[0], window[1]), fine, coarse)
        along_z = _pieces((box[2], box[3]), (window[2], window[3]), fine, coarse)
        if math.prod(sum(part[2] for part in each) for each in (along_r, along_z)) <= (
            DIFFERENCE_CELLS
        ):
            return DifferenceGrid(
                _edges_along(along_r),
                _edges_along(along_z),
                tuple(part[2] for part in along_r),
                tuple(part[2] for part in along_z),
            )
        coarse *= _COARSER
        if coarse > longest:
            fine *= _COARSER


def in_window(values: np.ndarray, r_nm: np.ndarray, z_nm: np.ndarray, window: Window) -> np.ndarray:
    """Return the values ``values[iz, ir]`` of the cells whose centres lie in ``window``."""
    r = (r_nm >= window[0]) & (r_nm <= window[1])
    z = (z_nm >= window[2]) & (z_nm <= window[3])
    found: np.ndarray = values[z][:, r]
    return found


# --- sweep -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class SweepCurves:
    """A sweep's scalar quantities against its swept axis, ordered by the axis value.

    Parameters
    ----------
    group
        Per point, the values of the sweep's other axes; one curve is drawn per group.
    index
        Per point, its index in the sweep's plan.
    """

    axis: str
    x: np.ndarray
    ok: np.ndarray
    quantities: dict[str, np.ndarray]
    group: tuple[str, ...] = ()
    index: tuple[int, ...] = ()


def _scalars(quantities: Mapping[str, Any]) -> dict[str, float]:
    return {
        key: float(value)
        for key, value in quantities.items()
        if isinstance(value, int | float) and not isinstance(value, bool)
    }


def _axis_value(row: Mapping[str, Any], axis: str) -> float:
    value = row["assignments"].get(axis, row["index"])
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(row["index"])


def sweep_curves(rows: Sequence[Mapping[str, Any]]) -> SweepCurves | None:
    """Return the curves of a sweep's rows, a point that is not ``ok`` kept and flagged."""
    import numpy as np

    if not rows:
        return None
    paths = sorted({path for row in rows for path in row["assignments"]})
    varying = [p for p in paths if len({str(row["assignments"].get(p)) for row in rows}) > 1]
    axis = varying[0] if varying else (paths[0] if paths else "index")
    # Another axis takes several values at one x; a path moved with the axis takes one.
    at_x: dict[str, dict[str, set[str]]] = {p: {} for p in varying[1:]}
    for row in rows:
        x_value = str(row["assignments"].get(axis))
        for p, seen in at_x.items():
            seen.setdefault(x_value, set()).add(str(row["assignments"].get(p)))
    others = [p for p, seen in at_x.items() if any(len(v) > 1 for v in seen.values())]

    def group_of(row: Mapping[str, Any]) -> str:
        return ", ".join(f"{p.rsplit('.', 1)[-1]}={row['assignments'].get(p)}" for p in others)

    ordered = sorted(rows, key=lambda row: (group_of(row), _axis_value(row, axis)))
    names = sorted({k for row in ordered for k in _scalars(row.get("quantities") or {})})
    series = {
        name: np.array(
            [_scalars(row.get("quantities") or {}).get(name, np.nan) for row in ordered],
            dtype=np.float64,
        )
        for name in names
    }
    return SweepCurves(
        axis=axis,
        x=np.array([_axis_value(row, axis) for row in ordered], dtype=np.float64),
        ok=np.array([row["status"] == "ok" for row in ordered], dtype=bool),
        quantities=series,
        group=tuple(group_of(row) for row in ordered),
        index=tuple(int(row["index"]) for row in ordered),
    )


def cis_referenced_bias_V(curves: SweepCurves) -> np.ndarray:
    """Return each point's bias as the current is reported against it, ``φ_trans - φ_cis``.

    A point that recorded no bias, as a failed one, takes its assigned bias, flipped where the
    recorded ones are the assigned ones' negatives (``ground: trans``). Where no point at a
    non-zero bias recorded one, the side of the ground is unknown and such a point is NaN.
    """
    import numpy as np

    recorded = curves.quantities.get("bias_V")
    if recorded is None:
        return curves.x
    both = np.isfinite(recorded) & (curves.x != 0.0)
    if not both.any():
        return np.where(np.isfinite(recorded), recorded, np.where(curves.x == 0.0, 0.0, np.nan))
    flipped = bool(np.median(recorded[both] / curves.x[both]) < 0.0)
    assigned = -curves.x if flipped else curves.x
    return np.where(np.isfinite(recorded), recorded, assigned)


@dataclass(frozen=True)
class SweepLine:
    """One line of a sweep's curves: its points, in the axis's order, and where they stand.

    Parameters
    ----------
    group
        The values of the sweep's other axes the line holds, as :attr:`SweepCurves.group`.
    points
        The line's points, as indices into the curves' arrays.
    x
        Each point's place in SI: over the bias, the bias its current is reported against.
    """

    group: str
    points: np.ndarray
    x: np.ndarray


def sweep_lines(curves: SweepCurves, *, ok_only: bool) -> tuple[SweepLine, ...]:
    """Return a line per value of a sweep's other axes, a point at no finite place left out.

    With ``ok_only``, a point that did not end ``ok`` is left out too. Over the bias, a point
    stands at :func:`cis_referenced_bias_V`, so a point and a run of one physical bias share
    their place.
    """
    import numpy as np

    x = cis_referenced_bias_V(curves) if curves.axis == _BIAS else curves.x
    groups = np.asarray(curves.group, dtype=object)
    found = []
    for group in dict.fromkeys(curves.group):
        kept = (groups == group) & np.isfinite(x)
        if ok_only:
            kept &= curves.ok
        points = np.flatnonzero(kept)
        if len(points):
            found.append(SweepLine(group, points, x[points]))
    return tuple(found)


def sweep_rows(artefact: Artefact) -> list[Mapping[str, Any]] | None:
    """Return the dataset rows of a sweep artefact, or None for another schema."""
    if artefact.schema != SWEEP_SCHEMA:
        return None
    rows = artefact.summary.get("rows")
    return list(rows) if isinstance(rows, list) else None
