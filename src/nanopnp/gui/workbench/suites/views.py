"""The shared views' Python side: the reads any view may ask of the server, as the ruler's."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from nanopnp.gui.workbench.suites.served import point_nm

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "ViewsSide"]

NAME = "views"
"""The plugin the shared views' front end reads through."""


class ViewsSide:
    """The shared views' reads, which hold no project's state."""

    def __init__(self, opened: Opened) -> None:
        """Keep what the workbench has open, as every suite's side does."""
        self.opened = opened

    def ruler(
        self, context: Context, r0_nm: object, z0_nm: object, r1_nm: object, z1_nm: object
    ) -> object:
        """Return a ruler's Δr, Δz and distance from its first end to its second, as texts in nm."""
        r0, z0 = point_nm(r0_nm, z0_nm)
        r1, z1 = point_nm(r1_nm, z1_nm)
        look = context.look
        return {
            "dr": look.text(r1 - r0, "nm"),
            "dz": look.text(z1 - z0, "nm"),
            "distance": look.text(math.hypot(r1 - r0, z1 - z0), "nm"),
        }

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {"ruler": self.ruler}

    def writes(self) -> dict[str, Handler]:
        """Return the writes by name: none."""
        return {}
