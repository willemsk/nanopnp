"""Where the workbench's static files are: the assets folder and the design tokens."""

from __future__ import annotations

from pathlib import Path

from nanopnp.gui.web.theme import TOKENS

__all__ = ["ASSETS", "TOKENS"]

ASSETS = Path(__file__).resolve().parent / "assets"
