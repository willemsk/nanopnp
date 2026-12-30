"""The skill that teaches an assistant the commands of nanopnp, and its copies elsewhere."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

__all__ = ["Held", "copy_skill", "held_copy", "skill_folder"]

Held = Literal["absent", "same", "differs"]
"""What a folder holds of the skill."""


def skill_folder() -> Path:
    """Return the skill's folder as nanopnp ships it."""
    return Path(__file__).parent / "nanopnp"


def held_copy(folder: Path) -> Held:
    """Return whether a folder holds a copy of the skill, and whether that is the shipped one."""
    shipped = _files()
    held = {name: folder / name for name in shipped if (folder / name).is_file()}
    if not held:
        return "absent"
    same = {name: file.read_bytes() for name, file in held.items()} == shipped
    return "same" if same else "differs"


def copy_skill(folder: Path) -> None:
    """Write the skill into a folder, which is made where it is missing, over a copy there."""
    for name, data in _files().items():
        file = folder / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)


def _files() -> dict[str, bytes]:
    root = skill_folder()
    return {
        file.relative_to(root).as_posix(): file.read_bytes()
        for file in sorted(root.rglob("*"))
        if file.is_file()
    }
