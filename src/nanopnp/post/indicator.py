"""The domain indicator psi of the NUM-24 current form."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_GATE, NanopnpError
from nanopnp.core.typing import Expression, GridFunction, Mesh
from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS
from nanopnp.numerics.measures import has_boundary, require_boundary

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np
    from scipy.sparse import csr_array

__all__ = [
    "FluidElements",
    "IndicatorError",
    "axial_indicator",
    "check_indicator",
    "fluid_elements",
    "lumen_band",
    "lumen_indicator",
    "smoothstep",
]

logger = logging.getLogger(__name__)


class IndicatorError(NanopnpError):
    """The indicator does not separate the two reservoirs."""

    exit_code = EXIT_GATE


def smoothstep(coordinate: Expression, *, lower_nm: float, upper_nm: float) -> Expression:
    """Return the cubic Hermite step of ``coordinate`` from ``lower_nm`` to ``upper_nm``."""
    import ngsolve as ngs

    width = upper_nm - lower_nm
    if not width > 0.0:
        raise IndicatorError(
            f"The transition band has lower={lower_nm} nm and upper={upper_nm} nm. It must "
            "have positive width. A zero-width band makes grad(psi) a delta that no "
            "quadrature rule can integrate."
        )
    raw = (coordinate - lower_nm) / width
    clamped = ngs.IfPos(raw, ngs.IfPos(raw - 1.0, 1.0, raw), 0.0)
    return clamped * clamped * (3.0 - 2.0 * clamped)


def lumen_band(geometry: CylinderPore, *, fraction: float = 0.8) -> tuple[float, float]:
    """Return the transition band across the middle of the pore lumen, in nm.

    Parameters
    ----------
    fraction
        Fraction of the membrane thickness the band occupies; IndicatorError unless in (0, 1].
    """
    if not 0.0 < fraction <= 1.0:
        raise IndicatorError(f"The fraction is {fraction}. It must lie in (0, 1].")
    half = geometry.half_thickness_nm * fraction
    return (-half, half)


def axial_indicator(
    mesh: Mesh,
    *,
    lower_nm: float,
    upper_nm: float,
    order: int = 2,
    fluid: str | None = ELECTROLYTE_DOMAINS,
    cis: str = "cis",
    trans: str = "trans",
    check: bool = True,
) -> GridFunction:
    """Return the indicator psi, 0 below ``lower_nm`` and 1 above ``upper_nm``.

    Parameters
    ----------
    fluid
        Material-name regular expression the indicator lives on; None puts it over the whole mesh.
    check
        Whether to verify the result with ``check_indicator``.
    """
    import ngsolve as ngs

    space = (
        ngs.H1(mesh, order=order)
        if fluid is None
        else ngs.H1(mesh, order=order, definedon=mesh.Materials(fluid))
    )
    indicator = ngs.GridFunction(space, name="psi")
    # The axial coordinate is the mesh's last: y in the (r, z) half-plane, z on a 3D mesh.
    axial = (ngs.x, ngs.y, ngs.z)[int(mesh.dim) - 1]
    indicator.Set(smoothstep(axial, lower_nm=lower_nm, upper_nm=upper_nm))
    if check and has_boundary(mesh, cis) and has_boundary(mesh, trans):
        # Matched by the boundary mask: a regular-expression pattern is not itself a boundary name.
        check_indicator(indicator, mesh, cis=cis, trans=trans)
    return indicator


@dataclass(frozen=True)
class FluidElements:
    """The fluid's elements of a mesh in the (r, z) half-plane, and how they join.

    Parameters
    ----------
    numbers
        Each fluid element's number in the mesh.
    z_nm
        Each mesh vertex's height.
    vertices, edges
        Which vertices, and which edges, each fluid element has: one row an element.
    inner, on_cis, on_trans
        Whether each vertex is on the lumen's inner edge, which is the axis and the surface of an
        analyte on it, on the cis boundary and on the trans one.
    wall_nm
        The lowest and the highest point of the pore's wall.
    """

    mesh: Mesh
    fluid: str
    numbers: np.ndarray
    z_nm: np.ndarray
    vertices: csr_array
    edges: csr_array
    inner: np.ndarray
    on_cis: np.ndarray
    on_trans: np.ndarray
    wall_nm: tuple[float, float]


def fluid_elements(
    mesh: Mesh,
    *,
    fluid: str = ELECTROLYTE_DOMAINS,
    axis: str = "axis",
    cis: str = "cis",
    trans: str = "trans",
    wall: str = "wall",
    analyte: str = "analyte",
) -> FluidElements:
    """Read the fluid's elements, which :func:`lumen_indicator` steps an indicator over.

    Raises
    ------
    IndicatorError
        If the mesh has no axis, cis, trans or wall boundary of the name given. It may have no
        analyte.
    """
    import numpy as np
    from scipy.sparse import csr_array

    def incidence(rows: list[list[int]], columns: int) -> csr_array:
        starts = np.cumsum([0, *map(len, rows)])
        found = np.concatenate([np.asarray(row, dtype=np.int64) for row in rows])
        return csr_array((np.ones(len(found)), found, starts), shape=(len(rows), columns))

    def on(name: str) -> np.ndarray:
        require_boundary(mesh, name, error=IndicatorError)
        marked = np.zeros(mesh.nv, dtype=bool)
        for element in mesh.Boundaries(name).Elements():
            marked[[vertex.nr for vertex in element.vertices]] = True
        return marked

    held = [
        (
            element.nr,
            [vertex.nr for vertex in element.vertices],
            [edge.nr for edge in element.edges],
        )
        for element in mesh.Materials(fluid).Elements()
    ]
    z_nm = np.asarray([vertex.point[1] for vertex in mesh.vertices])
    walled = z_nm[on(wall)]
    return FluidElements(
        mesh=mesh,
        fluid=fluid,
        numbers=np.asarray([number for number, _, _ in held], dtype=np.int64),
        z_nm=z_nm,
        vertices=incidence([vertices for _, vertices, _ in held], mesh.nv),
        edges=incidence([edges for _, _, edges in held], mesh.nedge),
        inner=on(axis) | on(analyte) if has_boundary(mesh, analyte) else on(axis),
        on_cis=on(cis),
        on_trans=on(trans),
        wall_nm=(float(walled.min()), float(walled.max())),
    )


def _groups(shared: csr_array, among: np.ndarray) -> np.ndarray:
    # The group of each element, 0 upwards, joined where two share a column of ``shared``; -1 for
    # an element not ``among`` those joined.
    import numpy as np
    from scipy.sparse.csgraph import connected_components

    chosen = shared[among]
    _, labels = connected_components(chosen @ chosen.T, directed=False)
    groups = np.full(len(among), -1)
    groups[among] = labels
    return groups


def lumen_indicator(
    elements: FluidElements, *, lower_nm: float, upper_nm: float, order: int = 2
) -> GridFunction:
    """Return the indicator psi that steps from 0 to 1 across a band of the pore's lumen alone.

    The fluid that meets the band and joins the axis inside it, or the surface of an analyte on the
    axis, is the lumen's slice, on which psi is the step of :func:`axial_indicator`. On the rest of
    the fluid psi is 1 where that joins the cis reservoir and 0 where it joins the trans one, at
    the band's own height too, so that the band may lie beyond the membrane, beside the pore's body.

    Raises
    ------
    IndicatorError
        If the slice does not separate the two reservoirs, as above the pore's mouth.
    """
    import ngsolve as ngs
    import numpy as np

    mesh = elements.mesh
    low, high = elements.wall_nm

    def refusal(why: str) -> IndicatorError:
        return IndicatorError(
            f"The band {lower_nm:.4g} nm < z < {upper_nm:.4g} nm does not separate the "
            f"two reservoirs. {why} A section of the pore's lumen lies between the ends of the "
            f"pore's wall, {low:.4g} nm < z < {high:.4g} nm, and clear of its mouths."
        )

    corners = elements.vertices.indices.reshape(len(elements.numbers), -1)
    heights = elements.z_nm[corners]
    meets = (heights.min(axis=1) < upper_nm) & (heights.max(axis=1) > lower_nm)
    # Two elements that share a corner alone can have the wall between them, as at a mouth's rim.
    strips = _groups(elements.edges, meets)
    axial = strips[meets & elements.inner[corners].any(axis=1)]
    if axial.size == 0:
        raise refusal("No fluid at that height is on the axis or beside an analyte.")
    slice_ = np.isin(strips, axial)
    within_slice = np.unique(corners[slice_])
    if (elements.on_cis | elements.on_trans)[within_slice].any():
        raise refusal("The band runs from the axis to an electrode.")
    sides = _groups(elements.vertices, ~slice_)

    step = np.clip((elements.z_nm - lower_nm) / (upper_nm - lower_nm), 0.0, 1.0)
    in_slice = np.zeros(len(step), dtype=bool)
    in_slice[within_slice] = True
    held = np.zeros(len(elements.numbers))
    for side in range(int(sides.max(initial=-1)) + 1):
        inside = sides == side
        touched = np.unique(corners[inside])
        # What the slice's step is where the side meets it, which psi has to go on from.
        met = np.unique(step[touched[in_slice[touched]]])
        reaches = [
            value
            for value, electrode in ((1.0, elements.on_cis), (0.0, elements.on_trans))
            if electrode[touched].any()
        ]
        if len(reaches) > 1:
            raise refusal("The fluid beside it still joins them.")
        # A pocket of the wall that the slice cuts off reaches neither, and takes the slice's end.
        value = reaches[0] if reaches else float(met.max(initial=0.0))
        if np.any(met != value):
            raise refusal("The fluid beside it joins both of its faces.")
        held[inside] = value

    space = ngs.H1(mesh, order=order, definedon=mesh.Materials(elements.fluid))
    of_element = ngs.L2(mesh, order=0)
    within, beyond = ngs.GridFunction(of_element), ngs.GridFunction(of_element)
    within.vec[:] = 0.0
    beyond.vec[:] = 0.0
    within.vec.FV().NumPy()[elements.numbers[slice_]] = 1.0
    beyond.vec.FV().NumPy()[elements.numbers] = held
    indicator = ngs.GridFunction(space, name="psi")
    indicator.Set(within * smoothstep(ngs.y, lower_nm=lower_nm, upper_nm=upper_nm) + beyond)
    check_indicator(indicator, mesh)
    return indicator


def _boundary_length(mesh: Mesh, boundary: str) -> float:
    import ngsolve as ngs

    return float(ngs.Integrate(ngs.CF(1.0), mesh, definedon=mesh.Boundaries(boundary)))


def check_indicator(
    indicator: GridFunction,
    mesh: Mesh,
    *,
    cis: str = "cis",
    trans: str = "trans",
    tolerance: float = 1e-12,
) -> None:
    """Assert that psi is 1 on the cis boundary and 0 on the trans boundary.

    Raises
    ------
    IndicatorError
        If either cap departs from its value by more than ``tolerance``.
    """
    import ngsolve as ngs

    def _mean_square(target: float, boundary: str) -> float:
        require_boundary(mesh, boundary, error=IndicatorError)
        region = mesh.Boundaries(boundary)
        length = _boundary_length(mesh, boundary)
        if not length > 0.0:
            # A named boundary that carries no segment passes the mask but has nothing to average.
            raise IndicatorError(f"The boundary {boundary!r} has no length in this mesh.")
        deviation = float(ngs.Integrate((indicator - target) ** 2, mesh, definedon=region))
        return deviation / length

    on_cis = _mean_square(1.0, cis)
    on_trans = _mean_square(0.0, trans)
    if not on_cis <= tolerance or not on_trans <= tolerance:
        raise IndicatorError(
            f"The mean-square departures of psi are {on_cis:.3e} on {cis!r} and "
            f"{on_trans:.3e} on {trans!r}, against a tolerance of {tolerance:.3e}. psi must be "
            "1 on cis and 0 on trans. An inverted band flips the sign of every current. A band "
            "outside the domain makes them all zero."
        )
    logger.debug("psi separates %r from %r: %.2e, %.2e", cis, trans, on_cis, on_trans)
