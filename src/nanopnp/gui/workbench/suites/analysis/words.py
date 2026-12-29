"""The tree's nodes, the names of runs, cuts and probes, and what the other parts share."""

from __future__ import annotations

import functools
import math
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

from pydantic import BaseModel, ValidationError

from nanopnp.api.project.exports import DATA_FORMATS
from nanopnp.api.project.runs import DeletedStudy
from nanopnp.api.results import QuantityDifference, RunData, differences
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.quantities import FIELDS as QUANTITY_ROWS
from nanopnp.core.quantities import ion_label
from nanopnp.gui.web.analysis import (
    UNKNOWN_DEVIATIONS,
    AnalysisModel,
    field_title,
    recorded_name,
    swept_in,
    swept_units,
)
from nanopnp.gui.web.library import words_apart
from nanopnp.gui.web.numbers import typeset, with_unit
from nanopnp.gui.web.study import record_of
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.gui.workbench.notebooks import MARIMO_MISSING, marimo_installed
from nanopnp.io.case import said
from nanopnp.io.results import (
    BOUNDARY_OPACITY,
    DATASET_KEYS,
    ComparisonNode,
    Cut,
    DataNode,
    ExportLook,
    MapGroup,
    MaterialLook,
    PlotGroup,
    Probe,
    ResultsFile,
    RevolutionNode,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.post.fields import quantity_name
from nanopnp.sweep.collect import SweepCollectionError, read_members

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context

NAME = "analysis"
"""The plugin Analysis's front end reads and writes through."""

TOOLS: dict[str, str] = {
    "data": "Data",
    "definitions": "Definitions",
    "marks": "Probes and cuts",
    "quantities": "Quantities",
    "group": "Plot group",
}
"""Analysis's tools by their noun: each the form of one branch's nodes."""

BRANCHES: dict[str, tuple[str, str]] = {
    "data": ("Data", "data"),
    "definitions": ("Definitions", "definitions"),
    "marks": ("Probes and cuts", "marks"),
    "quantities": ("Quantities", "quantities"),
    "groups": ("Plot groups", "group"),
}
"""Each branch of the tree by its id: its title and the tool its nodes show."""
type _Drawn = Literal["map", "pair", "difference"]
"""The read that draws a map, whose scene names the reads of its marks and of its values."""
PERCENT = 100.0
"""A share in percent."""
FIGURES = 4
"""The significant figures of a value in a name."""
EVERY_FIGURE = 17
"""The figures at which no two unlike numbers read the same."""
MEASURED_SUFFIXES = (".csv", ".tsv", ".txt")
"""The suffixes a measured file's browser lists."""
MEASURED: dict[str, str] = {
    "x_column": "bias",
    "x_unit": "mV",
    "y_column": "current",
    "y_key": "current_A",
    "y_unit": "pA",
    "error_column": "",
    "error_unit": "pA",
}
"""A measured file's columns as a global group's form maps them until they are typed."""
EXPORTS: dict[str, dict[str, str]] = {
    "figure": {"pdf": "PDF", "svg": "SVG", "png": "PNG"},
    "width_mm": {"85": "85 mm", "175": "175 mm"},
    "dpi": {"300": "300 dpi", "600": "600 dpi"},
}
"""A saved figure's choices, by the part of a group's ``export`` each sets."""


def node_id(branch: str, key: str) -> str:
    """Return a node's id in the frame: ``analysis/<branch>:<key>``."""
    return f"{NAME}/{branch}:{key}"


def _parts(node: str) -> tuple[str, str]:
    head, colon, key = node.partition(":")
    branch = head.removeprefix(f"{NAME}/")
    if not colon or branch == head or branch not in BRANCHES:
        raise InvalidValueError(f"Analysis's tree has no node {node}.")
    return branch, key


def _relative(project: Project, run: Path) -> str:
    try:
        return run.relative_to(project.root).as_posix()
    except ValueError:
        return run.as_posix()


def _time_of(run: Path, layout: str = "%Y-%m-%d %H:%M:%S UTC") -> str:
    try:
        stamp = (run / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return ""
    return datetime.fromtimestamp(stamp, tz=UTC).strftime(layout)


def _number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value) if math.isfinite(value) else None


def _free(prefix: str, held: Sequence[str]) -> str:
    count = 1
    while f"{prefix}{count}" in held:
        count += 1
    return f"{prefix}{count}"


def _validated(results: ResultsFile, **lists: object) -> ResultsFile:
    # The whole file with some of its parts replaced, checked as a file read is; a refusal says
    # the first thing the file refuses in plain words.
    dumped = results.model_dump(by_alias=True)
    for key, value in lists.items():
        dumped[key] = [
            each.model_dump() if isinstance(each, BaseModel) else each
            for each in cast("list[object]", value)
        ]
    try:
        return ResultsFile.model_validate(dumped)
    except ValidationError as error:
        raise InvalidValueError(said(error.errors()[0])) from None


def _gone(study: str) -> str:
    return f"The study {study} is deleted."


def _own_runs(project: Project, gone: DeletedStudy) -> list[Path]:
    # A deleted study's runs less its sweeps' points, the newest first.
    own = set(gone.runs)
    return [run for run in project.runs.newest_first(gone.name, read=record_of) if run in own]


class _Run:
    """A run the tree lists: its folder, its study, its label and its sweep point, if one."""

    def __init__(self, folder: Path, study: str, label: str, *, point: bool = False) -> None:
        self.folder = folder
        self.study = study
        self.label = label
        self.point = point


def _node(  # noqa: PLR0913 - a node's parts, each a keyword of its own
    branch: str,
    key: str,
    label: str,
    icon: str,
    *,
    tool: str | None = "",
    mark: str | None = None,
    word: str | None = None,
    count: int | None = None,
    stale: str | None = None,
    actions: Sequence[Action] = (),
    nodes: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    found: dict[str, Any] = {"id": node_id(branch, key), "label": label, "icon": icon}
    own = f"{NAME}:{BRANCHES[branch][1]}" if tool == "" else tool
    if own is not None:
        found["tool"] = own
    if mark is not None:
        found["mark"] = mark
        found["word"] = word or ""
        if count is not None:
            found["count"] = count
    if stale is not None:
        found["stale"] = stale
    if actions:
        found["actions"] = [action.model_dump(mode="json", exclude_none=True) for action in actions]
    if nodes:
        found["nodes"] = list(nodes)
    return found


_VELOCITY_KEYS = frozenset(field.key for field in QUANTITY_ROWS if field.component is not None)


def _vector_name(key: str) -> str:
    # A vector drawn as arrows, as a reader names it: the velocity's stored key is no word.
    if key in _VELOCITY_KEYS:
        return "velocity u"
    species = key.removeprefix("j_").removesuffix("_A_m2")
    if key.startswith("j_") and key.endswith("_A_m2") and species:
        return f"{ion_label(species)} current density j"
    return quantity_name(key)


def _look_fields(
    path: str, title: str, look: MaterialLook, opacity: float, *, colour: bool
) -> list[FormField]:
    # A material's opacity, and its colour where the field does not map it: grey where empty.
    found = [
        FormField(
            id=f"{path}.opacity",
            label=f"{title}, opacity",
            kind="number",
            value=look.opacity,
            default=opacity,
            step=0.1,
            digits=2,
            resets=look.opacity != opacity,
            changed="value" if look.opacity != opacity else None,
        )
    ]
    if colour:
        found.append(
            FormField(
                id=f"{path}.colour",
                label=f"{title}, colour",
                kind="text",
                value=look.colour or "",
                hint="Blank: grey.",
                help="Type a colour as # and six hexadecimal digits, as #a0a0a0.",
                resets=look.colour is not None,
                changed="value" if look.colour is not None else None,
            )
        )
    return found


def _set_look(dumped: dict[str, Any], field: str, value: object) -> None:
    # A revolution's material or its boundary, as its form writes it: None resets the value.
    path, _, part = field.rpartition(".")
    if path == "boundary":
        held = dumped["boundary"]
    else:
        material = path.removeprefix("materials.")
        held = dumped["materials"].setdefault(material, MaterialLook().model_dump())
    if part == "opacity":
        default = BOUNDARY_OPACITY if path == "boundary" else 1.0
        held["opacity"] = default if value is None else _opacity(value)
    elif part == "colour":
        held["colour"] = (str(value).strip() or None) if value is not None else None
    else:
        raise InvalidValueError(f"A material has an opacity and a colour, not {part}.")
    if path != "boundary" and held == MaterialLook().model_dump():
        del dumped["materials"][path.removeprefix("materials.")]


def _opacity(value: object) -> float:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        number = math.nan
    if not 0.0 <= number <= 1.0:
        raise InvalidValueError(f"An opacity is from 0 to 1: 0 ≤ opacity ≤ 1. It is {value}.")
    return number


def _differs(look: Look, found: QuantityDifference) -> TableRow:
    # One number of two runs compared: both values, second less first, and its share of the
    # first's size. A species' current reads in a current's unit.
    key, _, species = found.key.partition(".")
    shown = "current_A" if key == "currents_A" else key
    label = f"{ion_label(species)} current" if species else recorded_name(key)
    first, second = (_valued(look, shown, value) for value in (found.first, found.second))
    number, unit = _in_unit(look, shown, found.difference, signed=True)
    share = (
        "the first is zero"
        if found.share is None
        else with_unit(f"{found.share * PERCENT:+.3g}".replace("-", "\u2212"), "%")
    )
    return TableRow(
        id=found.key,
        label=label,
        lines=[f"{first} and {second}: {with_unit(number, unit)}, {share}"],
    )


def _floor_of(look: Look, value: object, quantity: str) -> float | None:
    # A relative difference's floor typed in the quantity's display unit, held in SI; empty
    # takes the default.
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        number = math.nan
    if not (math.isfinite(number) and number > 0.0):
        raise InvalidValueError(
            f"A relative difference's floor is a number above zero: floor > 0. It is {value}."
        )
    return number / scenes.display_of(quantity, look)[1]


def _floor_field(look: Look, group: MapGroup) -> list[FormField]:
    # A relative difference's floor, in the quantity's display unit; empty takes the default.
    if group.view != "relative":
        return []
    unit, factor = scenes.display_of(group.quantity, look)
    held = group.relative_floor
    return [
        FormField(
            id="relative_floor",
            label="Floor",
            kind="number",
            value=None if held is None else held * factor,
            unit=unit or None,
            hint="Blank: a thousandth of the largest |first|.",
            help="Where |first| is under it, the difference is divided by it.",
            resets=held is not None,
            changed="value" if held is not None else None,
        )
    ]


def _set_export(dumped: dict[str, Any], part: str, value: object) -> None:
    # One of a group's saving choices: the figure's format, width and dots per inch, and the
    # data's format, empty for the kind's own.
    defaults = ExportLook().model_dump()
    if part not in defaults:
        raise InvalidValueError(f"A plot group's saving has no choice {part}.")
    if value is None or value == "":
        dumped["export"][part] = defaults[part]
    elif part in ("width_mm", "dpi"):
        try:
            dumped["export"][part] = int(str(value))
        except ValueError:
            raise InvalidValueError(
                f"{part.partition('_')[0].capitalize()} is a whole number, not {value}."
            ) from None
    else:
        dumped["export"][part] = str(value)


def _plot_group(results: ResultsFile, group: str) -> PlotGroup:
    found = next((each for each in results.plot_groups if each.id == group), None)
    if found is None:
        raise InvalidValueError(f"The results hold no plot group {group}.")
    return found


def _scripted_group(results: ResultsFile, group: str) -> PlotGroup:
    # A plot group a script or a notebook draws: any but one over a revolution (WB-122).
    found = _plot_group(results, group)
    if isinstance(found, MapGroup) and isinstance(_entry(results, found.data), RevolutionNode):
        raise InvalidValueError(
            "This plot is a 3D revolution, which no script draws. Use Save PNG on its view."
        )
    return found


def _export_section(group: PlotGroup) -> FormSection:
    # A group saved for a paper: the figure's format, width and dots per inch, the data's
    # format, and the two saves, each a command of the page, which saves the file it reads.
    look = group.export
    data = DATA_FORMATS["map" if isinstance(group, MapGroup) else "plot"]
    return FormSection(
        title="Export",
        fields=[
            FormField(
                id="export.figure",
                label="Figure",
                kind="choice",
                value=look.figure,
                choices=[Choice(value=v, label=w) for v, w in EXPORTS["figure"].items()],
            ),
            FormField(
                id="export.width_mm",
                label="Width",
                kind="choice",
                help="85 mm is a journal's column, 175 mm its page.",
                value=str(look.width_mm),
                choices=[Choice(value=v, label=w) for v, w in EXPORTS["width_mm"].items()],
            ),
            FormField(
                id="export.dpi",
                label="Resolution",
                kind="choice",
                value=str(look.dpi),
                choices=[Choice(value=v, label=w) for v, w in EXPORTS["dpi"].items()],
                held=None if look.figure == "png" else "A PDF and an SVG are drawn as vectors.",
            ),
            FormField(
                id="export.data",
                label="Data",
                kind="choice",
                value=look.data or data[0],
                choices=[Choice(value=v, label=v.upper()) for v in data],
            ),
        ],
        actions=[
            *(
                Action(
                    id=f"save-{kind}",
                    label=f"Save {kind}",
                    command=f"{NAME}:save",
                    args={"group": group.id, "kind": kind},
                )
                for kind in ("figure", "data")
            ),
            # The group as Python: a script on the clipboard, or a notebook in Marimo.
            Action(
                id="copy-python",
                label="Copy Python",
                symbol="python",
                command=f"{NAME}:copy-python",
                args={"group": group.id},
            ),
            Action(
                id="open-notebook",
                label="Open in Marimo",
                symbol="notebook",
                command=f"{NAME}:open-notebook",
                args={"group": group.id},
                held=None if marimo_installed() else MARIMO_MISSING,
            ),
        ],
    )


def _measured_fields(held: dict[str, str]) -> list[FormField]:
    # A measured file's columns, named by their headers, and the file itself, read by them.
    def text(ident: str, label: str, help: str | None = None, hint: str | None = None) -> FormField:
        return FormField(
            id=f"measured.{ident}",
            label=label,
            kind="text",
            value=held[ident],
            help=help,
            hint=hint,
            resets=held[ident] != MEASURED[ident],
            changed="value" if held[ident] != MEASURED[ident] else None,
        )

    return [
        text(
            "x_column",
            "Bias column",
            "The column's header. The bias is the trans side's less the cis.",
        ),
        text("x_unit", "Bias unit"),
        text("y_column", "Measured column", "The column's header."),
        FormField(
            id="measured.y_key",
            label="Measured quantity",
            kind="choice",
            value=held["y_key"],
            choices=[Choice(value=key, label=recorded_name(key)) for key in DATASET_KEYS[1:]],
        ),
        text("y_unit", "Measured unit"),
        text("error_column", "Error column", "The column's header.", "Blank: no error bars."),
        text("error_unit", "Error unit"),
        FormField(
            id="measured.file",
            label="Measured file",
            kind="file",
            value=None,
            accepts=list(MEASURED_SUFFIXES),
            help="A table with a header row, read by the columns above and copied into the "
            "project's inputs.",
        ),
    ]


def _draws(results: ResultsFile, group: PlotGroup) -> str:
    # How a group is drawn, which picks the views its node opens: a map over two runs compared
    # by its view, a relative difference as a difference, over a revolution in 3D; any other
    # group by its kind.
    if not isinstance(group, MapGroup):
        return group.kind
    node = next((each for each in results.data if each.id == group.data), None)
    if isinstance(node, ComparisonNode):
        view = group.view or "mirrored"
        return "difference" if view == "relative" else view
    return "revolved" if isinstance(node, RevolutionNode) else "map"


def _delete() -> Action:
    # It asks nothing first: the deletion is a step that Ctrl+Z takes back (WB-107).
    return Action(id="delete", label="Delete")


def _moves(keys: Sequence[str], key: str) -> list[Action]:
    at = list(keys).index(key)
    held_up = "It is first." if at == 0 else None
    held_down = "It is last." if at == len(keys) - 1 else None
    return [
        Action(id="up", label="Move up", held=held_up),
        Action(id="down", label="Move down", held=held_down),
        Action(id="remove", label="Remove"),
    ]


def _sweep_actions() -> list[Action]:
    return [
        Action(id="global", label="Plot current against bias"),
        Action(id="map", label="Plot map"),
    ]


def _selected(branch: str, key: str) -> dict[str, str]:
    # A write's answer selecting a node names its tool too: the frame's tree has not yet read the
    # node the write made, so it cannot find the tool by the node.
    noun = "group" if branch == "groups" else branch
    return {"select": node_id(branch, key), "tool": f"{NAME}:{noun}"}


def _noun(tool: str) -> str:
    noun = tool.removeprefix(f"{NAME}:")
    if noun == tool or noun not in TOOLS:
        raise InvalidValueError(f"Analysis has no tool {tool}.")
    return noun


def _entry(results: ResultsFile, key: str) -> DataNode:
    found = next((node for node in results.data if node.id == key), None)
    if found is None:
        raise InvalidValueError(f"The results hold no entry {key}.")
    return found


def _names(run: Path) -> dict[str, str]:
    try:
        return RunData.open(run).names()
    except (NanopnpError, ValueError):
        return {}


def _deviation_mark(project: Project, run: Path) -> tuple[str | None, str | None, int | None]:
    lines = AnalysisModel(project).deviations(run)
    if not lines:
        return None, None, None
    if lines == [UNKNOWN_DEVIATIONS]:
        return "warning", "Deviations unknown", None
    count = len(lines)
    return (
        "warning",
        f"{count} deviation{'' if count == 1 else 's'} from the validated model",
        count,
    )


def _run_words(look: Look, study: str, run: Path) -> str:
    record = held_record(run)
    bias = None if record is None else _number(record.quantities.get("bias_V"))
    return f"{study}, {'no bias' if bias is None else _valued(look, 'bias_V', bias)}"


def _in_unit(
    look: Look,
    key: str,
    value: float,
    *,
    signed: bool = False,
    units: Mapping[str, str] | None = None,
    figures: int = FIGURES,
) -> tuple[str, str]:
    # A value of a key in its display unit: its number, a true minus where negative, and its unit.
    # A variable's unit is the one of ``units``, its sweep's.
    symbol, factor = swept_in(look, key, units or {})
    number = f"{value * factor:{'+' if signed else ''}.{figures}g}".replace("-", "\u2212")
    return number, symbol


def _in_unit_apart(look: Look, key: str, one: float, two: float) -> tuple[str, str, str]:
    # Two values of a key in its display unit, a bias signed, in the figures that tell unlike ones
    # apart: their two numbers and their unit.
    signed = key.rpartition(".")[2] == "bias_V"
    for figures in range(FIGURES, EVERY_FIGURE + 1):
        first, unit = _in_unit(look, key, one, signed=signed, figures=figures)
        second, _ = _in_unit(look, key, two, signed=signed, figures=figures)
        if first != second or one == two:
            break
    return first, second, unit


def _valued(look: Look, key: str, value: float, units: Mapping[str, str] | None = None) -> str:
    # A bias reads +50 mV, signed; another value 1.5 nA.
    signed = key.rpartition(".")[2] == "bias_V"
    return with_unit(*_in_unit(look, key, value, signed=signed, units=units))


def _assigned(look: Look, path: str, value: object, units: Mapping[str, str]) -> str:
    # A sweep's value of a case path as a name reads it: a bias alone, else its quantity's name.
    key = path.rsplit(".", 1)[-1]
    number = _number(value)
    if number is None:
        return f"{recorded_name(key)} {_said(value)}"
    said = _valued(look, path, number, units)
    return said if key == "bias_V" else f"{recorded_name(key)} {said}"


def _swept_axes(sweep: Path) -> dict[str, list[float]]:
    # Each case path a sweep's points vary, with the numbers they take, in their order.
    try:
        members = read_members(sweep)
    except SweepCollectionError:
        return {}
    taken: dict[str, list[float]] = {}
    for member in members:
        for path, value in member.assignments.items():
            number = _number(value)
            if number is not None:
                taken.setdefault(path, []).append(number)
    return {path: values for path, values in taken.items() if len(set(values)) > 1}


def _sweep_words(look: Look, study: str, sweep: Path) -> str:
    # A sweep named by its study and each axis's range: charged-tube, bias -50 to +50 mV.
    axes, units = _swept_axes(sweep), swept_units(sweep)
    parts = []
    for path, values in axes.items():
        key = path.rsplit(".", 1)[-1]
        signed = key == "bias_V"
        low, unit = _in_unit(look, path, min(values), signed=signed, units=units)
        high, _ = _in_unit(look, path, max(values), signed=signed, units=units)
        parts.append(f"{recorded_name(key)} {low} to {with_unit(high, unit)}")
    said = ", ".join(parts) or f"sweep {sweep.name}"
    return f"{study}, {said}" if study else said


def _sweep_study(project: Project, sweep: Path) -> str:
    # The study whose sweep a folder is, a deleted one with its runs kept too; "" where none is.
    held = sweep.resolve()
    for study in project.items("study"):
        if any(each.resolve() == held for each in project.runs.sweeps(study)):
            return study
    for gone in project.runs.deleted(read=record_of):
        if any(each.resolve() == held for each in gone.sweeps):
            return gone.name
    return ""


def _initial(words: str) -> str:
    # The words with their first letter raised alone: str.capitalize would lower "Na" and "SO4".
    return words[:1].upper() + words[1:]


def _along(cut: Cut) -> str:
    # Where a line runs, in words: along the axis, or along z at r = 2 nm.
    if cut.label:
        return f"along {cut.label}"
    if cut.axis == "points":
        return f"from {_ends_words(cut)}"
    if cut.axis == "r":
        return "along axis" if cut.at_nm == 0.0 else f"along z at {_placed('r', cut.at_nm)}"
    return f"along r at {_placed('z', cut.at_nm)}"


def _placed(axis: str, at_nm: float | None) -> str:
    # A place on an axis, r = 2 nm, which no line breaks within.
    return f"{axis}\u00a0=\u00a0{with_unit(typeset(f'{at_nm:.4g}'), 'nm')}"


def _ends_words(cut: Cut) -> str:
    # A two-point cut's ends in words: (r, z) = (0, -3) to (1, 3) nm.
    first, second = cut.ends_nm or ((0.0, 0.0), (0.0, 0.0))
    said = f"(r, z) = ({first[0]:.4g}, {first[1]:.4g}) to ({second[0]:.4g}, {second[1]:.4g})"
    return with_unit(said.replace("-", "\u2212"), "nm")


def _points(project: Project, look: Look, study: str, sweep: Path) -> list[_Run]:
    try:
        members = read_members(sweep)
    except SweepCollectionError:
        return []
    found, units = [], swept_units(sweep)
    for member in members:
        if member.directory is None:
            continue
        values = ", ".join(
            _assigned(look, path, value, units) for path, value in member.assignments.items()
        )
        folder = project.runs.member(sweep, member.directory, read=record_of)
        found.append(
            _Run(folder, study, f"{study}, {values or f'point {member.index + 1}'}", point=True)
        )
    return found


def _told_apart(runs: list[_Run]) -> None:
    # Two runs of one name are told apart by their time of day, and by their date where that ties.
    tied = _tied(runs)
    stems = {id(run): run.label for run in tied}
    for layout in ("%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        if not tied:
            return
        for run in tied:
            run.label = f"{stems[id(run)]}, {_time_of(run.folder, layout)}"
        tied = _tied(tied)


def _tied(runs: list[_Run]) -> list[_Run]:
    counts = Counter(run.label for run in runs)
    return [run for run in runs if counts[run.label] > 1]


def _case_differences(one: RunData, two: RunData) -> list[tuple[str, object, object]]:
    # What parts two runs' cases, less the name a case is given, which no solve reads.
    return [each for each in differences(one, two) if each[0] != "name"]


def _both(look: Look, path: str, one: object, two: object) -> list[str]:
    # Two runs' values of one case path, each with its unit and told apart: a bias +50 mV, signed.
    a, b = _number(one), _number(two)
    if path.endswith("bias_V") and a is not None and b is not None:
        first, second, unit = _in_unit_apart(look, path, a, b)
        return [with_unit(first, unit), with_unit(second, unit)]
    return words_apart(look, path, one, two)


def _compared(project: Project, look: Look, node: ComparisonNode) -> str:
    try:
        found = _case_differences(
            RunData.open(project.root / node.runs[0]), RunData.open(project.root / node.runs[1])
        )
    except (NanopnpError, ValueError):
        return f"{node.id}, two runs compared"
    if not found:
        return f"{node.id}, two equal cases"
    # The difference a reader looks for first: the bias, else the first in a number, else the first.
    numeric = [
        each for each in found if _number(each[1]) is not None and _number(each[2]) is not None
    ]
    path, first, second = next(
        (each for each in numeric if each[0].endswith("bias_V")),
        numeric[0] if numeric else found[0],
    )
    key = path.rsplit(".", 1)[-1]
    a, b = _number(first), _number(second)
    if a is not None and b is not None:
        low, high, unit = _in_unit_apart(look, key, a, b)
        said = f"{recorded_name(key)} {low} or {with_unit(high, unit)}"
    else:
        said = f"{recorded_name(key)} {_said(first)} or {_said(second)}"
    others = len(found) - 1
    if others:
        said += f", and {others} more difference{'' if others == 1 else 's'}"
    return said


def _said(value: object) -> str:
    if isinstance(value, int | float) and not isinstance(value, bool):
        return typeset(f"{value:.6g}" if isinstance(value, float) else str(value))
    if value is None:
        return "unset"
    if isinstance(value, list | tuple):
        return listed_words([_said(each) for each in value])
    return str(value)


def _headed(look: Look, quantity: str, names: dict[str, str]) -> str:
    # A column's head: the field's name, with its display unit where it has one.
    unit = scenes.display_of(quantity, look)[0]
    title = field_title(quantity, names)
    return f"{title} ({unit})" if unit else title


def _halved(results: ResultsFile, group: MapGroup, side: str, drawn: _Drawn) -> bool:
    # Whether the read ``drawn`` draws the group's two runs as the halves of one mirrored map.
    return (
        drawn == "pair"
        and not side
        and group.view != "side_by_side"
        and any(isinstance(node, ComparisonNode) for node in results.data if node.id == group.data)
    )


def _places(probes: Sequence[Probe]) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    r = np.array([probe.r_nm for probe in probes], dtype=np.float64)
    return r, np.array([probe.z_nm for probe in probes], dtype=np.float64)


def _probe_label(probe: Probe) -> str:
    return (
        probe.label or f"Probe {probe.id} at {_placed('r', probe.r_nm)}, {_placed('z', probe.z_nm)}"
    )


def _cut_label(cut: Cut) -> str:
    if cut.axis == "points":
        return cut.label or f"Cut {cut.id}, {_ends_words(cut)}"
    return cut.label or f"Cut {cut.id}, {_placed(cut.axis, cut.at_nm)}"


def _info(ident: str, lines: list[str]) -> FormNote:
    return FormNote(id=ident, tone="info", lines=lines)


def _shown(ident: str, label: str, value: str, held: str) -> FormField:
    return FormField(
        id=ident,
        label=label,
        kind="text",
        value=value,
        held=held,
    )


def _facts(rows: Sequence[tuple[str, str]]) -> FormTable:
    # What is read from a run or an entry and not set here: text, not boxes.
    return FormTable(
        id="about",
        title="About",
        rows=[
            TableRow(id=label.lower(), label=label, lines=[value or "unknown"])
            for label, value in rows
        ],
        empty="Nothing is known yet.",
    )


def _checks(
    prefix: str,
    title: str,
    offered: Sequence[str],
    checked: Sequence[str],
    names: dict[str, str] | None = None,
) -> FormTable:
    every = [*checked, *(each for each in offered if each not in checked)]
    return FormTable(
        id=prefix,
        title=title,
        rows=[
            TableRow(
                id=f"{prefix}:{each}",
                label=recorded_name(each)
                if prefix == "quantities"
                else (names or {}).get(each, each),
                pressed=each in checked,
                actions=[Action(id=f"{prefix}:{each}", label="Show or hide")],
            )
            for each in every
        ],
        empty="Nothing to choose yet.",
    )


def _label(value: object) -> str | None:
    return (str(value).strip() or None) if value else None


def _finite(value: object, what: str) -> float:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        number = math.nan
    if not math.isfinite(number):
        raise InvalidValueError(f"{what} is a finite number in nm, not {value}.")
    return number


def _kind_word(node: DataNode) -> str:
    # An entry's kind as a step names it: Run, Sweep, Comparison or Revolution.
    return node.kind.capitalize()


def _noted(drawn: Arrays, note: str) -> Arrays:
    # A map's head with a note of its own after the scene's.
    head = dict(drawn.head)
    head["notes"] = [*cast("list[str]", head["notes"]), note]
    return Arrays(head=head, arrays=drawn.arrays)


def _python_commands(group: str) -> list[dict[str, Any]]:
    # A plot group's Python as its view's strip offers it, icons alone (WB-122): the form's
    # *Export* offers the same two with their words.
    return [
        scenes.SceneCommand(
            id="copy-python",
            label="Copy Python",
            icon="python",
            command=f"{NAME}:copy-python",
            args={"group": group},
            hint="a script that draws this plot",
        ).model_dump(mode="json"),
        scenes.SceneCommand(
            id="open-notebook",
            label="Open in Marimo",
            icon="notebook",
            command=f"{NAME}:open-notebook",
            args={"group": group},
            hint="a notebook of this plot, in a new tab",
        ).model_dump(mode="json"),
    ]


def _pythoned(read: Callable[..., Any]) -> Callable[..., Any]:
    # A plot group's read whose scene carries its Python's commands for the view's strip.
    @functools.wraps(read)
    def scene(context: Context, group: str, **view: str) -> object:
        drawn = read(context, group, **view)
        commands = _python_commands(group)
        if isinstance(drawn, Arrays):
            return Arrays(head={**drawn.head, "commands": commands}, arrays=drawn.arrays)
        if isinstance(drawn, dict):
            return {**drawn, "commands": commands}
        return drawn

    return scene


def _chosen(drawn: Arrays, choosers: list[Any]) -> Arrays:
    # A map's head with the choices its view's strip draws.
    return Arrays(head={**drawn.head, "choosers": choosers}, arrays=drawn.arrays)


def _titled(drawn: Arrays, run: str) -> Arrays:
    # A map of one run of several names the run after its field.
    head = dict(drawn.head)
    head["title"] = f"{head['title']}, {run}"
    return Arrays(head=head, arrays=drawn.arrays)
