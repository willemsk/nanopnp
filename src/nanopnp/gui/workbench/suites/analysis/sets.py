"""What a form's field writes: an entry, a definition, a mark, a quantity or a plot group."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

from pydantic import ValidationError

from nanopnp.api.project.results import SHOWN
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.errors import listed as listed_words
from nanopnp.gui.web.analysis import recorded_name
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.words import (
    _entry,
    _finite,
    _floor_of,
    _kind_word,
    _label,
    _said,
    _set_export,
    _set_look,
    _validated,
)
from nanopnp.io.case import said
from nanopnp.io.results import ComparisonNode, Cut, MapGroup, PlotGroup, ResultsFile
from nanopnp.io.variables import Variable
from nanopnp.plot.data import pore_window

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project

TWO_ENDS = "runs between two points: drag its ends on the map, or type them in its form."
END_FIELDS: dict[str, tuple[int, int]] = {
    "end1_r_nm": (0, 0),
    "end1_z_nm": (0, 1),
    "end2_r_nm": (1, 0),
    "end2_z_nm": (1, 1),
}
"""A two-point cut's form's fields, each an end's index and its axis, 0 for r and 1 for z."""
CUT_REACH_NM = 5.0
"""How far a cut turned into one between two points reaches where no run is shown."""
LAYERS = ("surface", "contours", "outline")
TWO_RUNS: dict[str, str] = {
    "mirrored": "Mirrored",
    "side_by_side": "Side by side",
    "difference": "Difference",
    "relative": "Relative difference",
}
"""The four ways a map draws two runs compared, by the value its group holds."""
MEASURES = {"average": "Average", "integral": "Integral"}
"""What a section plot reads over each section, by the value its group holds."""


def _set_said(
    results: ResultsFile, noun: str, key: str, field: str | None, action: str | None
) -> str:
    # The undo step a form's write makes, named by what it does to which node.
    if noun == "data":
        return f"{_kind_word(_entry(results, key))} {key} changed"
    if noun == "definitions":
        return f"Definition {key} changed"
    if noun == "marks":
        kind, _, ident = key.partition("/")
        verb = "changed" if field == "label" else "moved"
        return f"{kind.capitalize()} {ident} {verb}"
    if noun == "quantities":
        quantity = (action or "").partition(":")[2]
        verb = "hidden" if quantity in results.quantities else "shown"
        return f"Quantity {recorded_name(quantity or key)} {verb}"
    return f"Plot group {key.partition('/')[2]} changed"


