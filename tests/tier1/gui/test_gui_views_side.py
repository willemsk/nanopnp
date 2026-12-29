"""The shared views' own reads, no browser."""

from __future__ import annotations

from typing import cast

from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.views import ViewsSide


def test_ver103_r_a_rulers_three_numbers_are_its_ends_differences_and_distance() -> None:
    # An end read for the other, or a radius for a height, gives three plausible lengths.
    context = Context(project=None, look=Look())
    side = ViewsSide(cast("Opened", None))
    assert side.ruler(context, 3.5, -2.0, 0.5, 2.0) == {
        "dr": "\N{MINUS SIGN}3.00\N{NARROW NO-BREAK SPACE}nm",
        "dz": "4.00\N{NARROW NO-BREAK SPACE}nm",
        "distance": "5.00\N{NARROW NO-BREAK SPACE}nm",
    }
