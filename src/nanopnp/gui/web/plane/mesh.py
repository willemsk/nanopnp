"""A generated mesh as the view draws it: its elements, their quality and the worst of them."""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.chart import Axis, Chart, Panel, Rule, Series
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.plane.drawing import ROUND_NM, SERIES, _stops
from nanopnp.mesh.locate import BARYCENTRIC_TOL
from nanopnp.mesh.quality import (
    QUALITY_BINS,
    QUALITY_FLOOR,
    WORST_ELEMENTS,
    in_band,
    quality_histogram,
    worst_elements,
)
from nanopnp.plot.data import MeshElements, mesh_of

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.artefact import Artefact


DOMAINS: dict[str, str] = {
    "protein": "Protein",
    "exclusion": "Ion-exclusion shell",
    "membrane": "Membrane",
    "electrolyte": "Electrolyte",
}
"""Stage 5's domains as the view names them, the smallest first, so a pick finds it first."""

MATERIAL_COLOURS: dict[str, str] = {
    "electrolyte": "#a8cfe6",
    "cis": "#a8cfe6",
    "trans": "#a8cfe6",
    "protein": "#d9925b",
    "membrane": "#b8b07e",
    "exclusion": "#8fb9a8",
    "analyte": "#b48ac2",
}
"""Each material's fill in the mesh drawn by material, on either theme's canvas."""

MESHES_HELD = 4
"""How many meshes' elements the server keeps read: each size or scale tried makes another."""

_MESHES: dict[str, MeshElements] = {}
# A drawing request runs in the server's thread pool, beside the window's own reads.
_MESHES_LOCK = threading.Lock()


def _kept[T](cache: dict[str, T], key: str, read: Callable[[], T]) -> T:
    with _MESHES_LOCK:
        found = cache.pop(key, None)
    if found is None:
        found = read()
    with _MESHES_LOCK:
        # The latest read last; the least recently read goes first once the cache is full.
        cache[key] = found
        while len(cache) > MESHES_HELD:
            del cache[next(iter(cache))]
    return found


def _elements(artefact: Artefact) -> MeshElements:
    def read() -> MeshElements:
        found = mesh_of(artefact, None)
        if found is None:
            raise ComputedValueError(
                f"The stored mesh result contains no mesh. Its hash is {artefact.hash[:12]}."
            )
        return found

    return _kept(_MESHES, artefact.hash, read)


def mesh_quality(model: ContinuumModel, colour: str) -> np.ndarray | None:
    """Return each element's SICN or gamma in the model's built mesh, or None unbuilt."""
    if colour not in ("sicn", "gamma"):
        raise InvalidValueError(f"The colour {colour} is not one of sicn, gamma.")
    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    return elements.sicn if colour == "sicn" else elements.gamma


def mesh_element_at(model: ContinuumModel, r_nm: float, z_nm: float) -> int | None:
    """Return the built mesh's element that holds the point (r, z), the lowest first, or None.

    None where the mesh is not built or no element holds the point.
    """
    import numpy as np

    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    corners = elements.vertices_m[elements.triangles] * 1e9
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    v0, v1 = b - a, c - a
    v2 = np.array([r_nm, z_nm]) - a
    determinant = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (v2[:, 0] * v1[:, 1] - v2[:, 1] * v1[:, 0]) / determinant
        t = (v0[:, 0] * v2[:, 1] - v0[:, 1] * v2[:, 0]) / determinant
    inside = (s >= -BARYCENTRIC_TOL) & (t >= -BARYCENTRIC_TOL) & (s + t <= 1.0 + BARYCENTRIC_TOL)
    found = np.flatnonzero(inside)
    return int(found[0]) if found.size else None


def mesh_material(model: ContinuumModel, element: int) -> str | None:
    """Return the name the map's key gives the material of the built mesh's ``element``.

    None where the mesh is not built.
    """
    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    name = elements.materials[int(elements.material[element])]
    return DOMAINS.get(name, name.capitalize())


