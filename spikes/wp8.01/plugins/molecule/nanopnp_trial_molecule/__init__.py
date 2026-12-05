"""A workbench plugin: where its prebuilt files are, and what the page needs to load them."""

from importlib.metadata import version
from pathlib import Path


def plugin() -> dict:
    """Describe this plugin to the server. ``manifest`` goes to the page unchanged.

    ``molstar.js`` and ``molstar.css`` sit beside the module unmodified, the files the workbench
    ships; the module loads the script itself, once, when the first view opens.
    """
    return {
        "name": "molecule",
        "version": version("nanopnp-trial-molecule"),
        "path": Path(__file__).parent / "static",
        "manifest": {"module": "index.js", "styles": ["molstar.css"], "api": 1},
    }
