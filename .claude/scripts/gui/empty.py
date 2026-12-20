"""An empty project, the new molecular model's fixture (WP8.14's D13): no item at all.

    uv run python .claude/scripts/gui/empty.py <folder>

``build(folder)`` creates a project named ``empty`` in ``folder``, a missing or empty folder, and
returns its root. ``render_workbench.py`` builds one for each server of a states file that names
``{"project": "empty"}``, where the + of *Molecular models* makes the project's first model.
"""

from __future__ import annotations

import sys
from pathlib import Path

from nanopnp.api.project import Project

NAME = "empty"


def build(folder: str | Path) -> Path:
    """Create the empty project in ``folder`` and return its root."""
    return Project.create(folder, NAME).root


if __name__ == "__main__":
    print(build(sys.argv[1]))
