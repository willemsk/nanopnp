"""An assistant's requests in the workbench: what queues one, and what stops it (VER-145)."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp.api.solver import Finished, RunRequest, SolverProcess
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web.queue import Entry, Queue
from nanopnp.gui.web.runs import queue_planned, queue_run
from tests.gui.gui_server import until
from tests.tier1.api.test_api_study_run import _swept
from tests.tier1.api.test_project_preflight import BIAS, TUBE, Tube, tube

__all__ = ["tube"]


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch) -> list[RunRequest]:
    """Note the request of each solving process that starts."""
    noted: list[RunRequest] = []
    start = SolverProcess.start

    def noting(process: SolverProcess) -> None:
        noted.append(process.request)
        start(process)

    monkeypatch.setattr(SolverProcess, "start", noting)
    return noted


def _ended(queue: Queue) -> list[Entry]:
    def over() -> bool:
        queue.tick()
        return all(entry.ended for entry in queue.entries)

    until(over, "a queued solve never ended")
    return queue.entries


@pytest.mark.parametrize("what", ["study", "sweep", "mesh-check"])
def test_ver143_c_a_study_changed_while_its_agreed_run_waits_in_the_queue_is_not_solved(
    tube: Tube, asked: list[RunRequest], what: str
) -> None:
    # Without the key each solves the study as it is by then, which nobody agreed to.
    project, queue = tube.project, Queue(limit=0)
    _swept(project, values=(0.0, 0.02))
    studies = project.studies
    if what == "study":
        queue_run(queue, project, TUBE, agreed=studies.agreed_key(TUBE))
    elif what == "sweep":
        planned = studies.plan_sweep(TUBE)
        queue_planned(queue, project, TUBE, planned, agreed=planned.plan.hash)
    else:
        key = studies.agreed_key(TUBE, "mesh-check")
        queue_planned(queue, project, TUBE, studies.plan_mesh_check(TUBE), agreed=key)
    assert asked == []
    studies.set_value(TUBE, BIAS, 0.07)
    queue.limit = 4
    ended = _ended(queue)
    assert len(ended) == {"study": 1, "sweep": 2, "mesh-check": 4}[what]
    for entry in ended:
        assert entry.word == "blocked", entry.label
        assert entry.run is not None
        assert "has changed" in entry.run.diagnosis
        assert entry.run.walked == ()
    assert not list(project.root.glob("runs/*/*"))


def test_the_points_of_a_mesh_check_are_named_as_its_meshes_also_when_they_are_queued_again(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Under a sweep's label they took the states of the study's own sweep in its form.
    project, queue = tube.project, Queue(limit=0)
    started: list[RunRequest] = []
    monkeypatch.setattr(SolverProcess, "start", lambda process: started.append(process.request))
    key = project.studies.agreed_key(TUBE, "mesh-check")
    planned = project.studies.plan_mesh_check(TUBE)
    entries = queue_planned(queue, project, TUBE, planned, agreed=key)
    labels = [f"{TUBE} mesh check, mesh {k} of 4" for k in (1, 2, 3, 4)]
    assert [entry.label for entry in entries] == labels
    queue.drop(entries[1])
    queue.retry(entries[1])
    assert queue.entries[-1].label == labels[1]
    queue.limit = 4
    queue.pump()
    # The entry that the user queued again is their own run, of the study as it is.
    assert {request.index: request.agreed for request in started} == {
        0: key,
        2: key,
        3: key,
        1: None,
    }


def test_a_finished_run_says_whether_its_folder_stood_before(tmp_path: Path) -> None:
    # A run that the budget stops is removed only where it made its folder.
    model = RunModel()
    model.consume([Finished(str(tmp_path), replaced=True)])
    assert model.replaced
