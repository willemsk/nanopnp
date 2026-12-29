"""What the results file's entries are named, grouped and stamped by."""

from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import NanopnpError
from nanopnp.io.results import (
    DataNode,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MapLayers,
    PlotGroup,
    ResultsFile,
    RunNode,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.physics.registry import declaration
from nanopnp.post.outputs import OUTPUTS, provided

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.post.fields import SolutionFields


FileStamp = tuple[int, int]
# A file's time in ns and its size in bytes.

SHOWN = "shown"
"""The id of the run entry Analysis shows: a project's defaults follow the project's newest run."""


def _extended(results: ResultsFile, data: list[DataNode], groups: list[PlotGroup]) -> ResultsFile:
    # The whole file with its two lists replaced, checked as a file read is: its probes and cuts
    # are what its line and point groups name.
    return ResultsFile.model_validate(
        {
            **results.model_dump(by_alias=True),
            "data": [node.model_dump() for node in data],
            "plot_groups": [group.model_dump() for group in groups],
        }
    )


def _shown_taken(results: ResultsFile | None) -> DataNode | None:
    # The entry that holds the shown run's id and is no run.
    held = None if results is None else _entry_named(results.data, SHOWN)
    return None if isinstance(held, RunNode) else held


def _entry_named(data: list[DataNode], name: str) -> DataNode | None:
    return next((node for node in data if node.id == name), None)


def _free_id(data: list[DataNode], groups: list[PlotGroup], first: str) -> str:
    # The first of first, first-2, first-3, … that neither an entry nor a group holds.
    held = {node.id for node in data} | {group.id for group in groups}
    count = 1
    while (name := first if count == 1 else f"{first}-{count}") in held:
        count += 1
    return name


def _renamed(group: PlotGroup, old: str, new: str) -> PlotGroup:
    # A group naming an entry renamed names it by its new id; a map of the entry's own id takes
    # the new id too, as a comparison's group does.
    update: dict[str, object] = {}
    if isinstance(group.data, list):
        if old in group.data:
            update["data"] = [new if each == old else each for each in group.data]
    elif group.data == old:
        update["data"] = new
        if group.id == old and isinstance(group, MapGroup):
            update["id"] = new
    return group.model_copy(update=update) if update else group


def _default_groups(fields: SolutionFields, biased: list[str]) -> list[PlotGroup]:
    # A map of each field the run's model declares, the line along the axis, and the current
    # against the bias where a sweep varies it.
    try:
        offered = [OUTPUTS.get(name).needs for name in provided(declaration(fields.model))]
    except NanopnpError:
        # A model no longer registered, its plugin gone, still has its potential drawn.
        offered = []
    groups: list[PlotGroup] = [MapGroup(id="potential", data=SHOWN, quantity="potential")]
    if any("transport" in needs for needs in offered):
        groups += [MapGroup(id=_id_of(key), data=SHOWN, quantity=key) for key in fields.bulk_mol_m3]
    if any("flow" in needs for needs in offered) and "u_m_s" in fields.fluid[2]:
        groups.append(
            MapGroup(id="u_z", data=SHOWN, quantity="u_z", layers=MapLayers(arrows="u_m_s"))
        )
    groups.append(LineGroup(id="axial", data=SHOWN, cut="axis"))
    if biased:
        groups.append(GlobalGroup(id="current-bias", data=biased))
    return groups


def _id_of(key: str) -> str:
    # A quantity's key as an id: each character a name cannot hold made '-'.
    return re.sub(r"[^A-Za-z0-9._-]", "-", key)[:64]


def _stamp(path: Path) -> FileStamp | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return stat.st_mtime_ns, stat.st_size


def _written(run: Path) -> float:
    try:
        return (run / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return 0.0


def _quantified(run: Path) -> bool:
    # A walk stopped before its quantities holds no fields to evaluate.
    record = held_record(run)
    return record is not None and any(stage.name == "qoi" for stage in record.stages)


def _closure(name: str, uses: Mapping[str, frozenset[str]]) -> set[str]:
    # The name and every name it reads, directly or through another.
    found = {name}
    waiting = [name]
    while waiting:
        for used in uses.get(waiting.pop(), frozenset()):
            if used not in found:
                found.add(used)
                waiting.append(used)
    return found
