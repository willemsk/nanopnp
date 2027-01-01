"""What the view draws for each Continuum tool, and Region's preview before a build."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.builds import MODEL_BLOCKED
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.plane.drawing import (
    Failed,
    Frame,
    Plane,
    _bounds,
    _extent,
    _failed_layers,
    _flat,
    _line,
    _membrane,
    _polygon,
    _values,
)
from nanopnp.gui.web.plane.layers import (
    _NAMES,
    _atoms_layer,
    _edited,
    _face_names,
    _isolevel_layer,
    _names_layer,
)
from nanopnp.gui.web.plane.mesh import DOMAINS, _elements, _kept, _mesh_layer
from nanopnp.gui.web.plane.region import (
    _REGION_FACES,
    PARTS,
    SUPPLIED_MESH,
    UNBUILT_PREVIEW,
    _arc,
    _labels,
    _model_loop,
    _model_mouth,
    _outer_edge,
    _outline_layers,
    _part_lines,
    _pore_radius,
    _region_layers,
    _unbuilt,
)
from nanopnp.plot.data import region_faces

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np


IMAGES: tuple[str, ...] = ("density", "mean", "cn_variance", "raw_variance")
"""The pictures Density draws, stage 2's section then stage 3's maps; Outline draws stage 3's."""

COLOURINGS: tuple[str, ...] = ("material", "sicn", "gamma")
"""What the Mesh tool colours its elements by."""

MESO_TOOLS: tuple[str, ...] = ("density", "outline")
"""The tools that draw in stage 1's frame: Meso's density and outline."""

STAGE_THREE: tuple[str, ...] = ("mean", "cn_variance", "raw_variance")
"""The pictures of stage 3's map, which the outline is drawn over."""


def region_preview(model: ContinuumModel | None) -> Plane:
    """Return Region's lines drawn from the values, as it shows them before a build ends.

    The outline is moved into the model frame; the membrane's faces run from its outer edge,
    or an idealised pore's wall, to the reservoir's edge, which is drawn as :func:`_arc`. A model
    that supplies its mesh draws none, and says so.
    """
    if model is None or model.case() is None:
        return plane(model, "region", labels=False)
    if model.own_outline() == "inputs.mesh":
        # The walk reads no region of a supplied mesh, so its values draw nothing it uses.
        blank = _extent([], (0.0, 10.0, -10.0, 10.0))
        return Plane("model", ("r (nm)", "z (nm)"), blank, (), (SUPPLIED_MESH,))
    membrane, reservoir, _ = _values(model)
    half, radius = 0.5 * membrane.thickness_nm, reservoir.radius_nm
    layers: list[dict[str, Any]] = []
    loop = _model_loop(model)
    pore = _pore_radius(model)
    if loop is not None:
        layers.append(_polygon("contour", "contour", loop, "Outline"))
    if pore is not None:
        layers.append(_line("pore", "pore", [(pore, -half), (pore, half)], "Pore wall"))
    for side, z in (("trans", -half), ("cis", half)):
        start = pore if pore is not None else _outer_edge(loop, z)
        layers.append(
            _line(f"membrane-{side}", "membrane", [(start, z), (radius, z)], "Membrane faces")
        )
    edge = _arc(radius, _model_mouth(model))
    layers.append(_line("reservoir", "reservoir", edge, "Reservoir boundary"))
    extent = _extent(layers, (0.0, 10.0, -10.0, 10.0))
    notes = (_unbuilt(model, UNBUILT_PREVIEW),)
    return Plane("model", ("r (nm)", "z (nm)"), extent, tuple(layers), notes)


