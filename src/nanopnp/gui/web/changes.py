"""The changed values of a project's items, as the workbench's changed list shows them."""

from __future__ import annotations

from nanopnp.api.project import Project
from nanopnp.core.errors import UnknownNameError
from nanopnp.io.case_paths import SEQUENCE_INDEX
from nanopnp.io.defaults import Change
from nanopnp.io.project import ItemKind
from nanopnp.io.variables import field_unit

__all__ = ["KINDS", "listed_changes", "unit_of"]

KINDS: tuple[tuple[ItemKind, str], ...] = (
    ("molecular", "Molecular models"),
    ("continuum", "Continuum models"),
    ("physics", "Physics models"),
    ("study", "Studies"),
    ("comparison", "Comparisons"),
)
"""Each kind of item and its heading, in the order the project tree lists them."""


def listed_changes(
    project: Project, refused: frozenset[str] = frozenset()
) -> list[tuple[str, tuple[Change, ...] | None]]:
    """Return each item's changed values: a study's overrides and own keys, not its models'.

    An item that does not load, or one of ``refused`` (``<kind>/<name>``, the items the problems
    list holds), is listed with None: its values are not counted.
    """
    listed: list[tuple[str, tuple[Change, ...] | None]] = []
    for kind, _ in KINDS:
        for name in project.items(kind):
            if f"{kind}/{name}" in refused:
                listed.append((f"{kind}/{name}", None))
                continue
            try:
                found = project.changes(kind, name)
                if kind == "study" and project.studies.case(name).models_record is not None:
                    # Its models' values are listed under each model; its own keys here, as
                    # Study setup marks them.
                    found = tuple(c for c in found if c.kind == "override" or c.owner == "study")
            except Exception:  # an item that does not load is listed as a problem
                listed.append((f"{kind}/{name}", None))
                continue
            if found:
                listed.append((f"{kind}/{name}", found))
    return listed


def unit_of(path: str) -> str | None:
    """Return the unit of a case path's number, or None where the leaf takes no number."""
    # The unit table names a sequence's fields at its first index.
    generic = ".".join(SEQUENCE_INDEX if part.isdigit() else part for part in path.split("."))
    try:
        return field_unit(generic)
    except UnknownNameError:  # a leaf that takes no number
        return None
