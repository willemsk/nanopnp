"""The frame's Python side: the plugin ``frame``, whose reads and writes the host's frame calls."""

from __future__ import annotations

from nanopnp.gui.workbench.frame.side import RESERVED, FrameSide, register
from nanopnp.gui.workbench.frame.views import (
    NAME,
    NUMBERS,
    TOPICS,
    UNRECORDED,
    ChangedItem,
    ColourView,
    Folders,
    LogLines,
    ProblemView,
    ProjectView,
    QueueView,
    SettingView,
    Steps,
    StoreView,
    Term,
    ThemeView,
    look,
)

__all__ = [
    "NAME",
    "NUMBERS",
    "RESERVED",
    "TOPICS",
    "UNRECORDED",
    "ChangedItem",
    "ColourView",
    "Folders",
    "FrameSide",
    "LogLines",
    "ProblemView",
    "ProjectView",
    "QueueView",
    "SettingView",
    "Steps",
    "StoreView",
    "Term",
    "ThemeView",
    "look",
    "register",
]