def plane(  # noqa: PLR0913 - each a view's look, keyword alone
    model: ContinuumModel | None,
    tool: str,
    *,
    image: str = "mean",
    colour: str = "material",
    band: tuple[str, float, float] | None = None,
    element: int | None = None,
    edges: bool = True,
    pick: str = "",
    marked: tuple[str, Sequence[tuple[float, float, float]]] | None = None,
    labels: bool = True,
    failed: Sequence[Failed] = (),
    isolevel: tuple[float, Sequence[np.ndarray]] | None = None,
) -> Plane:
    """Return what the (r, z) view draws for one tool of a continuum model, Meso's or its own.

    Density draws its picture and the membrane, and a click asks about its point; Outline draws
    stage 3's picture under the outline, the probe and the edit held.

    Parameters
    ----------
    image
        The picture Density or Outline draws, one of :data:`IMAGES`; Outline's, of stage 3.
    colour
        What the Mesh tool colours its elements by, one of :data:`COLOURINGS`.
    band
        The measure and the range ``[low, high)`` whose elements the Mesh tool outlines.
    element
        The element the Mesh tool outlines alone, where no band is picked.
    edges
        Whether the Mesh tool draws its cells' edges.
    pick
        Region's domain picked, one of :data:`DOMAINS`, or the Mesh tool's part, one of
        :data:`PARTS`, drawn over the rest.
    marked
        A residue's key and its atoms, each ``(r_nm, z_nm, q_e)`` in stage 1's frame, marked on
        Density's and Outline's drawings.
    labels
        Whether Region writes its values as labels at the view's edge, which its grips replace.
    failed
        The places where a check of the outline failed, at its build or its measure, marked on
        Density's and Outline's drawings with their titles.
    isolevel
        The isolevel and stage 3's lines at it. A built outline's title names the level, and
        the lines are drawn under it only while an edit of it is held; with no outline built
        they are drawn alone.

    Raises
    ------
    InvalidValueError
        If the tool, the picture, the colouring or the pick is not one this view draws.
    """
    if image not in (STAGE_THREE if tool == "outline" else IMAGES):
        raise InvalidValueError(f"The image {image} is not one of the pictures of {tool}.")
    if colour not in COLOURINGS:
        raise InvalidValueError(f"The colour {colour} is not one of {', '.join(COLOURINGS)}.")
    if tool not in (*MESO_TOOLS, "region", "mesh"):
        raise InvalidValueError(f"The (r, z) view of a continuum model draws no tool {tool}.")
    if pick and pick not in (DOMAINS if tool == "region" else PARTS):
        raise InvalidValueError(f"The selection {pick} is no domain or part of the tool {tool}.")
    blank = (0.0, 10.0, -10.0, 10.0)
    frame: Frame = "structure" if tool in MESO_TOOLS else "model"
    if model is None:
        empty = ("No continuum model is open.",)
        return Plane(frame, ("r (nm)", "z (nm)"), _extent([], blank), (), empty)
    if model.problem() is not None:
        refused = (f"{MODEL_BLOCKED}, so nothing is drawn. The reason is in the properties panel.",)
        return Plane(frame, ("r (nm)", "z (nm)"), _extent([], blank), (), refused)
    held = model.artefacts()
    if tool in MESO_TOOLS:
        outlined = tool == "outline"
        layers, notes, axis, loop = _outline_layers(model, held, image=image, outlined=outlined)
        if outlined:
            level, lines = isolevel or (None, ())
            built = "contour" in held
            if built and level is not None:
                # The outline is stored under the values that built it, so it is this level's.
                layers = [
                    {**layer, "title": f"Outline, isolevel {level:g}"}
                    if layer["id"] == "contour"
                    else layer
                    for layer in layers
                ]
            if level is not None and len(lines) and (not built or model.editor() is not None):
                at = 1 if layers and layers[0]["kind"] == "image" else 0
                layers.insert(at, _isolevel_layer(level, lines))
            layers = _edited(model, layers)
        membrane, _, _ = _values(model)
        extent = _extent(layers, blank)
        outline = None if loop is None else _flat(loop)
        drawn = _bounds(layers)
        layers += _membrane(
            membrane, outline, r_high=extent[1], r_drawn=0.0 if drawn is None else drawn[1]
        )
        if marked is not None and marked[1]:
            layers.append(_atoms_layer(*marked))
        layers += _failed_layers(failed)
        return Plane(
            "structure",
            (axis, "z (nm)"),
            extent,
            tuple(layers),
            tuple(notes),
            point_pick=not outlined,
        )
    # A domain picked, in Region or as Mesh's part, is drawn picked over the rest.
    outlines, drawing = _region_layers(held, filled=tool == "region", picked=pick)
    notes = (
        []
        if outlines
        else [_unbuilt(model, "The region is not built yet. Build it to see it here.")]
    )
    extent = _extent(outlines, blank)
    if tool == "region":
        layers = [*outlines, *(_labels(model, extent) if labels else [])]
        if drawing is not None:
            faces = _kept(_REGION_FACES, held["region"].hash, lambda: region_faces(drawing.record))
            names = _kept(
                _NAMES,
                f"faces-{held['region'].hash}-{extent}",
                lambda: _face_names(faces, drawing, extent),
            )
            layers.append({"id": "names", "kind": "names", "title": "Domain names", "names": names})
        return Plane("model", ("r (nm)", "z (nm)"), extent, tuple(layers), tuple(notes))
    if "mesh" not in held:
        notes.append(_unbuilt(model, "The mesh is not built yet. Build it to see it here."))
        return Plane("model", ("r (nm)", "z (nm)"), extent, tuple(outlines), tuple(notes))
    over = [] if drawing is None or not pick else _part_lines(drawing, pick)
    elements = _elements(held["mesh"])
    mesh = _mesh_layer(
        elements, held["mesh"].hash, colour, band, pick, element=element, edges=edges
    )
    names = [_names_layer(elements, held["mesh"].hash, extent)] if colour == "material" else []
    return Plane(
        "model",
        ("r (nm)", "z (nm)"),
        extent,
        (mesh, *outlines, *over, *names),
        tuple(notes),
    )
