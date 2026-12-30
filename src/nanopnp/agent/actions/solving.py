"""The actions that start a solve once the user has said yes, follow it and stop it."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from pydantic import Field

from nanopnp.agent.actions.base import Action, Answer, Arguments
from nanopnp.agent.actions.project import RUN, STUDY
from nanopnp.agent.budget import read_budget
from nanopnp.agent.proposal import Proposal, propose
from nanopnp.agent.requests import answered, read_answers, read_requests, waiting, withdraw_request

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.agent.budget import Budget
    from nanopnp.agent.solves import Solves
    from nanopnp.api.project import Project
    from nanopnp.core.hashing import Canonicalisable


class RunStudy(Arguments):
    """What ``run_study`` takes."""

    study: str = Field(description=STUDY)
    what: Literal["study", "sweep", "mesh-check"] = Field(
        default="study",
        description="study for one run of it, sweep for each point of its sweep file, or "
        "mesh-check for the study on its own mesh and three finer ones.",
    )


class RebuildRun(Arguments):
    """What ``rebuild_run`` takes."""

    run: str = Field(description=RUN)


class CancelSolve(Arguments):
    """What ``cancel_solve`` takes."""

    solve: str = Field(
        description="The solve or the request, as run_study, rebuild_run or read_solves gave it."
    )


def _start(project: Project, agreed: Proposal, solves: Solves) -> Answer:
    return Answer({"state": "running", "solve": solves.start(project, agreed)})


def _read_solves(project: Project, _: Arguments, solves: Solves) -> Answer:
    states: list[Canonicalisable] = [state.document() for state in solves.states()]
    root = project.root
    requests: list[Canonicalisable] = [held.document() for held in read_requests(root)]
    requests += [held.document() for held in read_answers(root)]
    return Answer({"budget": _budget(read_budget(root)), "solves": states, "requests": requests})


def _budget(budget: Budget | None) -> dict[str, Canonicalisable] | None:
    if budget is None:
        return None
    return {
        "limits": {"time_s": budget.time_limit_s, "solves": budget.solves},
        "spent": {"time_s": budget.spent_s, "solves": budget.spent_solves},
        "left": {"time_s": budget.left_s, "solves": budget.left_solves},
    }


def _cancel_solve(project: Project, given: CancelSolve, solves: Solves) -> Answer:
    root, id_ = project.root, given.solve
    if waiting(root, id_) is not None or answered(root, id_) is not None:
        withdrawn = withdraw_request(root, id_)
        return Answer({**withdrawn.document(), "state": "withdrawn"}, request=id_)
    return Answer(solves.cancel(given.solve).document())


ACTIONS: tuple[Action, ...] = (
    Action(
        "run_study",
        "solve",
        "Ask the user for a yes to a run of a study, of its sweep or of its mesh check, and start "
        "it once they give it. The question states what the run builds, its time and what is left "
        "of the user's budget. Nothing starts without the user's own answer, and an answer that "
        "you report is none. The call returns as the solve starts: follow it with read_solves. "
        "Where your program cannot show the question, the state is waiting: the request stays in "
        "the project until the user answers it in the workbench.",
        RunStudy,
        (
            "ProjectStudies.agreed_key",
            "ProjectStudies.plan_mesh_check",
            "ProjectStudies.plan_sweep",
            "ProjectStudies.preflight",
            "ProjectStudies.run",
            "ProjectStudies.sweep_estimate",
        ),
        _start,
        solves=True,
        propose=lambda project, given: propose(project, given.what, given.study),
    ),
    Action(
        "rebuild_run",
        "solve",
        "Ask the user for a yes to solve a run again whose stored solve was removed, from the "
        "run's own case, and start it once they give it. It counts as one solve. A run whose "
        "solve is still stored is refused. The call returns as the solve starts, or as the "
        "request waits for the user in the workbench: follow it with read_solves.",
        RebuildRun,
        ("ProjectRuns.rebuild_apart", "ProjectRuns.rebuild_forecast", "ProjectRuns.state"),
        _start,
        solves=True,
        propose=lambda project, given: propose(project, "rebuild", given.run),
    ),
    Action(
        "read_solves",
        "read",
        "Read the user's budget for your solves, null where none is set, and each solve that you "
        "started since this server started: whether it runs, has finished with its run or sweep, "
        "failed, was cancelled, or was stopped at the budget's time. A sweep that finished says "
        "in its message where not all of its points did. It also gives each request in the "
        "project: whether it waits for the user, was declined, or how its solve in the workbench "
        "stands. Read it now and then, and do not wait for a solve in a loop.",
        Arguments,
        (),
        _read_solves,
        solves=True,
    ),
    Action(
        "cancel_solve",
        "change",
        "Stop a solve that you started, or withdraw a request that still waits for the user. A "
        "solve ends within 15 s and leaves no run; a sweep keeps its points that finished. What "
        "it counted on the budget stays spent. A request that the user approved in the workbench "
        "is stopped there, by the user.",
        CancelSolve,
        (),
        _cancel_solve,
        solves=True,
    ),
)
"""The actions on solves, which need what runs them."""
