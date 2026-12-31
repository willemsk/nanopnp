"""A map's layers: contours, arrows and streamlines as the segments that draw them."""

from __future__ import annotations

import math
import threading
import weakref
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, cast

from nanopnp.core.errors import listed as listed_words
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.interface import Arrays
from nanopnp.gui.workbench.suites.analysis.words import _cut_label, _initial, _noted, _vector_name
from nanopnp.io.results import Cut, MapGroup
from nanopnp.plot.data import ARROWS_ACROSS, field_arrows, field_streamlines
from nanopnp.post.streamlines import STREAMLINES_ACROSS

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import SolutionFields

ARROW_HEAD = 0.25
"""An arrow's head: two strokes a quarter of its length, each turned 30° from its shaft."""
_HEAD_ANGLE = math.radians(30.0)
_KEPT_STREAMLINES = 8
_STREAMLINES: list[
    tuple[weakref.ReferenceType[SolutionFields], str, tuple[float, ...], tuple[np.ndarray, ...]]
] = []
_STREAMLINES_LOCK = threading.Lock()


def _layered(
    drawn: Arrays,
    sides: Sequence[tuple[SolutionFields, float]],
    group: MapGroup,
    cuts: Sequence[Cut] = (),
    *,
    of_first: bool = False,
) -> Arrays:
    # The group's layers over a drawn map; each of ``sides``, a run's fields and the sign of r it
    # is drawn at, carries its arrows, the longest over all of them one cell long, and its
    # streamlines, over the close-up of the pore alone. A note says so of each that is drawn, and
    # names the first run where they are its own over a difference. Each cut between two points is
    # a line of its own, ``cut/<id>``, on each side.
    head = dict(drawn.head)
    arrays = dict(drawn.arrays)
    layers = [dict(layer) for layer in cast("list[dict[str, Any]]", head["layers"])]
    for layer in layers:
        if layer["id"] == "field":
            layer["shown"] = group.layers.surface
            if not group.layers.contours and layer.get("contours") is not None:
                layer["contours"] = {"levels": [], "texts": []}
        elif layer["id"] == "outline":
            layer["shown"] = group.layers.outline
        elif layer["id"] == "mesh":
            layer["shown"] = group.mesh
    if group.layers.arrows and sides:
        import numpy as np

        low, high, z_low, z_high = (float(end) for end in cast("list[float]", head["window_nm"]))
        window = (max(low, 0.0), max(abs(low), high), z_low, z_high)
        top = max(_arrow_top(fields, group.layers.arrows, window) for fields, _ in sides)
        parts = [
            arrow_segments(fields, group.layers.arrows, window, top=top)
            * np.asarray([sign, 1.0], dtype=np.float32)
            for fields, sign in sides
        ]
        segments = np.ascontiguousarray(np.concatenate(parts), dtype=np.float32)
        if segments.size:
            arrays["arrows.points"] = segments
            layers.append(
                scenes.LinesLayer(
                    id="arrows",
                    title=f"Arrows of {_vector_name(group.layers.arrows)}",
                    points="arrows.points",
                    segments=True,
                    role="outline",
                ).model_dump(mode="json")
            )
    if group.layers.streamlines and sides:
        import numpy as np

        low, high, z_low, z_high = (float(end) for end in cast("list[float]", head["window_nm"]))
        window = (max(low, 0.0), max(abs(low), high), z_low, z_high)
        parts = [
            streamline_segments(_streamlines(fields, group.layers.streamlines, window), window)
            * np.asarray([sign, 1.0], dtype=np.float32)
            for fields, sign in sides
        ]
        segments = np.ascontiguousarray(np.concatenate(parts), dtype=np.float32)
        if segments.size:
            arrays["streamlines.points"] = segments
            layers.append(
                scenes.LinesLayer(
                    id="streamlines",
                    title=f"Streamlines of {_vector_name(group.layers.streamlines)}",
                    points="streamlines.points",
                    segments=True,
                    role="outline",
                ).model_dump(mode="json")
            )
    for cut in cuts:
        if cut.ends_nm is None:
            continue
        import numpy as np

        ends = np.asarray(cut.ends_nm, dtype=np.float32)
        signs = sorted({sign for _, sign in sides} or {1.0}, reverse=True)
        arrays[f"cut/{cut.id}.points"] = np.concatenate(
            [ends * np.asarray([sign, 1.0], dtype=np.float32) for sign in signs]
        )
        layers.append(
            scenes.LinesLayer(
                id=f"cut/{cut.id}",
                title=_cut_label(cut),
                points=f"cut/{cut.id}.points",
                segments=True,
                role="cut",
            ).model_dump(mode="json")
        )
    head["layers"] = layers
    result = Arrays(head=head, arrays=arrays)
    traced = [layer for layer in ("arrows", "streamlines") if f"{layer}.points" in arrays]
    if not traced:
        return result
    whose = " of the first run," if of_first else ":"
    return _noted(result, f"{_initial(listed_words(traced))}{whose} only near the pore.")


