"""The rebuilt workbench's one holder of what is open: the project, its queue and the settings."""

from __future__ import annotations

import asyncio
import logging
import threading
import time
from collections.abc import Callable, Hashable, Iterable
from pathlib import Path
from uuid import uuid4

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import remember_project
from nanopnp.gui.web import settings
from nanopnp.gui.web.queue import Queue
from nanopnp.gui.web.settings import Settings
from nanopnp.gui.web.turn import TURN
from nanopnp.gui.workbench.assistant import Assistant
from nanopnp.gui.workbench.console import Consoles
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.follow import FOLLOW_S, Follow
from nanopnp.gui.workbench.history import History, Holder
from nanopnp.gui.workbench.notebooks import Notebooks
from nanopnp.gui.workbench.outdated import Outdated
from nanopnp.gui.workbench.requests import Requests
from nanopnp.gui.workbench.states import Workbench, cap_store

__all__ = ["PUMP_S", "QUEUE_TOPICS", "VACATE_S", "Later", "Moved", "Opened", "pump"]

logger = logging.getLogger(__name__)

PUMP_S = 0.25
"""How often the server moves the queue on, in seconds."""

VACATE_S = 15.0
"""How long a project waits for the solves of an earlier one of its folder to end, in seconds: past
the grace of a cancel, after which a solve is ended with what it started."""

QUEUE_TOPICS = ("frame:queue", "frame:log", "frame:problems")
"""The topics the pump names when the queue or its log moved: a build that ends may leave a refusal,
which the problems list."""

Later = Callable[[], Iterable[str] | None]
"""A call the pump runs once its delay has passed: it returns the topics it changed, or None."""

Moved = Callable[[Path, str, str | None], None]
"""A call for an item renamed or gone: the project's folder, the item's name and its new one, None
where the item is gone, or where one of its name was just made."""


