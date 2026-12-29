"""Analysis's Python side: the tree of results, its forms, its views' scenes and its writes."""

from __future__ import annotations

from nanopnp.gui.workbench.suites.analysis.saving import NOTEBOOK_TOPIC
from nanopnp.gui.workbench.suites.analysis.segments import (
    ARROW_HEAD,
    arrow_segments,
    streamline_segments,
)
from nanopnp.gui.workbench.suites.analysis.segments import _arrow_top as _arrow_top
from nanopnp.gui.workbench.suites.analysis.side import AnalysisSide
from nanopnp.gui.workbench.suites.analysis.tree import MAP_TOPICS, SCENE_TOPICS, SCRUB_TOPIC, TOPIC
from nanopnp.gui.workbench.suites.analysis.words import NAME, TOOLS, node_id
from nanopnp.gui.workbench.suites.analysis.words import _along as _along
from nanopnp.gui.workbench.suites.analysis.words import _both as _both
from nanopnp.gui.workbench.suites.analysis.words import _cut_label as _cut_label
from nanopnp.gui.workbench.suites.analysis.words import _floor_of as _floor_of
from nanopnp.gui.workbench.suites.analysis.words import _probe_label as _probe_label
from nanopnp.gui.workbench.suites.analysis.words import _Run as _Run
from nanopnp.gui.workbench.suites.analysis.words import _told_apart as _told_apart

__all__ = [
    "ARROW_HEAD",
    "MAP_TOPICS",
    "NAME",
    "NOTEBOOK_TOPIC",
    "SCENE_TOPICS",
    "SCRUB_TOPIC",
    "TOOLS",
    "TOPIC",
    "AnalysisSide",
    "arrow_segments",
    "node_id",
    "streamline_segments",
]
