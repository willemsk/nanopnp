"""An idealised cylindrical pore: its faces, edge names and stage-5 region record (FR-09)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.hashing import Canonicalisable
from nanopnp.geometry.defaults import DEFAULT_PORE_RADIUS_NM
from nanopnp.geometry.outlines import RegionOutlines
from nanopnp.geometry.tolerance import TOL_NM
from nanopnp.io.artefact import REGION_SCHEMA
from nanopnp.io.case import Pore

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Shape

MOUTH = "interface"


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
        reservoirs = []
        for side, sign in (("cis", 1.0), ("trans", -1.0)):
            centre_z = sign * half
            disc = occ.WorkPlane().Circle(0.0, centre_z, radius).Face()
            box = (
                occ.MoveTo(0, centre_z).Rectangle(radius, radius).Face()
                if sign > 0
                else occ.MoveTo(0, centre_z - radius).Rectangle(radius, radius).Face()
            )
            half_disc = disc * box
            half_disc.name = side
            reservoirs.append(half_disc)
        return lumen, membrane, reservoirs[0], reservoirs[1]

    def name_edges(self, shape: Shape) -> None:
        """Name every unnamed edge of ``shape`` by its centre of mass, in place."""
        half = self.half_thickness_nm
        radius = self.reservoir_radius_nm
        for edge in shape.edges:
            if edge.name is not None:
                continue
            centre = edge.center
            r_c, z_c = centre[0], centre[1]
            on_axis = abs(r_c) < TOL_NM
            inside_membrane_span = abs(z_c) < half - TOL_NM
            if on_axis:
                edge.name = "axis"
            elif abs(r_c - self.pore_radius_nm) < TOL_NM and inside_membrane_span:
                edge.name = "wall"
            elif abs(abs(z_c) - half) < TOL_NM and r_c > self.pore_radius_nm + TOL_NM:
                edge.name = "membrane"
            elif abs(r_c - radius) < TOL_NM and inside_membrane_span:
                edge.name = "membrane_outer"
            elif z_c > half:
                edge.name = "cis"
            elif z_c < -half:
                edge.name = "trans"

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


class IdealisedRegionRecord(BaseModel):
    """Stage 5's artefact for an idealised pore: its declaration and what its shape measured."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_id: str = Field(alias="schema", default=REGION_SCHEMA)
    pore: Pore
    membrane_thickness_nm: float
    reservoir_radius_nm: float
    face_areas_nm2: dict[str, float] = Field(default_factory=dict)
    edge_counts: dict[str, int] = Field(default_factory=dict)

    def geometry(self) -> CylinderPore:
        """Return the cylinder the record declares."""
        return CylinderPore(
            pore_radius_nm=self.pore.radius_nm,
            membrane_thickness_nm=self.membrane_thickness_nm,
            reservoir_radius_nm=self.reservoir_radius_nm,
        )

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
        """Return the lumen's and the membrane's rectangles in nm."""
        import numpy as np

        radius = self.pore.radius_nm
        half = 0.5 * self.membrane_thickness_nm
        outer = self.reservoir_radius_nm
        return RegionOutlines(
            pore_nm=np.array([(0.0, -half), (radius, -half), (radius, half), (0.0, half)]),
            membrane_nm=np.array([(radius, -half), (outer, -half), (outer, half), (radius, half)]),
            exclusion_nm=None,
            membrane_half_thickness_nm=half,
            membrane_centre_z_nm=0.0,
            reservoir_radius_nm=outer,
            z_extent_nm=(-half, half),
        )

    def summary(self) -> dict[str, Canonicalisable]:
        """Return what the manifest's Geometry group records as ``region``."""
        return {
            "pore": self.pore.model_dump(mode="json"),
            "thickness_nm": self.membrane_thickness_nm,
            "reservoir_radius_nm": self.reservoir_radius_nm,
            "face_areas_nm2": dict(sorted(self.face_areas_nm2.items())),
            "edge_counts": dict(sorted(self.edge_counts.items())),
        }