class Opened:
    """What the workbench has open; a project opened or created swaps it whole.

    Every read and write of a plugin is handed the project held when it is called. Each project
    opened keeps its own queue, log and history, by its folder, for the server's life.
    """

    def __init__(self, bench: Workbench) -> None:
        self.bench = bench
        self.settings = self._settings()
        self._lock = threading.Lock()
        self._later: dict[Hashable, tuple[float, Later]] = {}
        self.queues: dict[Path, Queue] = (
            {} if bench.project is None else {bench.project.root: bench.queue}
        )
        self.histories: dict[Path, History] = {}
        self.holders: dict[str, Holder] = {}
        """The values the tools hold before saving, by name, which every history reads."""
        self.followers: dict[str, list[Moved]] = {}
        """What each suite calls to move or forget the values it holds by an item's name, by the
        item's kind."""
        self.forgetters: list[Callable[[Path], None]] = []
        """What each suite calls to forget all it holds for a project's folder."""
        self.events: Events | None = None
        """The server's events, which the server sets once it is installed; None without one."""
        self.follow = Follow()
        """The stamps of the open project's files, which find a change another process made."""
        self.notebooks = Notebooks()
        """The notebook servers *Open in Marimo* started, one per project, which the server ends."""
        self.outdated = Outdated(self.later, lambda: self.project)
        """What makes the open project's runs out of date, as far as it was asked."""
        self.cleaned = 0
        """How often the open project's store was cleaned, which what a run would build turns on."""
        self.made: dict[Path, str] = {}
        """A mark of each project made here, by its folder, which tells it from an earlier one."""
        self._identities: dict[Path, str | None] = (
            {} if bench.project is None else {bench.project.root: bench.project.identity}
        )
        self.consoles = Consoles()
        """The Python consoles of the bottom panel, one per project, which the server ends."""
        self.requests = Requests(self)
        """What an assistant asks for, and what the workbench solves of it on the user's budget."""
        self.assistant = Assistant(self)
        """The assistant in the page, whose turns the server ends."""
        if bench.project is not None:
            self.requests.opens(bench.project)

    @property
    def project(self) -> Project | None:
        """The project open, or None."""
        return self.bench.project

    def _settings(self) -> Settings:
        loaded = settings.load()
        project = self.bench.project
        return loaded if project is None else loaded.with_project(project.window.settings)

    def reload_settings(self) -> Settings:
        """Read the user's and the project's settings again, after a write of either."""
        self.settings = self._settings()
        return self.settings

    def switch(self, project: Project) -> None:
        """Hold ``project`` in place of the one open, with its own queue, and remember it.

        A project opened before takes back its queue; the first opened after none takes the
        queue held without one.
        """
        self.assistant.leave(project.root)
        with self._lock:
            held = self.bench
            queue = self.queues.get(project.root)
            if queue is None:
                queue = held.queue if held.project is None else Queue()
                self.queues[project.root] = queue
            self.bench = Workbench(project.name, project=project, queue=queue)
            self._identities[project.root] = project.identity
        remember_project(project.root)
        self.requests.opens(project)
        if cap_store(project):
            self.cleaned += 1
        self.reload_settings()

    def history(self) -> History | None:
        """Return the history of the project open, or None with no project."""
        project = self.bench.project
        if project is None:
            return None
        with self._lock:
            found = self.histories.get(project.root)
            if found is None:
                found = self.histories[project.root] = History(project.root, self.holders)
            return found

    def hold(self, name: str, holder: Holder) -> None:
        """Have every history read and set ``holder``'s values, in place of the one of ``name``."""
        self.holders[name] = holder

    def follows(self, kind: str, moved: Moved) -> None:
        """Call ``moved`` where an item of ``kind`` is renamed, deleted or made.

        A suite registers here each value it holds by the name of a model or of a study, so that an
        item made under an earlier one's name shows nothing of it.
        """
        self.followers.setdefault(kind, []).append(moved)

    def forgets(self, forget: Callable[[Path], None]) -> None:
        """Call ``forget`` with a folder where a project is made in it.

        A suite registers here everything it holds by a project's folder, so that a project made
        where an earlier one was shows nothing of it.
        """
        self.forgetters.append(forget)

    def replaces(self, project: Project) -> bool:
        """Return whether ``project`` stands where another was that was opened here before.

        A project whose file holds no identity is taken for the one opened before.
        """
        with self._lock:
            held = self._identities.get(project.root, project.identity)
        return project.identity is not None and project.identity != held

    def vacate(self, root: Path) -> None:
        """Stop the queue of the folder ``root``, and wait until nothing that it ran runs on.

        A solve writes into its project's folder until it ends, so another project is made or
        opened there only after this returns.

        Raises
        ------
        InvalidValueError
            If something still runs :data:`VACATE_S` later.
        """
        with self._lock:
            queue = self.queues.get(root)
        if queue is None:
            return
        queue.stop()
        end = time.monotonic() + VACATE_S
        while queue.running():
            if time.monotonic() > end:
                raise InvalidValueError(
                    f"A build or run of the earlier project in {root} is still stopping, so no "
                    "project can be created or opened there. Try again in a moment, or choose "
                    "another folder."
                )
            time.sleep(PUMP_S)
            queue.tick()

    def forget(self, root: Path) -> None:
        """Forget what is held here and by the suites for the project folder ``root``.

        Its queue is stopped, its assistant is switched off, and its console and its notebook
        server are ended. The project that takes its place gets a mark of its own.
        """
        self.assistant.replaced(root)
        self.requests.forget(root)
        with self._lock:
            self.made[root] = uuid4().hex
            queue = self.queues.pop(root, None)
            self.histories.pop(root, None)
            self._identities.pop(root, None)
            names = (root, str(root))
            for key in list(self._later):
                if isinstance(key, tuple) and any(name in key for name in names):
                    del self._later[key]
        if queue is not None:
            queue.stop()
        self.follow.forget(root)
        self.outdated.forget(root)
        self.consoles.forget(root)
        self.notebooks.forget(root)
        # The earlier project's store is gone, and what a run would build may be kept from it.
        self.cleaned += 1
        for forget in self.forgetters:
            forget(root)

    def queues_for(self, root: Path) -> Queue:
        """Return the queue of the project at ``root``, the open one's where it has none yet."""
        with self._lock:
            return self.queues.get(root, self.bench.queue)

    def every_queue(self) -> tuple[Queue, ...]:
        """Return each project's queue, the open one's among them."""
        with self._lock:
            found = list(self.queues.values())
            # A queue is compared by its identity: two queues with equal entries are two queues.
            if all(queue is not self.bench.queue for queue in found):
                found.append(self.bench.queue)
            return tuple(found)

    def tick(self, limit: int) -> None:
        """Move each project's queue on, with ``limit`` entries running at once over them all.

        Each queue may start what the others' running entries leave of the limit; the limits are
        set again once every queue has moved, for the writes that start entries between ticks.
        """
        queues = self.every_queue()

        def share(queue: Queue) -> int:
            return max(limit - sum(other.running() for other in queues if other is not queue), 0)

        for queue in queues:
            queue.limit = share(queue)
            queue.tick()
        for queue in queues:
            queue.limit = share(queue)
        self.requests.tick()

    def later(self, key: Hashable, delay_s: float, call: Later) -> None:
        """Run ``call`` once ``delay_s`` seconds have passed, in place of the call ``key`` held.

        The pump runs it in a worker thread, at its first tick after the delay, and names the
        topics it returns.
        """
        with self._lock:
            self._later[key] = (time.monotonic() + delay_s, call)

    def run_due(self, now: float | None = None) -> tuple[str, ...]:
        """Run each call whose delay has passed, once; return the topics the calls changed.

        ``now`` is a :func:`time.monotonic` reading, the present where None. A call due again,
        set from inside a call, waits for the next run. A call that fails is logged.
        """
        moment = time.monotonic() if now is None else now
        with self._lock:
            due = [key for key, (at, _) in self._later.items() if at <= moment]
            calls = [self._later.pop(key)[1] for key in due]
        topics: list[str] = []
        for call in calls:
            try:
                changed = call()
            except Exception:
                logger.exception("A delayed call of the workbench failed.")
                continue
            topics += [topic for topic in changed or () if topic not in topics]
        return tuple(topics)