QUALITY_TITLES = {"sicn": "SICN", "gamma": "Gamma"}
"""Each quality's name, as the Mesh tool writes it."""

QUALITY_MEASURES: tuple[str, ...] = ("sicn", "gamma")
"""The two measures of an element's quality, each checked apart (QR-12)."""

WORST_FLOOR_NM = 0.5
"""The least half-side of the window *Zoom to* fits a worst element in."""

WORST_SPAN = 3.0
"""A worst element's window's half-side, in its longest edges."""


def quality_chart(model: ContinuumModel) -> Chart:
    """Return the histograms of the built mesh's SICN and gamma, whatever the colouring.

    Each measure's counts are :func:`~nanopnp.mesh.quality.quality_histogram`'s, a step per bar,
    and each bar a marker at its centre that :func:`quality_picks` keys; a mesh not built draws
    none and says why.
    """
    x_axis = Axis("Quality", range=(0.0, 1.0), exact=True)
    found = {measure: mesh_quality(model, measure) for measure in QUALITY_MEASURES}
    if any(quality is None for quality in found.values()):
        note = "The mesh is not built yet. Build it to see its quality."
        empty = Panel(x_axis, Axis("Elements", range=(0.0, 1.0)))
        return Chart((empty,), notes=(note,), label="The elements' quality: nothing drawn")
    series: list[Series] = []
    highest = 1.0
    notes: list[str] = []
    for k, (measure, quality) in enumerate(found.items()):
        assert quality is not None
        title = QUALITY_TITLES[measure]
        histogram = quality_histogram(quality)
        counts = tuple(float(count) for count in histogram.counts)
        highest = max(highest, *counts)
        edges = histogram.edges
        series.append(
            Series(
                f"counts-{measure}",
                title,
                tuple(float(edge) for edge in edges),
                (*counts, None),
                SERIES[k],
                steps=True,
            )
        )
        # A click on a step series reaches its nearest edge, not the bar: each bar picks at a
        # marker at its centre.
        series.append(
            Series(
                f"bars-{measure}",
                f"{title}, click a bar",
                tuple(float(0.5 * (low + high)) for low, high in pairwise(edges)),
                counts,
                SERIES[k],
                marks=True,
                joined=False,
            )
        )
        notes.append(
            f"{title}: {histogram.at_or_under_floor} of {len(quality)} elements at or under "
            f"the minimum."
        )
    floor = Rule("floor", QUALITY_FLOOR, f"Minimum quality, {QUALITY_FLOOR:g}")
    panel = Panel(x_axis, Axis("Elements", range=(0.0, highest * 1.05), exact=True))
    return Chart(
        (panel,),
        tuple(series),
        rules=(floor,),
        notes=tuple(notes),
        label=f"The elements counted by SICN and by gamma, in bars of {1 / QUALITY_BINS:g}",
    )


def band_key(measure: str, low: float, high: float) -> str:
    """Return the key a quality bar picks by: ``<measure>:<low>,<high>``."""
    return f"{measure}:{float(low)},{float(high)}"


def parse_band(key: str) -> tuple[str, float, float]:
    """Return the measure and the ends a bar's key names.

    Raises
    ------
    InvalidValueError
        If the key names no measure or its ends are not two numbers.
    """
    measure, _, ends = key.partition(":")
    low, _, high = ends.partition(",")
    if measure not in QUALITY_MEASURES:
        raise InvalidValueError(f"A band is SICN's or gamma's, not {measure or 'none'}.")
    try:
        return measure, float(low), float(high)
    except ValueError:
        raise InvalidValueError(f"A band's ends are two numbers, not {ends or 'none'}.") from None


def quality_picks(model: ContinuumModel) -> dict[str, list[str | None]] | None:
    """Return the key each bar of :func:`quality_chart` picks by, by its series; None unbuilt."""
    import numpy as np

    if any(mesh_quality(model, measure) is None for measure in QUALITY_MEASURES):
        return None
    edges = np.arange(QUALITY_BINS + 1) / QUALITY_BINS
    return {
        f"bars-{measure}": [band_key(measure, low, high) for low, high in pairwise(edges)]
        for measure in QUALITY_MEASURES
    }


