"""An example plugin of the nanopnp workbench: a view and the read of its Python side."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp import __version__

if TYPE_CHECKING:
    from nanopnp import Registrar
    from nanopnp.gui.workbench.interface import Context

STATIC = Path(__file__).resolve().parent / "static"
"""The plugin's built front end, which ``npm run build`` writes and the wheel carries."""


def summary(context: Context) -> dict[str, object]:
    """Return nanopnp's version, the open project's name and its studies."""
    project = context.project
    return {
        "nanopnp": __version__,
        "project": None if project is None else project.name,
        "studies": [] if project is None else list(project.items("study")),
    }


def register(registrar: Registrar) -> None:
    """Register the plugin through the workbench plugins' door."""
    registrar.written_for(0)
    registrar.workbench_plugin("example", STATIC, api=0, reads={"summary": summary})