async def pump(opened: Opened, events: Events) -> None:
    """Move every queue on each :data:`PUMP_S`, run the calls due, and name the topics changed.

    The calls' topics are named as they return, the queue's when the open project's queue or its
    log moved, with what the follower found changed then; else the follower polls the project's
    files each :data:`~nanopnp.gui.workbench.follow.FOLLOW_S`. Runs on the server's loop until
    cancelled; a tick that fails is logged and the next one runs.
    """
    seen = opened.bench.queue.moved
    polled = time.monotonic()
    while True:
        try:
            opened.tick(int(str(opened.settings.value("solves_at_once"))))
        except Exception:
            logger.exception("The queue's tick failed.")
        queue = opened.bench.queue
        # A call due may resolve a case and start a build: off the loop, as a write runs.
        changed = await asyncio.to_thread(_run_due, opened)
        if changed:
            events.publish(changed)
        moved = queue.moved != seen
        if moved or time.monotonic() - polled >= FOLLOW_S:
            polled = time.monotonic()
            caught = await asyncio.to_thread(_polled, opened)
            if moved:
                seen = queue.moved
                events.publish((*QUEUE_TOPICS, *(t for t in caught if t not in QUEUE_TOPICS)))
            elif caught:
                events.publish(caught)
        await asyncio.sleep(PUMP_S)


# Both wait for no one's turn, so that a solve's progress never waits, and a long plan makes way
# for them.
def _run_due(opened: Opened) -> tuple[str, ...]:
    with TURN.beside():
        return opened.run_due()


def _polled(opened: Opened) -> tuple[str, ...]:
    # A poll that fails is logged, as a tick is, and the pump moves on.
    try:
        with TURN.beside():
            return opened.follow.poll(opened)
    except Exception:
        logger.exception("The follower's poll failed.")
        return ()