def _streamlines(
    fields: SolutionFields, vector: str, window_nm: tuple[float, float, float, float]
) -> tuple[np.ndarray, ...]:
    # A run's streamlines over a window, traced once and kept while its fields are: a map reads
    # again on every write of the results, and a trace takes most of a second.
    with _STREAMLINES_LOCK:
        _STREAMLINES[:] = [entry for entry in _STREAMLINES if entry[0]() is not None]
        for held, named, window, lines in _STREAMLINES:
            if held() is fields and named == vector and window == window_nm:
                return lines
    lines = field_streamlines(fields, vector, window_nm).lines
    with _STREAMLINES_LOCK:
        _STREAMLINES.append((weakref.ref(fields), vector, tuple(window_nm), lines))
        del _STREAMLINES[:-_KEPT_STREAMLINES]
    return lines


def streamline_segments(
    lines: Sequence[np.ndarray], window_nm: tuple[float, float, float, float]
) -> np.ndarray:
    """Return streamlines as segments' ends, ``[2n, 2]`` in nm, each with a head at its middle.

    Each line's successive vertices are a segment each; at its middle vertex stand two strokes,
    each a quarter of a seed cell long and turned 30° from the line, pointing along it.
    """
    import numpy as np

    cell = min(window_nm[1] - window_nm[0], window_nm[3] - window_nm[2]) / STREAMLINES_ACROSS
    parts: list[np.ndarray] = []
    for line in lines:
        points = np.asarray(line, dtype=np.float64)
        if len(points) < 2:
            continue
        parts.append(np.stack([points[:-1], points[1:]], axis=1).reshape(-1, 2))
        middle = len(points) // 2
        along = points[min(middle + 1, len(points) - 1)] - points[max(middle - 1, 0)]
        size = float(np.hypot(*along))
        if size > 0.0:
            tip = points[middle]
            heads = _heads(tip[None, :], along[None, :] / size, np.array([ARROW_HEAD * cell]))
            parts.append(np.stack([tip, heads[0][0], tip, heads[1][0]]))
    if not parts:
        return np.zeros((0, 2), dtype=np.float32)
    return np.ascontiguousarray(np.concatenate(parts), dtype=np.float32)


def _heads(tip: np.ndarray, along: np.ndarray, length: np.ndarray) -> list[np.ndarray]:
    # An arrow's head at each tip: two strokes ``length`` long, each turned 30° back from the
    # unit direction ``along``.
    import numpy as np

    d_r, d_z = along[:, 0], along[:, 1]
    heads = []
    for turn in (_HEAD_ANGLE, -_HEAD_ANGLE):
        back_r = -(d_r * math.cos(turn) - d_z * math.sin(turn))
        back_z = -(d_r * math.sin(turn) + d_z * math.cos(turn))
        heads.append(tip + length[:, None] * np.stack([back_r, back_z], axis=1))
    return heads


def _arrow_top(
    fields: SolutionFields, vector: str, window_nm: tuple[float, float, float, float]
) -> float:
    import numpy as np

    found = field_arrows(fields, vector, window_nm)
    size = np.hypot(found.v_r, found.v_z)
    return float(size.max()) if size.size else 0.0


def arrow_segments(
    fields: SolutionFields,
    vector: str,
    window_nm: tuple[float, float, float, float],
    *,
    top: float | None = None,
) -> np.ndarray:
    """Return a vector field's arrows over a window as segments' ends, ``[3n * 2, 2]`` in nm.

    Each arrow stands centred on its cell, the longest one cell long, the others in proportion
    to their size, with a head of two strokes a quarter of its length. ``top``, where given, is
    the size one cell long, as over two runs drawn together.
    """
    import numpy as np

    found = field_arrows(fields, vector, window_nm)
    size = np.hypot(found.v_r, found.v_z)
    if top is None:
        top = float(size.max()) if size.size else 0.0
    if not math.isfinite(top) or top <= 0.0:
        return np.zeros((0, 2), dtype=np.float32)
    cell = min(window_nm[1] - window_nm[0], window_nm[3] - window_nm[2]) / ARROWS_ACROSS
    keep = size > 0.0
    length = cell * size[keep] / top
    d_r, d_z = found.v_r[keep] / size[keep], found.v_z[keep] / size[keep]
    r, z = found.r_nm[keep], found.z_nm[keep]
    tail = np.stack([r - 0.5 * length * d_r, z - 0.5 * length * d_z], axis=1)
    tip = np.stack([r + 0.5 * length * d_r, z + 0.5 * length * d_z], axis=1)
    heads = _heads(tip, np.stack([d_r, d_z], axis=1), ARROW_HEAD * length)
    ends = np.stack([tail, tip, tip, heads[0], tip, heads[1]], axis=1).reshape(-1, 2)
    return np.ascontiguousarray(ends, dtype=np.float32)
