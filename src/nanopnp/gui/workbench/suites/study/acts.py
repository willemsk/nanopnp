"""A study's runs and its sweep's points queued, stopped and followed."""

from __future__ import annotations

from collections.abc import Hashable
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import without_root
from nanopnp.gui.web.blocked import study_blocked
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.queue import LOCK
from nanopnp.gui.web.runs import queue_points, queue_run
from nanopnp.gui.web.study import (
    Listed,
    StudyModel,
    listed_sweeps,
    record_of,
    study_entries,
)
from nanopnp.gui.workbench.suites.served import project_of
from nanopnp.gui.workbench.suites.study.read import _StudyRead
from nanopnp.gui.workbench.suites.study.shown import _StudyShown
from nanopnp.gui.workbench.suites.study.words import (
    FAILED,
    LEFT,
    NAME,
    NO_CASE,
    NONE_FAILED,
    NONE_LEFT,
    POLL_S,
    RUN_TOPIC,
    TOPIC,
    _key,
    _none_unrun,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


class _StudyActs:
    def __init__(self, opened: Opened, read: _StudyRead, shown: _StudyShown) -> None:
        self.opened = opened
        self._read = read
        self._shown = shown

    def run_unrun(self, context: Context, root: str) -> object:
        """Queue a run of each study with no run yet that no check refuses; return how many."""
        project = project_of(context, root)
        # Held from the count to the queue, so that two presses queue a study once.
        with LOCK:
            names = project.items("study")
            models = [self._read.model(context, name) for name in names]
            unrun = self._shown._unrun(
                context, [m for m in models if not project.runs.of(m.name, read=record_of)]
            )
            starts = self._shown._starts(unrun)
            if not starts:
                raise InvalidValueError(_none_unrun(len(names), len(unrun)))
            for model in starts:
                self._start(model)
        for model in starts:
            self._queued(context, model)
        return len(starts)

    def follow(self, model: StudyModel) -> None:
        """Look at the study's run every :data:`POLL_S` while one of its entries has not ended.

        The look names :data:`RUN_TOPIC` where the run followed moved: its state, its bands or
        its Newton steps.
        """
        queue = self.opened.bench.queue
        if all(entry.ended for entry in study_entries(model, queue, every=True)):
            return
        self._read.held(model).seen = self._signature(model)
        root, name = _key(model)
        self.opened.later((NAME, root, name), POLL_S, lambda: self._follow(root, name))

    def _signature(self, model: StudyModel) -> Hashable:
        entries = study_entries(model, self.opened.bench.queue, every=True)
        picked = self._read.picked(model)
        waiting = [entry for entry in reversed(entries) if not entry.ended]
        followed = picked.entry if isinstance(picked, Listed) else None
        followed = followed or (waiting[0] if waiting else None)
        if followed is None:
            return None
        run = followed.run
        if run is None:
            return followed.number, followed.status
        bands = run.convergence.bands
        steps = sum(len(band.steps) for band in bands)
        return followed.number, followed.status, run.convergence.state, len(bands), steps

    def _follow(self, root: str, name: str) -> tuple[str, ...]:
        project = self.opened.project
        if project is None or str(project.root) != root or name not in project.items("study"):
            return ()
        model = StudyModel(project, name, self.opened.bench.queue)
        held = self._read.held(model)
        # Before the signature: a run that ends in between is looked at once more, which says so.
        entries = study_entries(model, self.opened.bench.queue, every=True)
        seen = self._signature(model)
        moved = seen != held.seen
        held.seen = seen
        if not all(entry.ended for entry in entries):
            self.opened.later((NAME, root, name), POLL_S, lambda: self._follow(root, name))
        return (RUN_TOPIC,) if moved else ()

    def _run_study(self, context: Context, model: StudyModel) -> None:
        blocked = study_blocked(model, context.look)
        if blocked is not None:
            raise InvalidValueError(f"{NO_CASE}. {blocked.reason}")
        self._start(model)
        self._queued(context, model)

    def _start(self, model: StudyModel) -> None:
        queue, threads = self.opened.bench.queue, self._read._threads()
        entry = queue_run(queue, model.project, model.name, threads=threads)
        self._read.held(model).picked = f"entry:{entry.number}"

    def _act_on_sweep(self, context: Context, model: StudyModel, verb: str, sweep: str) -> None:
        if verb == "cancel-sweep":
            self._cancel_sweep(context, model, sweep)
        else:
            self._queue_points(context, model, sweep, FAILED if verb == "retry-failed" else LEFT)

    def _cancel_sweep(self, context: Context, model: StudyModel, sweep: str) -> None:
        queue = self.opened.bench.queue
        with LOCK:
            mine = [
                entry
                for entry in queue.entries
                if entry.sweep == sweep and entry.study == model.name and not entry.ended
            ]
            if not mine:
                raise InvalidValueError("The sweep has no points left to stop.")
            for entry in mine:
                queue.drop(entry)
        context.changed(TOPIC)
        context.changed("frame:queue")
        context.changed("frame:log")

    def _queue_points(
        self, context: Context, model: StudyModel, folder: str, words: frozenset[str]
    ) -> None:
        project, queue = model.project, self.opened.bench.queue
        threads = self._read._threads()
        # Held from the count to the queue, so that two presses queue a point once.
        with LOCK:
            sweep = next((s for s in listed_sweeps(model, queue) if s.folder == folder), None)
            if sweep is None:
                raise InvalidValueError("The sweep is no longer in the project.")
            indices = [point.index for point in sweep.points if point.word in words]
            if not indices:
                raise InvalidValueError(NONE_FAILED if words == FAILED else NONE_LEFT)
            try:
                queue_points(queue, project, model.name, folder, indices, threads=threads)
            except (*REFUSED, TypeError) as error:
                raise InvalidValueError(without_root(str(error), project.root)) from None
        self._queued(context, model)

    def _queued(self, context: Context, model: StudyModel) -> None:
        context.changed(TOPIC)
        context.changed("frame:queue")
        context.changed("frame:log")
        self.follow(model)
