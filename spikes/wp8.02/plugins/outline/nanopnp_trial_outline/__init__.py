"""A workbench plugin: where its prebuilt files are, and what the page needs to load them."""

from importlib.metadata import version
from pathlib import Path


def plugin() -> dict:
    """Describe this plugin to the server. ``manifest`` goes to the page unchanged."""
    return {
        "name": "outline",
        "version": version("nanopnp-trial-outline"),
        "path": Path(__file__).parent / "static",
        "manifest": {"module": "index.js", "api": 1},
    }
