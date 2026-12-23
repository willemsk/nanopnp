"""An idealised cylindrical pore: its faces, edge names and stage-5 region record (FR-09)."""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nanopnp.core.errors import RuledValueError, worded
from nanopnp.core.hashing import Canonicalisable
from nanopnp.geometry.defaults import DEFAULT_PORE_RADIUS_NM
from nanopnp.geometry.gate import RegionGateError, at_point
from nanopnp.geometry.outlines import RegionOutlines
from nanopnp.geometry.shapes import (
    MOUTH,
    PORE_SHAPES,
    drawn_region,
    edge_faces,
    edge_lines,
    face_loop,
    name_by_faces,
    numbers_of,
    outline_region,
    reservoir_faces,
    wall_of,
)
from nanopnp.geometry.tolerance import ARC_RTOL, TOL_NM
from nanopnp.io.artefact import REGION_SCHEMA
from nanopnp.io.case import FiniteNumber, Pore

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Shape

__all__ = [
    "CYLINDER_REVISION",
    "DRAWN_AREA_RTOL",
    "MOUTH",
    "CylinderPore",
    "IdealisedRegionRecord",
]

CYLINDER_REVISION = 1
"""Keys every cylinder's stored region; a change to its faces or edge names raises it."""

DRAWN_AREA_RTOL = 1e-9
"""How far a drawing's face areas may move from its record's before it is refused."""


@dataclass(frozen=True)
class CylinderPore:
    """A cylindrical pore through a membrane, with a reservoir on each side.

    The lumen is the domain ``electrolyte`` and the reservoirs are ``cis`` and ``trans``. It
    names its edges and sizes none of them; the mesher sizes the ``wall`` edges.
    """

    pore_radius_nm: float = DEFAULT_PORE_RADIUS_NM
    membrane_thickness_nm: float = 13.0
    reservoir_radius_nm: float = 50.0

    @property
    def half_thickness_nm(self) -> float:
        """Half the membrane thickness, in nm."""
        return 0.5 * self.membrane_thickness_nm

    def faces(self) -> tuple[Shape, Shape, Shape, Shape]:
        """Return the four named faces (lumen, membrane, cis, trans), unglued."""
        import netgen.occ as occ

        half = self.half_thickness_nm
        radius = self.reservoir_radius_nm
        lumen = (
            occ.MoveTo(0, -half).Rectangle(self.pore_radius_nm, self.membrane_thickness_nm).Face()
        )
        lumen.name = "electrolyte"
        membrane = (
            occ.MoveTo(self.pore_radius_nm, -half)
            .Rectangle(radius - self.pore_radius_nm, self.membrane_thickness_nm)
            .Face()
        )
        membrane.name = "membrane"
        cis, trans = reservoir_faces(self.membrane_thickness_nm, self.reservoir_radius_nm)
        return lumen, membrane, cis, trans

    def name_edges(self, shape: Shape) -> None:
        """Name every unnamed edge of ``shape`` by where it lies, in place.

        The two mouth seams, which are no boundary of the fluid, are left unnamed.

        Raises
        ------
        RegionGateError
            If an edge's name is not the one the faces it bounds call for.
        """
        # A seam's height may round to either side of the mouth's plane, so an electrode is found
        # by its reservoir's arc and never by its height, and the faces then confirm every name.
        half = self.half_thickness_nm
        radius = self.reservoir_radius_nm
        tolerance = TOL_NM * max(1.0, radius)
        for edge, faces, midpoint in edge_faces(shape):
            if edge.name is not None:
                continue
            r_mid, z_mid = midpoint
            in_membrane_span = abs(z_mid) < half - tolerance
            name = None
            if abs(r_mid) < TOL_NM:
                name = "axis"
            elif abs(r_mid - self.pore_radius_nm) < tolerance and in_membrane_span:
                name = "wall"
            elif abs(r_mid - radius) < tolerance and in_membrane_span:
                name = "membrane_outer"
            elif abs(math.hypot(r_mid, abs(z_mid) - half) - radius) < ARC_RTOL * radius:
                name = "cis" if z_mid > 0.0 else "trans"
            elif abs(abs(z_mid) - half) < tolerance and r_mid > self.pore_radius_nm + tolerance:
                name = "membrane"
            expected = name_by_faces(faces, midpoint)
            if expected is None or (name or MOUTH) != expected:
                raise RegionGateError(
                    criterion="pore shape 'cylinder' edge naming",
                    measured=f"an edge of the faces {', '.join(sorted(faces)) or 'none'} "
                    f"named {name or MOUTH}",
                    threshold=f"the name {expected}"
                    if expected is not None
                    else "faces that fit a boundary name",
                    where=at_point(*midpoint),
                )
            if name is not None:
                edge.name = name

    def shape(self, *, name_mouths: bool = True) -> Shape:
        """Return the glued, fully named shape, unmeshed.

        Parameters
        ----------
        name_mouths
            Name the two seams where the lumen meets a reservoir ``interface``; without it
            the mesher leaves them in its ``default`` group.
        """
        import netgen.occ as occ

        glued = occ.Glue(list(self.faces()))
        self.name_edges(glued)
        if name_mouths:
            for edge in glued.edges:
                if edge.name is None:
                    edge.name = MOUTH
        return glued

    def solid(self) -> Shape:
        """Return the fluid in three dimensions, glued and named, unmeshed.

        The lumen ``electrolyte`` and two half-ball reservoirs ``cis`` and ``trans``, with
        faces ``wall``, ``interface``, ``membrane``, ``cis`` and ``trans``; no membrane solid.
        """
        import netgen.occ as occ

        half = self.half_thickness_nm
        radius = self.reservoir_radius_nm
        lumen = occ.Cylinder(
            occ.Pnt(0, 0, -half), occ.Z, r=self.pore_radius_nm, h=self.membrane_thickness_nm
        )
        lumen.solids[0].name = "electrolyte"
        parts = [lumen]
        for side, centre_z, low in (("cis", half, half), ("trans", -half, -half - radius)):
            box = occ.Box(
                occ.Pnt(-2 * radius, -2 * radius, low),
                occ.Pnt(2 * radius, 2 * radius, low + radius),
            )
            reservoir = occ.Sphere(occ.Pnt(0, 0, centre_z), radius) * box
            reservoir.solids[0].name = side
            parts.append(reservoir)
        glued = occ.Glue(parts)
        for face in glued.faces:
            z_c = face.center[2]
            if abs(z_c) < half - TOL_NM:
                face.name = "wall"
            elif abs(abs(z_c) - half) < TOL_NM:
                # Both flat faces are centred on the axis; the membrane's alone passes the lumen.
                outer = max(math.hypot(vertex.p[0], vertex.p[1]) for vertex in face.vertices)
                face.name = MOUTH if outer <= self.pore_radius_nm + TOL_NM else "membrane"
            else:
                face.name = "cis" if z_c > 0 else "trans"
        return glued


