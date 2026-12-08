"""An example plugin of the nanopnp workbench: a view, a plot, and the reads of its Python side."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp import __version__
from nanopnp.core.scaling import debye_length_nm
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.scenes import Axis, Chart, Panel, Series

if TYPE_CHECKING:
    from nanopnp import Registrar
    from nanopnp.gui.workbench.interface import Context

STATIC = Path(__file__).resolve().parent / "static"
"""The plugin's built front end, which ``npm run build`` writes and the wheel carries."""

CONCENTRATIONS_M = tuple(10.0 ** (-3 + k / 8) for k in range(25))
"""The concentrations the plot samples, 1 mM to 1 M, eight to a decade."""


def summary(context: Context) -> dict[str, object]:
    """Return nanopnp's version, the open project's name and its studies."""
    project = context.project
    return {
        "nanopnp": __version__,
        "project": None if project is None else project.name,
        "studies": [] if project is None else list(project.items("study")),
    }


def debye(context: Context, valence: str = "1") -> dict[str, object]:
    """Return the plot of a z:z electrolyte's Debye length against its concentration.

    The shared plot, ``views:plot``, draws the scene; its table writes each value in the user's
    figures and number style.
    """
    z = int(valence)
    lengths = tuple(debye_length_nm(c, valence=z) for c in CONCENTRATIONS_M)
    chart = Chart(
        (Panel(Axis("concentration (M)", "log"), Axis("Debye length (nm)", "log")),),
        (Series("debye", f"{z}:{z} electrolyte", CONCENTRATIONS_M, lengths, "#2a78d6"),),
        label=f"The Debye length of a {z}:{z} electrolyte against its concentration",
    )
    return scenes.plot(chart, look=context.look)


def register(registrar: Registrar) -> None:
    """Register the plugin through the workbench plugins' door."""
    registrar.written_for(0)
    registrar.workbench_plugin("example", STATIC, api=0, reads={"summary": summary, "debye": debye})
