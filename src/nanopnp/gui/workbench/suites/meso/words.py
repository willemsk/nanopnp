"""What Meso's reads and writes say and take: the fields' ids, the words, the values typed."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Sequence
from functools import partial
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.web import meso
from nanopnp.gui.web.meso import MesoLook, MesoModel
from nanopnp.gui.web.plane import IMAGE_BARS, IMAGES, Plane, _picture, unit_text
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import Action
from nanopnp.gui.workbench.suites.molecular import EMPTY_ELSEWHERE
from nanopnp.gui.workbench.suites.served import to_box, to_build, to_structure, to_tool

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.geometry import ImageModel
    from nanopnp.gui.web.screens import Tool
    from nanopnp.io.artefact import Artefact

NAME = "meso"
"""The plugin Meso's front end reads and writes through."""

TITLES = {"density": "Density", "outline": "Outline", "charge": "Charge map"}
NO_MOLECULE = "The model draws its own pore, so there is no molecule to draw."
NO_EDIT = "No edit of the outline is held. Press Edit outline first."


def _case_text(model: MesoModel) -> str:
    # Without the model's name, which a rename changes and no outline is measured by.
    case = model.case()
    return "" if case is None else case.model_copy(update={"name": ""}).dumps()


def _no_molecule(model: MesoModel, tool: str) -> tuple[str, Action | None]:
    """Return what the molecule says where it draws none, and the button to what is missing."""
    source = meso.molecular_model(model)
    if source is None:
        return NO_MOLECULE, None
    if source.problem() is None and not source.has_structure() and source.pqr() is None:
        return EMPTY_ELSEWHERE, to_structure(source.name)
    waits = _to_build_shown(model, tool)
    if model.problem() is not None or model.running_stage() is not None:
        return meso.plane_note(model), waits
    if waits is None:
        # The tool's own stage is supplied, so the molecular model's build alone gives the atoms.
        return (
            "The molecule is not built yet: build the molecular model to draw it.",
            to_build(source, "molecular:protonation"),
        )
    return f"The molecule is not built yet: build the {TITLES[tool].lower()} to draw it.", waits


def _to_outline(model: MesoModel) -> Action:
    """Return the button to what an edit of the outline waits for: a supplied one is edited too."""
    tool = f"{NAME}:outline"
    return to_build(model, tool, model.molecular()) or to_tool(f"continuum/{model.name}", tool)


def _on_outline(model: MesoModel) -> Action | None:
    """Return the button to what builds the outline while Outline is the tool shown.

    None where it is built or supplied: the form shown holds *Edit outline*.
    """
    return None if "contour" in model.artefacts() else _to_build_shown(model, "outline")


def _to_build_shown(model: MesoModel, tool: str) -> Action | None:
    """Return the button to what the unbuilt picture of ``tool`` waits for while ``tool`` is shown.

    The button to the tool itself moves the focus to the form's *Build*, and says so.
    """
    waits = to_build(model, f"{NAME}:{tool}", model.molecular())
    if waits is None or waits.id != "to-tool":
        return waits
    return waits.model_copy(update={"label": "Go to Build"})


def _no_residues(model: MesoModel, look: meso.MesoLook) -> Action | None:
    """Return the button to what the empty table of residues waits for; None where none is found."""
    stored = model.artefacts()
    if look.tool == "outline":
        return None if model.editor() is not None else _on_outline(model)
    if look.tool == "density" and "density" in stored:
        if look.point is not None:
            return None
        return to_box(f"continuum/{model.name}", "point.r", f"{NAME}:density", "Type a point")
    if look.tool in stored:
        return None
    return _to_build_shown(model, look.tool)


def _grids(model: MesoModel, look: MesoLook, drawn: Plane) -> dict[str, scenes.Grid]:
    grids: dict[str, scenes.Grid] = {}
    for layer in drawn.layers:
        identifier = str(layer["id"])
        if layer["kind"] == "image" and (grid := _grid(model, look, identifier)) is not None:
            grids[identifier] = grid
    return grids


def _grid(model: MesoModel, look: MesoLook, identifier: str) -> scenes.Grid | None:
    # Each grid is kept by its artefact's hash, so the map and the value under the pointer read
    # one copy.
    stored = model.artefacts()
    if identifier in IMAGES:
        artefact = stored.get("density" if identifier == "density" else "symmetry")
        if artefact is None:
            return None
        return meso.kept(
            ("grid", identifier, artefact.hash), partial(_section, artefact, identifier)
        )
    if identifier == "lattice":
        shown, charge = model.charge_map(), stored.get("charge")
        if shown is not None and charge is not None:
            return meso.kept(
                ("lattice", charge.hash, look.positive),
                partial(_lattice, shown.image, blue=look.positive == "blue"),
            )
    return None


