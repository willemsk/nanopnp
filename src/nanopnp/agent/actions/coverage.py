"""The library's calls on a project that no action stands on, each with its reason."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Literal

Reason = Literal[
    "solves",
    "reaches another host",
    "no written form",
    "not of the served project",
    "reached through another action",
]
"""Why no action stands on a call.

``solves``: it starts a solve or a build, which takes the user's yes. ``no written form``: it takes
or returns what no plain data gives, such as a function, a case, arrays or a figure. ``not of the
served project``: it opens, makes or takes away a project as a whole.
"""

NOT_OFFERED: Mapping[str, Reason] = {
    "Project.create": "not of the served project",
    "Project.discard": "not of the served project",
    "Project.open": "not of the served project",
    "Project.reload": "not of the served project",
    "Project.identity": "reached through another action",
    "Project.name": "reached through another action",
    "Project.reads_back": "reached through another action",
    "Project.root": "reached through another action",
    "Project.session": "solves",
    "ProjectInputs.fetch": "reaches another host",
    "ProjectInputs.path_for": "reached through another action",
    "ProjectModels.build_case": "no written form",
    "ProjectModels.charge_case": "no written form",
    "ProjectModels.impacts": "reached through another action",
    "ProjectModels.name_structure": "no written form",
    "ProjectModels.physics_case": "no written form",
    "ProjectResults.data": "no written form",
    "ProjectResults.dataset": "no written form",
    "ProjectResults.definitions": "no written form",
    "ProjectResults.fields": "no written form",
    "ProjectResults.figure": "no written form",
    "ProjectResults.mesh": "no written form",
    "ProjectResults.notebook": "reached through another action",
    "ProjectResults.residuals": "no written form",
    "ProjectResults.root": "reached through another action",
    "ProjectResults.runs_of": "reached through another action",
    "ProjectResults.scale_of": "reached through another action",
    "ProjectResults.section_currents": "no written form",
    "ProjectResults.values": "no written form",
    "ProjectResults.wrote": "reached through another action",
    "ProjectRuns.is_study": "reached through another action",
    "ProjectRuns.kept_of": "reached through another action",
    "ProjectRuns.member": "reached through another action",
    "ProjectRuns.of": "reached through another action",
    "ProjectRuns.rebuild": "solves",
    "ProjectRuns.rebuild_apart": "solves",
    "ProjectRuns.refuse_deleted": "reached through another action",
    "ProjectRuns.remove_deleted": "reached through another action",
    "ProjectRuns.stage_times": "reached through another action",
    "ProjectRuns.stale": "reached through another action",
    "ProjectRuns.staleness": "reached through another action",
    "ProjectRuns.standing": "reached through another action",
    "ProjectStorage.kept": "reached through another action",
    "ProjectStudies.agreed_key": "reached through another action",
    "ProjectStudies.ladder_off": "reached through another action",
    "ProjectStudies.run": "solves",
}
"""Each public call of a project and of its parts that no action's ``calls`` names."""
