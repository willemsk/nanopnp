"""A workbench plugin: its prebuilt files and how to load them."""  # noqa: N999

from importlib.metadata import version
from pathlib import Path


def plugin() -> dict:
    """Describe this plugin to the server. ``manifest`` goes to the page unchanged."""
    return {
        "name": "NAME",
        "version": version("kitspike-NAME"),
        "path": Path(__file__).parent / "static",
        # What the host's loader needs: for a plain module, {"module": "index.js"}; for a federated
        # extension, whatever its loader reads (the remote entry's file, the exposed module, ...).
        "manifest": {"module": "index.js"},
    }
