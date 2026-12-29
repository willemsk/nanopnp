"""The words that refuse a file of an earlier release: what it declares and the lines to edit."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

CASE_SCHEMAS: tuple[str, ...] = ("nanopnp/case/v0.6", "nanopnp/case/v0.8")
"""The case schemas of earlier releases."""

MODEL_SCHEMAS: Mapping[str, tuple[str, ...]] = {
    "physics": ("nanopnp/physics-model/v0.6", "nanopnp/physics-model/v0.8")
}
"""The schemas of earlier releases for each kind of model whose schema has changed."""

# Under an earlier schema the first term held the drift that the second holds now.
_NERNST_PLANCK, _MIGRATION = "Nernst\N{EN DASH}Planck", "Migration"


def lines_to_edit(body: Mapping[str, Any], schema: str, lists: Sequence[str]) -> str:
    """Return the refusal of a case or a model of an earlier release.

    Parameters
    ----------
    schema
        The schema this version reads.
    lists
        The paths of the file's lists of terms, each of which may lack the migration.
    """
    short = [path for path in lists if _lacks_migration(body, path)]
    added = f"add {_MIGRATION} after {_NERNST_PLANCK} in {' and in '.join(short)}"
    return (
        f"The schema is {body['schema']!r}, of an earlier release. This version reads {schema!r}. "
        f"To open the file, declare {schema!r}{f', and {added}' if short else ''}. The file is "
        "unchanged."
    )


def solved_earlier(declared: str, schema: str) -> str:
    """Return the refusal of a solved run whose recorded case declares an earlier schema."""
    return (
        f"The run was solved from a case under {declared!r}, of an earlier release. This version "
        f"reads {schema!r}. Open the run in the version that solved it, or solve its study "
        "again. The run is unchanged."
    )


def _lacks_migration(body: Mapping[str, Any], path: str) -> bool:
    found: object = body
    for key in path.split("."):
        found = found.get(key) if isinstance(found, Mapping) else None
    return isinstance(found, list) and _NERNST_PLANCK in found and _MIGRATION not in found