@dataclass(frozen=True)
class WorstElement:
    """One of the mesh's worst elements: its index, its two qualities and its window.

    Parameters
    ----------
    r_nm, z_nm
        Its centroid.
    window_nm
        ``(r_low, r_high, z_low, z_high)`` centred on the centroid, its half-side three times the
        element's longest edge and at least 0.5 nm, r clipped at the axis.
    """

    index: int
    sicn: float
    gamma: float
    r_nm: float
    z_nm: float
    window_nm: tuple[float, float, float, float]


def mesh_worst(model: ContinuumModel, n: int = WORST_ELEMENTS) -> list[WorstElement] | None:
    """Return the built mesh's ``n`` worst elements, worst first, or None where it is unbuilt."""
    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    found = []
    for index in worst_elements(elements.sicn, elements.gamma, n):
        corners = elements.vertices_m[elements.triangles[index]] * 1e9
        r, z = (float(value) for value in corners.mean(axis=0))
        half = max(WORST_SPAN * float(elements.size_m[index]) * 1e9, WORST_FLOOR_NM)
        found.append(
            WorstElement(
                index=int(index),
                sicn=float(elements.sicn[index]),
                gamma=float(elements.gamma[index]),
                r_nm=r,
                z_nm=z,
                window_nm=(max(r - half, 0.0), r + half, z - half, z + half),
            )
        )
    return found


def _mesh_layer(
    elements: MeshElements,
    key: str,
    colour: str,
    band: tuple[str, float, float] | None,
    part: str = "",
    element: int | None = None,
    edges: bool = True,
) -> dict[str, Any]:
    import numpy as np

    # A domain picked keeps its colour and greys the rest; a boundary is drawn over the mesh.
    focus = elements.materials.index(part) if part in elements.materials else None
    # A band outlines its own measure's elements, in any colouring; an element, itself alone.
    outlined: np.ndarray = np.empty(0, dtype=np.int64)
    if band is not None:
        measure, low, high = band
        banded = elements.sicn if measure == "sicn" else elements.gamma
        outlined = np.flatnonzero(in_band(banded, low, high))
    elif element is not None and 0 <= element < len(elements.triangles):
        outlined = np.array([element])
    if colour == "material":
        # The key names the materials in the domains' order, as Region's does: each element's
        # value is its material's place in that order.
        order = sorted(
            range(len(elements.materials)),
            key=lambda k: (
                list(DOMAINS).index(name)
                if (name := elements.materials[k]) in DOMAINS
                else len(DOMAINS),
                k,
            ),
        )
        place = np.empty(len(order), dtype=np.int64)
        place[order] = np.arange(len(order))
        values = place[elements.material]
        named = [elements.materials[k] for k in order]
        palette = [MATERIAL_COLOURS.get(name, "#cccccc") for name in named]
        scale: list[float] = [0.0, float(max(len(palette) - 1, 1))]
        legend = [DOMAINS.get(name, name.capitalize()) for name in named]
    else:
        quality = elements.sicn if colour == "sicn" else elements.gamma
        values = np.round(quality, 4)
        palette = _stops(lookup_table("viridis"))
        scale = [0.0, 1.0]
        legend = []
    return {
        "id": "mesh",
        "kind": "mesh",
        "title": "Mesh",
        "mesh": key,
        "vertices_nm": np.round(elements.vertices_m * 1e9, ROUND_NM).ravel(),
        "triangles": elements.triangles.ravel(),
        "material": elements.material,
        "colour": colour,
        "values": values,
        "palette": palette,
        "scale": scale,
        "legend": legend,
        "categorical": colour == "material",
        "outlined": outlined,
        "edges": edges,
        **({} if colour == "material" else {"bar": {"quantity": QUALITY_TITLES[colour]}}),
        **({} if focus is None else {"focus": focus}),
    }
