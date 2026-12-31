"""The workbench's own suites' Python sides: each plugin's reads and writes, by its name."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, Literal, Protocol

from nanopnp.core.plugins import PluginKind, PluginSuite
from nanopnp.gui.workbench.suites.analysis import AnalysisSide
from nanopnp.gui.workbench.suites.assistant import AssistantSide
from nanopnp.gui.workbench.suites.console import ConsoleSide
from nanopnp.gui.workbench.suites.continuum import ContinuumSide
from nanopnp.gui.workbench.suites.library import LibrarySide
from nanopnp.gui.workbench.suites.meso import MesoSide
from nanopnp.gui.workbench.suites.molecular import MolecularSide
from nanopnp.gui.workbench.suites.physics import PhysicsSide
from nanopnp.gui.workbench.suites.study import StudySide
from nanopnp.gui.workbench.suites.views import ViewsSide

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["OWN", "SIDES", "Side"]


class Side(Protocol):
    """A suite's Python side: its reads and its writes, by the names the page calls them by."""

    def reads(self) -> dict[str, Handler]:
        """Return the reads by name."""
        ...

    def writes(self) -> dict[str, Handler]:
        """Return the writes by name."""
        ...


SIDES: Mapping[str, Callable[[Opened], Side]] = MappingProxyType(
    {
        "analysis": AnalysisSide,
        "assistant": AssistantSide,
        "console": ConsoleSide,
        "continuum": ContinuumSide,
        "library": LibrarySide,
        "meso": MesoSide,
        "molecular": MolecularSide,
        "physics": PhysicsSide,
        "study": StudySide,
        "views": ViewsSide,
    }
)
"""What builds each own plugin's Python side over the project, by the plugin's folder's name."""


def _suite(id_: str, title: str, group: str, kind: str | None) -> PluginSuite:
    placed: dict[str, Literal["library", "build", "use"]] = {"Library": "library", "Build": "build"}
    return PluginSuite(id_, title, placed.get(group, "use"), id_, kind)


def _kind(kind: str, title: str, one: str, more: str, suite: str, add: str | None) -> PluginKind:
    # The library's kinds: a study is made by its own dialog, and managed there.
    return PluginKind(kind, title, one, more, kind, suite, add, managed=kind != "study")


OWN: Mapping[str, tuple[tuple[PluginSuite, ...], tuple[PluginKind, ...]]] = MappingProxyType(
    {
        "library": ((_suite("library", "Library", "Library", None),), ()),
        "molecular": (
            (_suite("molecular", "Molecular", "Build", "molecular"),),
            (
                _kind(
                    "molecular",
                    "Molecular models",
                    "molecular model",
                    "molecular models",
                    "molecular",
                    "app:new-model",
                ),
            ),
        ),
        "meso": ((_suite("meso", "Meso", "Build", "continuum"),), ()),
        "continuum": (
            (_suite("continuum", "Continuum", "Build", "continuum"),),
            (
                _kind(
                    "continuum",
                    "Continuum models",
                    "continuum model",
                    "continuum models",
                    "continuum",
                    "app:new-model",
                ),
            ),
        ),
        "physics": (
            (_suite("physics", "Physics", "Build", "physics"),),
            (
                _kind(
                    "physics",
                    "Physics models",
                    "physics model",
                    "physics models",
                    "physics",
                    "app:new-model",
                ),
            ),
        ),
        "study": (
            (_suite("study", "Study", "Use", "study"),),
            (_kind("study", "Studies", "study", "studies", "study", "app:new-study"),),
        ),
        "analysis": ((_suite("analysis", "Analysis", "Use", None),), ()),
    }
)
"""The suites and kinds of item each own plugin declares, by its folder, in the bar's order."""
