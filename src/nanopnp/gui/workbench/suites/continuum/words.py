"""What Continuum's reads and writes say and take: the grips, the held reasons, the tools."""

from __future__ import annotations

import importlib.util
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import UnknownNameError
from nanopnp.gui.web.continuum import IDEALISED_FIXED, PORE_RADIUS, ContinuumModel
from nanopnp.gui.web.plane import (
    CENTRE,
    RESERVOIR,
    THICKNESS,
    handle_value,
    mesh_element_at,
    mesh_quality,
)
from nanopnp.gui.web.screens import SUITES
from nanopnp.mesh.meshers import GMSH_EXTRA

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Look

NAME = "continuum"
"""The plugin Continuum's front end reads and writes through."""
IDEALISED_HELD = "An idealised pore is centred at z = 0 and is meshed by netgen."
MESHER = "numerics.mesh.backend"
GMSH_HELD = "Not installed. Install the gmsh extra."
"""Why the mesher ``gmsh`` cannot be chosen where its extra's module is not found."""
SETS = {THICKNESS: "thickness", CENTRE: "centre", RESERVOIR: "radius", PORE_RADIUS: "radius"}
"""What each grip's value is, as its text names it."""
UNREAD_HELD = "The model supplies its outline, so this value is not used."


def _handle_mark(model: ContinuumModel, handle: Any, look: Look) -> dict[str, object]:  # noqa: ANN401
    # The grip's text names its place and the value it sets: a face's thickness 2|z|, the
    # centre's z in the file, an edge's or a wall's radius.
    _, value = handle_value(model, handle.id, handle.at_nm)
    place = look.text(handle.at_nm, "nm", exact=True)
    return {
        "id": handle.id,
        "label": handle.label,
        "axis": handle.axis,
        "at_nm": handle.at_nm,
        "span_nm": list(handle.span_nm),
        "text": f"{handle.label} at {handle.axis} = {place}: {SETS[handle.path]} "
        f"{look.text(value, 'nm', exact=True)}",
        # The centre stands at z = 0 whatever its value, so a move gives the centre plus its step.
        "relative": handle.path == CENTRE,
    }


def _probe_mark(model: ContinuumModel, at: tuple[float, float], colour: str) -> dict[str, object]:
    # The probe's value is the quality the elements are coloured by; SICN by material.
    r_nm, z_nm = at
    element = mesh_element_at(model, r_nm, z_nm)
    sicn, gamma = mesh_quality(model, "sicn"), mesh_quality(model, "gamma")
    if element is None or sicn is None or gamma is None:
        return {"r_nm": r_nm, "z_nm": z_nm, "value": None, "text": "No element here."}
    return {
        "r_nm": r_nm,
        "z_nm": z_nm,
        "value": float((gamma if colour == "gamma" else sicn)[element]),
        "text": f"Element {element}: SICN {sicn[element]:.3f}, gamma {gamma[element]:.3f}",
    }


def _held_reason(model: ContinuumModel, path: str) -> str:
    if path in IDEALISED_FIXED and model.own_outline() == "geometry.pore":
        return IDEALISED_HELD
    return UNREAD_HELD


def _option_held(path: str, option: str) -> str | None:
    # Only the spec is looked for: the GPL mesher is never imported to read a form.
    if path == MESHER and option == GMSH_EXTRA and importlib.util.find_spec(GMSH_EXTRA) is None:
        return GMSH_HELD
    return None


def _symbol(unit: str) -> str:
    return "" if unit == "dimensionless" else unit


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Continuum has no tool {tool}.")
    return found


def _paths() -> frozenset[str]:
    return frozenset(
        path for tool in _suite_tools() for path in (*tool.fields, *tool.parts, *tool.conditional)
    )
