"""A field drawn on the pore's revolved surfaces, as a scene."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any, cast

from pydantic import Field

from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.analysis import dark_palette, field_title, map_palette
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.gui.workbench.scenes.models import Bar, BarColours, _Head
from nanopnp.gui.workbench.scenes.scales import _NM, _bar, _checked, _fell_back, display_of
from nanopnp.io.results import MaterialLook
from nanopnp.plot.data import cell_materials, fluid_outline_nm, map_scale
from nanopnp.plot.data import revolved as revolved_field
from nanopnp.post.fields import field_values, subdivided

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.plot.data import MeshElements
    from nanopnp.post.fields import SolutionFields


class RevolvedPart(_Head):
    """One surface of a revolution; its strings name the read's arrays.

    Parameters
    ----------
    id
        A material's name in the mesh, ``faces`` where no mesh names them, or ``boundary``, the
        fluid's boundary swept about the axis.
    points, triangles
        Its points ``(x, y, z)`` in nm and its triangles.
    values
        Its values in the bar's coordinate; None where the field does not map it, which is drawn
        in ``colour``, or the theme's grey where that is None.
    shown
        Whether it is drawn as the view opens, as the group's surface and outline say.
    """

    id: str
    title: str
    points: str
    triangles: str
    values: str | None
    colour: str | None
    opacity: float = Field(ge=0.0, le=1.0)
    shown: bool


class RevolvedHead(_Head):
    """The head of a revolution's scene: each material's cut faces, and the fluid's boundary.

    The faces of a material the field maps share ``faces.points`` and ``faces.values``, the map's
    nodes at 0° and at the sweep's end; a material it does not map holds its mesh's own.
    """

    title: str
    sweep_deg: float
    parts: list[RevolvedPart]
    bars: dict[str, Bar]
    topics: list[str]
    notes: list[str]
    stale: str | None = None


BOUNDARY = "boundary"
"""The id of a revolution's part that is the fluid's boundary swept about the axis."""


def revolved(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    fields: SolutionFields,
    quantity: str,
    *,
    look: Look,
    colours: Mapping[str, BarColours] | None = None,
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
    sweep_deg: float = 270.0,
    mesh: MeshElements | None = None,
    looks: Mapping[str, MaterialLook] | None = None,
    titles: Mapping[str, str] | None = None,
    shown: tuple[bool, bool] = (True, True),
) -> Arrays:
    """Return one field revolved about the axis: :func:`~nanopnp.plot.data.revolved`'s numbers.

    The faces hold the field's nodes at 0° and at ``sweep_deg`` with its nodal values in the
    display unit, drawn in the bar's coordinate; the shell sweeps the fluid's outline between.
    The bar is :func:`field`'s.

    Parameters
    ----------
    mesh
        The mesh the run solved on: the faces are parted by its materials, and a material the
        field does not map is drawn from its own elements, with no value. None draws one part.
    looks
        Each part's opacity and colour, by its id; a part not named is opaque.
    titles
        Each material's title, by its name; the name capitalised where absent.
    shown
        Whether the cut faces, then the boundary, are drawn as the view opens.
    """
    import numpy as np

    points_m, cells, values_si = field_values(fields, quantity)
    unit, factor = display_of(quantity, look)
    shown_values = np.asarray(values_si, dtype=np.float64) * factor
    finite = shown_values[np.isfinite(shown_values)]
    nodal = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 0.0)
    chosen = (colours or {}).get("field", BarColours()).within(unit)
    scale = map_scale(
        shown_values, nodal, typed=chosen.typed, kind=chosen.scale, width=chosen.width
    )
    light = map_palette(scale.signed, chosen.palette, look.positive)
    name = field_title(quantity, names)
    points_nm = np.asarray(points_m, dtype=np.float64)[:, :2] * _NM
    split = subdivided(np.asarray(cells))
    found = revolved_field(
        points_nm, split, shown_values, fluid_outline_nm(fields), sweep_deg=sweep_deg
    )
    # The faces carry the map's values; the shell carries none.
    face_values = cast("np.ndarray", found.faces.values)
    arrays: dict[str, Any] = {
        "faces.points": np.ascontiguousarray(found.faces.points, dtype=np.float32),
        "faces.triangles": np.ascontiguousarray(found.faces.triangles, dtype=np.uint32),
        "faces.values": np.ascontiguousarray(scale.coordinate(face_values), dtype=np.float32),
        "shell.points": np.ascontiguousarray(found.shell.points, dtype=np.float32),
        "shell.triangles": np.ascontiguousarray(found.shell.triangles, dtype=np.uint32),
    }
    held = looks or {}
    faces_shown, boundary_shown = shown

    def part(ident: str, title: str, points: str, triangles: str, values: str | None) -> object:
        own = held.get(ident, MaterialLook())
        return {
            "id": ident,
            "title": title,
            "points": points,
            "triangles": triangles,
            "values": values,
            "colour": own.colour,
            "opacity": own.opacity,
            "shown": boundary_shown if ident == BOUNDARY else faces_shown,
        }

    parts: list[object] = []
    if mesh is None:
        parts.append(part("faces", "Cut faces", "faces.points", "faces.triangles", "faces.values"))
    else:
        owned = cell_materials(points_nm, np.asarray(cells), mesh)
        # A subdivided cell's triangles are grouped by their place in it, each group in the
        # cells' order, and the faces repeat them at the sweep's end.
        per_triangle = np.tile(owned, len(split) // max(len(owned), 1))
        per_face = np.concatenate([per_triangle, per_triangle])
        faces = np.asarray(found.faces.triangles, dtype=np.uint32)
        for index, material in enumerate(mesh.materials):
            title = (titles or {}).get(material, material.capitalize())
            if np.any(owned == index):
                key = f"faces.{index}.triangles"
                arrays[key] = np.ascontiguousarray(faces[per_face == index])
                parts.append(part(material, title, "faces.points", key, "faces.values"))
                continue
            elements = np.asarray(mesh.triangles)[np.asarray(mesh.material) == index]
            if not len(elements):
                continue
            solid = revolved_field(
                np.asarray(mesh.vertices_m, dtype=np.float64)[:, :2] * _NM,
                elements,
                np.zeros(len(mesh.vertices_m)),
                np.empty((0, 4)),
                sweep_deg=sweep_deg,
            )
            arrays[f"solid.{index}.points"] = np.ascontiguousarray(
                solid.faces.points, dtype=np.float32
            )
            arrays[f"solid.{index}.triangles"] = np.ascontiguousarray(
                solid.faces.triangles, dtype=np.uint32
            )
            parts.append(
                part(material, title, f"solid.{index}.points", f"solid.{index}.triangles", None)
            )
    parts.append(part(BOUNDARY, "Fluid's boundary", "shell.points", "shell.triangles", None))
    bar = _bar(
        "field",
        name,
        unit,
        scale,
        clipped=(scale.clipped, scale.clipped and scale.kind != "log"),
        tables=(lookup_table(light), lookup_table(dark_palette(light))),
        look=look,
        arrays=arrays,
        reversed_=chosen.reversed,
        exact=chosen.typed is not None,
    )
    head = _checked(
        RevolvedHead,
        title=name,
        sweep_deg=sweep_deg,
        parts=parts,
        bars={"field": bar},
        topics=list(topics),
        notes=_fell_back(colours or {}, {"field": bar}),
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)
