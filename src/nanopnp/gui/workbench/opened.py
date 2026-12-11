"""The rebuilt workbench's one holder of what is open: the project, its queue and the settings."""

from __future__ import annotations

import asyncio
import logging
import threading
import time
from collections.abc import Callable, Hashable, Iterable

from nanopnp.api.project import Project
from nanopnp.core.paths import remember_project
from nanopnp.gui.web import settings
from nanopnp.gui.web.settings import Settings
from nanopnp.gui.web.states import Workbench, cap_store
from nanopnp.gui.workbench.events import Events

__all__ = ["PUMP_S", "QUEUE_TOPICS", "Later", "Opened", "pump"]

logger = logging.getLogger(__name__)

PUMP_S = 0.25
"""How often the server moves the queue on, in seconds."""

QUEUE_TOPICS = ("frame:queue", "frame:log", "frame:problems")
"""The topics the pump names when the queue or its log moved: a build that ends may leave a refusal,
which the problems list."""

Later = Callable[[], Iterable[str] | None]
"""A call the pump runs once its delay has passed: it returns the topics it changed, or None."""


class Opened:
    """What the workbench has open; a project opened or created swaps it whole.

    Every read and write of a plugin is handed the project held when it is called.
    """

    def __init__(self, bench: Workbench) -> None:
        self.bench = bench
        self.settings = self._settings()
        self._lock = threading.Lock()
        self._later: dict[Hashable, tuple[float, Later]] = {}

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
        """Hold ``project`` in place of the one open, with the same queue, and remember it."""
        self.bench = Workbench(project.name, project=project, queue=self.bench.queue)
        remember_project(project.root)
        cap_store(project)
        self.reload_settings()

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
                logger.exception("a call the workbench delayed failed")
                continue
            topics += [topic for topic in changed or () if topic not in topics]
        return tuple(topics)


async def pump(opened: Opened, events: Events) -> None:
    """Move the queue on every :data:`PUMP_S`, run the calls due, and name the topics changed.

    The calls' topics are named as they return, the queue's when the queue or its log moved.
    Runs on the server's loop until cancelled; a tick that fails is logged and the next one runs.
    """
    seen = opened.bench.queue.moved
    while True:
        queue = opened.bench.queue
        try:
            queue.limit = int(str(opened.settings.value("solves_at_once")))
            queue.tick()
        except Exception:
            logger.exception("the queue's tick failed")
        # A call due may resolve a case and start a build: off the loop, as a write runs.
        changed = await asyncio.to_thread(opened.run_due)
        if changed:
            events.publish(changed)
        if queue.moved != seen:
            seen = queue.moved
            events.publish(QUEUE_TOPICS)
        await asyncio.sleep(PUMP_S)