def _lumen_line(loop: list[tuple[float, float]]) -> list[tuple[float, float]]:
    # The lumen as the outline writes it: from the trans end of the axis round to its cis end.
    while len(loop) > 2 and abs(loop[-1][0]) < TOL_NM and abs(loop[-2][0]) < TOL_NM:
        loop = loop[:-1]
    return loop


class IdealisedRegionRecord(BaseModel):
    """Stage 5's artefact for an idealised pore: its declaration and what its shape measured."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_id: str = Field(alias="schema", default=REGION_SCHEMA)
    pore: Pore
    membrane_thickness_nm: float = Field(gt=0.0, allow_inf_nan=False)
    reservoir_radius_nm: float = Field(gt=0.0, allow_inf_nan=False)
    face_areas_nm2: dict[str, float] = Field(default_factory=dict)
    edge_counts: dict[str, int] = Field(default_factory=dict)
    wall_nm: list[tuple[FiniteNumber, FiniteNumber]] | None = None

    @model_validator(mode="after")
    def _lumen_opens_into_the_reservoir(self) -> IdealisedRegionRecord:
        radius_nm = self.pore.radius_nm
        if radius_nm is not None and not radius_nm < self.reservoir_radius_nm:
            raise RuledValueError(
                f"The pore's radius is {radius_nm:g} nm and the reservoir's is "
                f"{self.reservoir_radius_nm:g} nm. pore.radius_nm < reservoir_radius_nm.",
                rule=("§5.3.1",),
            )
        return self

    def geometry(self) -> CylinderPore:
        """Return the cylinder the record declares."""
        return CylinderPore(
            pore_radius_nm=numbers_of(self.pore)["radius_nm"],
            membrane_thickness_nm=self.membrane_thickness_nm,
            reservoir_radius_nm=self.reservoir_radius_nm,
        )

    def shape(self, *, name_mouths: bool = True) -> Shape:
        """Return the region's glued, fully named shape, unmeshed.

        An outline's record is drawn from its ``wall_nm`` alone, with no extension loaded; a
        drawing's is drawn again through its registration.

        Parameters
        ----------
        name_mouths
            Name the two seams where the lumen meets a reservoir ``interface``; a drawing keeps
            the names its package gave them.

        Raises
        ------
        RegionGateError
            If a drawing no longer measures as the record does.
        """
        if self.wall_nm is not None:
            return outline_region(
                self.wall_nm,
                self.membrane_thickness_nm,
                self.reservoir_radius_nm,
                name_mouths=name_mouths,
            )
        entry = PORE_SHAPES.get(self.pore.shape)
        if entry.draw is not None:
            return self._drawn()
        if entry.outline is not None:
            wall = wall_of(self.pore, self.membrane_thickness_nm, self.reservoir_radius_nm)
            return outline_region(
                wall, self.membrane_thickness_nm, self.reservoir_radius_nm, name_mouths=name_mouths
            )
        return self.geometry().shape(name_mouths=name_mouths)

    def _drawn(self) -> Shape:
        shape = drawn_region(self.pore, self.membrane_thickness_nm, self.reservoir_radius_nm)
        if not self.face_areas_nm2:
            return shape
        areas = {str(face.name): float(face.mass) for face in shape.faces}
        counts = Counter(str(edge.name) for edge in set(shape.edges))
        moved = sorted(
            name
            for name in {*areas, *self.face_areas_nm2}
            if not math.isclose(
                areas.get(name, 0.0), self.face_areas_nm2.get(name, 0.0), rel_tol=DRAWN_AREA_RTOL
            )
        )
        if moved or dict(counts) != self.edge_counts:
            raise RegionGateError(
                criterion=f"pore shape {self.pore.shape!r} drawing",
                measured=f"the areas of {', '.join(moved)}"
                if moved
                else f"the edge counts {worded(dict(counts))}",
                threshold=f"the record's areas to {DRAWN_AREA_RTOL:g} relative and its edge counts",
                where="in the whole region, whose drawing has changed since the record",
                case_paths=("geometry.pore.shape",),
            )
        return shape

    @property
    def is_idealised(self) -> bool:
        """Return True: the case declared this pore."""
        return True

    @property
    def has_exclusion(self) -> bool:
        """Return False: an idealised pore carries no ion-exclusion shell."""
        return False

    @property
    def membrane_centre_z_nm(self) -> float:
        """Return 0: a declared pore is built in the model frame."""
        return 0.0

    def outlines_nm(self) -> RegionOutlines:
        """Return the lumen's and the membrane's outlines and the lumen's wall lines in nm."""
        import numpy as np

        half = 0.5 * self.membrane_thickness_nm
        outer = self.reservoir_radius_nm
        if self.wall_nm is None and PORE_SHAPES.get(self.pore.shape).draw is not None:
            shape = self.shape()
            return RegionOutlines(
                pore_nm=np.array(_lumen_line(face_loop(shape, "electrolyte"))),
                membrane_nm=np.array(face_loop(shape, "membrane")),
                exclusion_nm=None,
                membrane_half_thickness_nm=half,
                membrane_centre_z_nm=0.0,
                reservoir_radius_nm=outer,
                z_extent_nm=(-half, half),
                wall_nm=tuple(np.array(line) for line in edge_lines(shape, "wall")),
            )
        if self.wall_nm is not None:
            wall = [(float(r), float(z)) for r, z in self.wall_nm]
        else:
            radius = numbers_of(self.pore)["radius_nm"]
            wall = [(radius, -half), (radius, half)]
        return RegionOutlines(
            pore_nm=np.array([(0.0, -half), *wall, (0.0, half)]),
            membrane_nm=np.array([wall[0], (outer, -half), (outer, half), *reversed(wall[1:])]),
            exclusion_nm=None,
            membrane_half_thickness_nm=half,
            membrane_centre_z_nm=0.0,
            reservoir_radius_nm=outer,
            z_extent_nm=(-half, half),
            wall_nm=(np.array(wall),),
        )

    def summary(self) -> dict[str, Canonicalisable]:
        """Return what the manifest's Geometry group records as ``region``."""
        return {
            "pore": self.pore.model_dump(mode="json"),
            "thickness_nm": self.membrane_thickness_nm,
            "reservoir_radius_nm": self.reservoir_radius_nm,
            "face_areas_nm2": dict(sorted(self.face_areas_nm2.items())),
            "edge_counts": dict(sorted(self.edge_counts.items())),
            **(
                {} if self.wall_nm is None else {"wall_nm": [list(point) for point in self.wall_nm]}
            ),
        }
