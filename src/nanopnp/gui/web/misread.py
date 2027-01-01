"""A value of a model's file that is not what its field takes: its text, and what belongs there."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.gui.web.fields import FIELDS, label_of
from nanopnp.io.models import HEADER_KEYS

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look

__all__ = ["Misread", "misread_at", "written_body"]

_QUANTITY = {
    "nm": "a length",
    "K": "a temperature",
    "M": "a concentration",
    "V": "a voltage",
    "ns": "a time",
}
"""What a field of each unit takes, in words."""


@dataclass(frozen=True)
class Misread:
    """A value of a model's file that its field cannot take, as the word ``wide`` for a length.

    Parameters
    ----------
    file
        The file that holds it, relative to the project's folder.
    text
        The value as the file writes it.
    takes
        What the field takes, such as ``a length``.
    unit
        The unit of what it takes, ``nm``; empty for none.
    """

    path: str
    file: str
    text: str
    takes: str
    unit: str = ""

    # What the field takes, in the unit the user has shown.
    def _taken(self, look: Look) -> str:
        return f"{self.takes} in {look.unit(self.unit)[0]}" if self.unit else self.takes

    def at_field(self, look: Look) -> str:
        """Return what the field says: the file, its text, and what replaces it."""
        do = "Turn it on or off" if self.takes == "on or off" else f"Enter {self._taken(look)}"
        return f"The file {self.file} contains “{self.text}”. {do} to replace it."

    def said(self, look: Look) -> str:
        """Return what the file holds and what the value takes, as the problems list says it."""
        return (
            f"{label_of(self.path)} is “{self.text}” in the file {self.file}, but it must be "
            f"{self._taken(look)}."
        )

    @property
    def others_held(self) -> str:
        """Return why the file's other values cannot be set before this one is changed."""
        return f"The model is blocked. Change {label_of(self.path)} first."


def written_body(location: Path) -> dict[str, Any]:
    """Return the values a model's file writes, whether or not it loads, or none it holds."""
    try:
        raw = load_yaml(location.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    if not isinstance(raw, Mapping):
        return {}
    return {str(key): value for key, value in raw.items() if key not in HEADER_KEYS}


def misread_at(location: Path, root: Path, paths: Iterable[str]) -> Misread | None:
    """Return the first of a refusal's ``paths`` at which the file's value is not its field's."""
    body = written_body(location)
    for path in paths:
        spec = FIELDS.get(path)
        value: Any = body
        for part in path.split("."):
            value = value.get(part) if isinstance(value, Mapping) else None
        # A number's word of its own, as a mesh size's `auto`, is its field's hint.
        if spec is None or value is None or value == spec.hint:
            continue
        if spec.kind == "switch" and not isinstance(value, bool):
            takes, unit = "on or off", ""
        elif spec.kind == "number" and (
            isinstance(value, bool) or not isinstance(value, int | float)
        ):
            takes, unit = _QUANTITY.get(spec.unit, "a number"), spec.unit
        else:
            continue
        file = location.relative_to(root) if location.is_relative_to(root) else location
        return Misread(path, file.as_posix(), _text(value), takes, unit)
    return None


def _text(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, Mapping | list):
        return yaml.safe_dump(value, default_flow_style=True).strip()
    return str(value)
