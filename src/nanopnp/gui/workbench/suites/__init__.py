"""The workbench's own suites' Python sides: each plugin's reads and writes, by its name."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol

from nanopnp.gui.workbench.suites.analysis import AnalysisSide
from nanopnp.gui.workbench.suites.continuum import ContinuumSide
from nanopnp.gui.workbench.suites.meso import MesoSide
from nanopnp.gui.workbench.suites.molecular import MolecularSide
from nanopnp.gui.workbench.suites.physics import PhysicsSide
from nanopnp.gui.workbench.suites.study import StudySide
from nanopnp.gui.workbench.suites.views import ViewsSide

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["SIDES", "Side"]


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
        "continuum": ContinuumSide,
        "meso": MesoSide,
        "molecular": MolecularSide,
        "physics": PhysicsSide,
        "study": StudySide,
        "views": ViewsSide,
    }
)
"""What builds each own plugin's Python side over the project, by the plugin's folder's name."""
