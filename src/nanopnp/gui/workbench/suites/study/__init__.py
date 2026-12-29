"""Study's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

from nanopnp.gui.workbench.suites.study.shown import MapScene
from nanopnp.gui.workbench.suites.study.side import StudySide
from nanopnp.gui.workbench.suites.study.words import (
    MAP_TOPICS,
    NAME,
    NEW_NAME,
    NEW_UNIT,
    NEW_VALUE,
    NOT_CHECKED,
    PLAN_TOPIC,
    POLL_S,
    RUN_TOPIC,
    SCENE_TOPICS,
    TIME_UNKNOWN,
    TOPIC,
    run_state,
    study_label,
)

__all__ = [
    "MAP_TOPICS",
    "NAME",
    "NEW_NAME",
    "NEW_UNIT",
    "NEW_VALUE",
    "NOT_CHECKED",
    "PLAN_TOPIC",
    "POLL_S",
    "RUN_TOPIC",
    "SCENE_TOPICS",
    "TIME_UNKNOWN",
    "TOPIC",
    "MapScene",
    "StudySide",
    "run_state",
    "study_label",
]
