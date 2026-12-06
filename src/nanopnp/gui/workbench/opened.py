"""The rebuilt workbench's one holder of what is open: the project, its queue and the settings."""

from __future__ import annotations

import asyncio
import logging

from nanopnp.api.project import Project
from nanopnp.core.paths import remember_project
from nanopnp.gui.web import settings
from nanopnp.gui.web.settings import Settings
from nanopnp.gui.web.states import Workbench, cap_store
from nanopnp.gui.workbench.events import Events

__all__ = ["PUMP_S", "QUEUE_TOPICS", "Opened", "pump"]

logger = logging.getLogger(__name__)

PUMP_S = 0.25
"""How often the server moves the queue on, in seconds."""

QUEUE_TOPICS = ("frame:queue", "frame:log")
"""The topics the pump names when the queue or its log moved."""


class Opened:
    """What the workbench has open; a project opened or created swaps it whole.

    Every read and write of a plugin is handed the project held when it is called.
    """

    def __init__(self, bench: Workbench) -> None:
        self.bench = bench
        self.settings = self._settings()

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


async def pump(opened: Opened, events: Events) -> None:
    """Move the queue on every :data:`PUMP_S` and name its topics when it or its log moved.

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
        if queue.moved != seen:
            seen = queue.moved
            events.publish(QUEUE_TOPICS)
        await asyncio.sleep(PUMP_S)