def _set_data(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    if field != "label":
        raise InvalidValueError(f"A data entry has no value {field}.")
    node = _entry(results, key)
    label = str(value).strip() if value else None
    data = [
        each.model_copy(update={"label": label}) if each is node else each for each in results.data
    ]
    return _validated(results, data=data)


def _set_definition(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> None:
    held = results.definitions.own.get(key)
    if held is None:
        raise InvalidValueError(f"The results hold no definition {key}.")
    if field == "expression":
        text = "0" if value is None else str(value).strip()
        try:
            number: float | None = float(text)
        except ValueError:
            number = None
        made = (
            Variable(value=number, unit=held.unit)
            if number is not None and math.isfinite(number)
            else Variable(expression=text, unit=held.unit)
        )
    elif field == "unit":
        made = held.model_copy(update={"unit": str(value or "1")})
        made = Variable.model_validate(made.model_dump())
    else:
        raise InvalidValueError(f"A definition has no value {field}.")
    project.results.set_definition(key, made)


def _set_mark(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    kind, _, ident = key.partition("/")
    if kind == "probe":
        probes = list(results.probes)
        at = next((k for k, p in enumerate(probes) if p.id == ident), None)
        if at is None or field not in ("label", "r_nm", "z_nm"):
            raise InvalidValueError(f"The probe {ident} has no value {field}.")
        moved: dict[str, object]
        if field == "label":
            moved = {"label": _label(value)}
        else:
            number = _finite(value, f"A probe's {field[0]}")
            # As a place on a map is: at -r, a mirrored map would mark each run on the other's half.
            moved = {field: abs(number) if field == "r_nm" else number}
        probes[at] = probes[at].model_copy(update=moved)
        return _validated(results, probes=probes)
    if kind == "cut":
        cuts = list(results.cuts)
        at = next((k for k, c in enumerate(cuts) if c.id == ident), None)
        if at is None or field not in ("label", "axis", "at_nm", *END_FIELDS):
            raise InvalidValueError(f"The cut {ident} has no value {field}.")
        cut = cuts[at]
        if field == "label":
            update: dict[str, object] = {"label": _label(value)}
        elif cut.ends_nm is not None:
            if field not in END_FIELDS:
                raise InvalidValueError(f"The cut {ident} {TWO_ENDS}")
            end, axis = END_FIELDS[field]
            ends = [list(each) for each in cut.ends_nm]
            typed = _finite(value, f"An end's {'rz'[axis]}")
            ends[end][axis] = abs(typed) if axis == 0 else typed
            update = {"ends_nm": [tuple(each) for each in ends]}
        elif field == "axis" and value == "points":
            update = {"axis": "points", "at_nm": None, "ends_nm": _ends_across(project, cut)}
        elif field == "axis":
            update = {"axis": value, "at_nm": _cut_at(value, cut.at_nm)}
        elif field == "at_nm":
            update = {"at_nm": _cut_at(cut.axis, value)}
        else:
            raise InvalidValueError(f"The cut {ident} runs along r or z: it has no ends.")
        cuts[at] = _cut_checked({**cut.model_dump(), **update})
        return _validated(results, cuts=cuts)
    raise InvalidValueError(f"Analysis's tree has no mark {key}.")


def _cut_at(axis: object, value: object) -> float:
    # Along z at -r neither run has a field: the cut is held at |r|, as a probe is.
    at = _finite(value, "A cut's position")
    return abs(at) if axis == "r" else at


def _cut_checked(dumped: dict[str, Any]) -> Cut:
    # A cut as the file reads it; a refusal says the first thing it refuses in plain words.
    try:
        return Cut.model_validate(dumped)
    except ValidationError as error:
        raise InvalidValueError(said(error.errors()[0])) from None


def _ends_across(project: Project, cut: Cut) -> list[tuple[float, float]]:
    # A cut along r or z turned into one between two points keeps its line, its ends at the
    # shown run's close-up of the pore, or 5 nm out where no run is shown.
    reach_r = reach_z = CUT_REACH_NM
    try:
        runs = project.results.runs_of(SHOWN)
        if runs:
            _, reach_r, _, reach_z = pore_window(_AnalysisRead.fields(project, runs[0]))
    except NanopnpError:
        pass
    at = cut.at_nm or 0.0
    if cut.axis == "r":
        return [(at, -reach_z), (at, reach_z)]
    return [(0.0, at), (reach_r, at)]


def _set_quantities(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    shown = list(results.quantities)
    word, _, quantity = (action or "").partition(":")
    if word != "quantities" or not quantity:
        raise InvalidValueError("A quantity is checked or unchecked in the list.")
    shown = [q for q in shown if q != quantity] if quantity in shown else [*shown, quantity]
    return results.model_copy(update={"quantities": shown})


def _set_group(
    look: Look,
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    ident = key.partition("/")[2]
    groups = list(results.plot_groups)
    at = next((k for k, g in enumerate(groups) if g.id == ident), None)
    if at is None:
        raise InvalidValueError(f"The results hold no plot group {ident}.")
    dumped = groups[at].model_dump()
    if action is not None:
        part, _, chosen = action.partition(":")
        listed_part = {"quantities": "quantities", "data": "data", "probe": "probes"}.get(part)
        held = dumped.get(listed_part or "")
        if listed_part is None or not isinstance(held, list):
            raise InvalidValueError(f"A plot group has no action {action}.")
        dumped[listed_part] = (
            [x for x in held if x != chosen] if chosen in held else [*held, chosen]
        )
    elif field == "label":
        dumped["label"] = _label(value)
    elif field is not None and field.startswith("layers."):
        part = field.removeprefix("layers.")
        if part in ("arrows", "streamlines"):
            dumped["layers"][part] = str(value) if value else None
        elif part in LAYERS:
            dumped["layers"][part] = bool(value) if value is not None else True
        else:
            raise InvalidValueError(f"A map has no layer {part}.")
    elif (
        field is not None and field.startswith(("materials.", "boundary.")) and "boundary" in dumped
    ):
        _set_look(dumped, field, value)
    elif field is not None and _plotted(field) in dumped:
        _set_plotted(look, dumped, field, value)
    elif field == "view" and "view" in dumped:
        if value not in TWO_RUNS:
            raise InvalidValueError(
                f"Two runs are drawn {listed_words(list(TWO_RUNS.values()), 'or').lower()}, "
                f"not {_said(value)}."
            )
        dumped["view"] = value
    elif field in ("data", "quantity", "scale", "cut", "mesh") and field in dumped:
        defaults = {"quantity": "potential", "scale": "linear", "mesh": False}
        dumped[field] = value if value is not None else defaults.get(field, dumped[field])
        if field == "data" and "view" in dumped:
            # A map over two runs compared draws them as its view says, and any other map has none.
            compared = isinstance(
                next((node for node in results.data if node.id == dumped["data"]), None),
                ComparisonNode,
            )
            dumped["view"] = (dumped["view"] or "mirrored") if compared else None
    else:
        raise InvalidValueError(f"The plot group {ident} has no value {field}.")
    _forget_ends(dumped, groups[at])
    try:
        groups[at] = type(groups[at]).model_validate(dumped)
    except ValidationError as error:
        raise InvalidValueError(said(error.errors()[0])) from None
    return _validated(results, plot_groups=groups)


def _forget_ends(dumped: dict[str, Any], was: PlotGroup) -> None:
    # A map's range and floor are in SI of the quantity they were set for, and a relative
    # difference's range is a fraction: neither carries over to what the map now draws.
    if not isinstance(was, MapGroup):
        return
    if dumped["quantity"] != was.quantity:
        dumped.update(range=None, relative_floor=None)
    elif (dumped["view"] == "relative") != (was.view == "relative"):
        dumped["range"] = None


def _plotted(field: str) -> str:
    # The key of a group's file that ``_set_plotted`` sets for ``field``; "" for none.
    if field.startswith("export."):
        return "export"
    return field if field in ("relative_floor", "measure", "current", "residuals") else ""


def _set_plotted(look: Look, dumped: dict[str, Any], field: str, value: object) -> None:
    # A saved figure's and data's choices, a relative difference's floor, a section plot's
    # measure and current, and a global plot's residuals; None resets each.
    if field.startswith("export."):
        _set_export(dumped, field.removeprefix("export."), value)
        return
    if field == "relative_floor":
        dumped[field] = _floor_of(look, value, dumped["quantity"])
        return
    if field != "measure":
        dumped[field] = bool(value) if value is not None else field == "residuals"
        return
    if value is not None and value not in MEASURES:
        raise InvalidValueError(
            f"A section plot reads an average or an integral, not {_said(value)}."
        )
    dumped["measure"] = value or "average"
