"""A workbench plugin: where its prebuilt files are, and what the page needs to load them."""

import json
from importlib.metadata import version
from pathlib import Path

STATIC = Path(__file__).parent / "static"


def plugin() -> dict:
    """Describe this plugin to the server; ``manifest`` is the extension's ``jupyterlab._build``."""
    built = json.loads((STATIC / "package.json").read_text())
    return {
        "name": "fields",
        "version": version("kitspike-fields"),
        "path": STATIC,
        "manifest": {
            "package": built["name"],
            "api": built["kitspike"]["api"],
            **built["jupyterlab"]["_build"],
        },
    }