def _shown_picture(look: MesoLook) -> str | None:
    # The picture the map draws: Density's and Outline's chosen one, the charge's lattice.
    if look.tool != "charge":
        return look.picture
    return None if look.layer in meso.LAYER_QUANTITIES else "lattice"


def _picture_words(model: MesoModel, identifier: str) -> tuple[str, str]:
    # The quantity and unit the picture's bar names, as the map's plane writes them.
    if identifier in IMAGE_BARS:
        return IMAGE_BARS[identifier]
    shown = model.charge_map()
    if shown is None:
        return identifier, ""
    return shown.quantity.replace("_", " ").capitalize(), unit_text(shown.units)


def _section(artefact: Artefact, picture: str) -> scenes.Grid:
    return scenes.grid_of(_picture(artefact, picture))


def _lattice(image: ImageModel, *, blue: bool) -> scenes.Grid:
    import numpy as np

    # Where the lattice carries no charge the canvas shows through, on either theme.
    values = np.where(np.asarray(image.values) == 0.0, np.nan, image.values)
    light = "diverging_r" if blue else "diverging"
    coloured = dataclasses.replace(image, values=values, palette=light)
    return scenes.grid_of(coloured, dark="diverging_dark_r" if blue else "diverging_dark")


def _editor(model: MesoModel) -> ProfileEditor:
    editor = model.editor()
    if editor is None:
        raise InvalidValueError(NO_EDIT)
    return editor


def _index(editor: ProfileEditor, index: object) -> int:
    if isinstance(index, bool) or not isinstance(index, int):
        raise InvalidValueError(f"A vertex is a whole number, not {index}.")
    count = len(editor.vertices)
    if not 0 <= index < count:
        raise InvalidValueError(f"The outline has {count} vertices: 0 ≤ index < {count}.")
    return index


def _row(key: object) -> int:
    # *Vertices*' row key is its vertex's index, as text.
    if isinstance(key, str) and key.isdigit():
        return int(key)
    raise InvalidValueError(f"A row of Vertices is keyed by its vertex's index, not {key}.")


def _float(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float | str):
        raise InvalidValueError(f"{label} is a number, not {value}.")
    try:
        number = float(value)
    except ValueError:
        raise InvalidValueError(f"{label} is a number, not {value}.") from None
    if not math.isfinite(number):
        raise InvalidValueError(f"{label} is a finite number, not {value}.")
    return number


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Meso has no tool {tool}.")
    return found


def _paths() -> frozenset[str]:
    return frozenset(path for tool in _suite_tools() for path in tool.fields)


def _run(start: int, end: int, count: int) -> tuple[int, ...]:
    # The vertices from ``start`` forward along the loop to ``end``, both kept.
    return tuple((start + k) % count for k in range((end - start) % count + 1))


def _span(chosen: int, index: int, count: int) -> tuple[int, ...]:
    # The run between two vertices the shorter way round the loop, ties forward.
    if (index - chosen) % count <= (chosen - index) % count:
        return _run(chosen, index, count)
    return _run(index, chosen, count)


def _runs(selected: Sequence[int], count: int) -> list[tuple[int, ...]]:
    # The selected vertices as runs along the loop, each in its forward order.
    marked = set(selected)
    if len(marked) == count:
        return [tuple(range(count))]
    runs = []
    for start in sorted(marked):
        if (start - 1) % count in marked:
            continue
        run = [start]
        while (run[-1] + 1) % count in marked:
            run.append((run[-1] + 1) % count)
        runs.append(tuple(run))
    return runs


def _boxed(editor: ProfileEditor, box_nm: object) -> tuple[int, ...]:
    # The vertices inside a box ``[r0, r1, z0, z1]`` in nm, its edges included.
    if not isinstance(box_nm, Sequence) or isinstance(box_nm, str) or len(box_nm) != 4:
        raise InvalidValueError("A box is four numbers in nm: r0, r1, z0 and z1.")
    r0, r1, z0, z1 = (_float(value, "A box's edge") for value in box_nm)
    (r_low, r_high), (z_low, z_high) = sorted((r0, r1)), sorted((z0, z1))
    return tuple(
        index
        for index, (r, z) in enumerate(editor.vertices)
        if r_low <= r <= r_high and z_low <= z <= z_high
    )
