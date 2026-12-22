"""A value of a model's file that is not what its field takes: its text, and what belongs there."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.gui.web.fields import FIELDS, label_of
from nanopnp.io.models import HEADER_KEYS

__all__ = ["Misread", "misread_at", "written_body"]

_QUANTITY = {
    "nm": "a length in nm",
    "K": "a temperature in K",
    "M": "a concentration in M",
    "V": "a voltage in V",
    "ns": "a time in ns",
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
        What the field takes, such as ``a length in nm``.
    """

    path: str
    file: str
    text: str
    takes: str

    @property
    def at_field(self) -> str:
        """Return what the field says: the file, its text, and what replaces it."""
        do = "Turn it on or off" if self.takes == "on or off" else f"Type {self.takes}"
        return f"The file {self.file} holds “{self.text}”. {do}: it replaces “{self.text}”."

    @property
    def said(self) -> str:
        """Return what the file holds and what the value takes, for a file no form shows."""
        return f"The file {self.file} holds “{self.text}”, and this value takes {self.takes}."

    @property
    def as_problem(self) -> str:
        """Return what the problems' list says of it, beside the field's own link."""
        return (
            f"{self.said} Change it in its form. To use an expression, give it as an override in "
            "the study."
        )

    @property
    def others_held(self) -> str:
        """Return why the file's other values cannot be set before this one is changed."""
        return f"The model's file does not load. Change {label_of(self.path)} first."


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
            takes = "on or off"
        elif spec.kind == "number" and (
            isinstance(value, bool) or not isinstance(value, int | float)
        ):
            takes = _QUANTITY.get(
                spec.unit, f"a number in {spec.unit}" if spec.unit else "a number"
            )
        else:
            continue
        file = location.relative_to(root) if location.is_relative_to(root) else location
        return Misread(path, file.as_posix(), _text(value), takes)
    return None


def _text(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, Mapping | list):
        return yaml.safe_dump(value, default_flow_style=True).strip()
    return str(value)
