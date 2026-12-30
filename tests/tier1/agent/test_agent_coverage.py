"""Each call of the library on a project, against the actions and the calls left out (VER-139)."""

from __future__ import annotations

import inspect
from collections.abc import Iterable, Mapping
from pathlib import Path

from nanopnp.agent.actions import ACTIONS
from nanopnp.agent.actions.coverage import NOT_OFFERED
from nanopnp.api import project
from nanopnp.api.project import Project

PARTS: tuple[type, ...] = (
    Project,
    project.ProjectInputs,
    project.ProjectModels,
    project.ProjectStudies,
    project.ProjectLibrary,
    project.ProjectRuns,
    project.ProjectResults,
    project.ProjectStorage,
    project.ProjectWindow,
    project.ProjectPluginItems,
)


def _public(classes: Iterable[type]) -> set[str]:
    return {
        f"{each.__name__}.{name}"
        for each in classes
        for name, _ in inspect.getmembers(each)
        if not name.startswith("_")
    }


def _offered() -> set[str]:
    # A case is read by its own class, which is no part of a project.
    calls = {call for action in ACTIONS.values() for call in action.calls}
    return {call for call in calls if call.partition(".")[0] != "Case"}


def _faults(public: set[str], offered: set[str], left_out: Mapping[str, str]) -> list[str]:
    return [
        *(f"{call} has no place" for call in sorted(public - offered - left_out.keys())),
        *(f"{call} is no call" for call in sorted((offered | left_out.keys()) - public)),
        *(f"{call} has two places" for call in sorted(offered & left_out.keys())),
    ]


def test_ver139_a_each_part_of_a_project_is_among_the_classes_read(
    tmp_path: Path,
) -> None:
    made = Project.create(tmp_path / "project")
    held = {type(part) for name, part in vars(made).items() if not name.startswith("_")}
    assert held == set(PARTS) - {Project}


def test_ver139_a_each_public_call_is_an_actions_or_is_left_out_with_its_reason() -> None:
    assert _faults(_public(PARTS), _offered(), NOT_OFFERED) == []
    for call, reason in {
        "Project.session": "no written form",
        "ProjectInputs.fetch": "reaches another host",
        "ProjectModels.name_structure": "no written form",
        "ProjectRuns.remove_deleted": "reached through another action",
    }.items():
        assert NOT_OFFERED[call] == reason, call
    # What starts a solve stands under the two actions that ask the user first, and no other.
    solving = {"ProjectStudies.run", "ProjectRuns.rebuild_apart"}
    asking = {name for name, action in ACTIONS.items() if solving & set(action.calls)}
    assert solving <= _offered()
    assert asking == {name for name, action in ACTIONS.items() if action.kind == "solve"}
    assert asking == {name for name, action in ACTIONS.items() if action.propose is not None}
    whole = {call for call, reason in NOT_OFFERED.items() if reason == "not of the served project"}
    assert whole == {"Project.open", "Project.reload", "Project.create", "Project.discard"}


def test_ver139_a_a_call_that_the_library_gains_is_named_until_it_has_a_place() -> None:
    planted = type("ProjectStorage", (project.ProjectStorage,), {"shrink": lambda self: None})
    parts = [planted if part is project.ProjectStorage else part for part in PARTS]
    offered = _offered()
    assert _faults(_public(parts), offered, NOT_OFFERED) == ["ProjectStorage.shrink has no place"]

    # The other two faults: a place for a call that is gone, and two places for one.
    public = _public(PARTS)
    gone = {**NOT_OFFERED, "ProjectRuns.lost": "no written form"}
    assert _faults(public, offered, gone) == ["ProjectRuns.lost is no call"]
    twice = {**NOT_OFFERED, "ProjectStorage.clean": "no written form"}
    assert _faults(public, offered, twice) == ["ProjectStorage.clean has two places"]
