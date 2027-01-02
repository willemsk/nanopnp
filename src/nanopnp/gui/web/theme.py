"""The workbench's themes: the two shipped with the tokens, and the user's own."""

from __future__ import annotations

import functools
import logging
import re
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import config_root
from nanopnp.gui.web.settings import Accent, write_atomically

__all__ = [
    "COLOUR_TITLES",
    "THEME_SCHEMA",
    "TOKENS",
    "Theme",
    "css",
    "duplicate",
    "load",
    "own_accent",
    "save",
    "shipped",
    "user_themes",
]

THEME_SCHEMA: Literal["nanopnp/workbench-theme/v0.6"] = "nanopnp/workbench-theme/v0.6"
THEMES_FOLDER = "themes"
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
TOKEN_NAME = re.compile(r"^[a-z0-9-]+$")
_TOKEN = re.compile(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\s*;")

logger = logging.getLogger(__name__)

# The wheel carries the design's tokens beside this module; a checkout reads the design's own copy.
_BESIDE = Path(__file__).resolve().parent / "tokens.css"
TOKENS = (
    _BESIDE
    if _BESIDE.is_file()
    else Path(__file__).resolve().parents[4] / "docs" / "design" / "tokens.css"
)
"""The design's tokens, whose light and dark blocks, with each accent's, are the shipped themes."""

COLOUR_TITLES = {
    "bg": "Background",
    "panel": "Panel",
    "sel": "Selection",
    "line": "Divider",
    "control-edge": "Control edge",
    "ink": "Text",
    "muted": "Quiet text",
    "accent": "Accent",
    "accent-ink": "Text on the accent",
    "focus": "Focus ring",
    "ok": "Done",
    "warn": "Warning",
    "err": "Error",
    "info": "Information",
    "changed": "Changed mark",
    "canvas-3d": "3D view background",
    "canvas-3d-ink": "3D view text",
    "canvas-plot": "Plot background",
    "canvas-plot-ink": "Plot text",
    "canvas-plot-isolevel": "Plot: isolevel line",
    "code-keyword": "Code: keywords",
    "code-string": "Code: strings",
    "code-number": "Code: numbers",
    "code-comment": "Code: comments",
    "code-builtin": "Code: builtins",
    "code-name": "Code: defined names",
}
"""Each theme colour's title in the settings; a colour not listed is titled by its token."""


class Theme(BaseModel):
    """A theme: a base (light or dark) and the colour tokens it sets over the default's."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_: Literal["nanopnp/workbench-theme/v0.6"] = Field(default=THEME_SCHEMA, alias="schema")
    name: str
    base: Literal["light", "dark"]
    colours: dict[str, str] = {}


def _block(text: str, opener: str) -> str:
    start = text.index(opener)
    return text[start : text.index("}", start)]


def shipped(accent: Accent = "violet") -> dict[str, Theme]:
    """Return the light and dark themes with this accent, read from the tokens the pages load."""
    return {name: theme.model_copy(deep=True) for name, theme in _shipped(accent).items()}


@functools.cache
def _shipped(accent: Accent) -> dict[str, Theme]:
    text = TOKENS.read_text(encoding="utf-8")
    light = dict(_TOKEN.findall(_block(text, ":root {")))
    dark = {**light, **dict(_TOKEN.findall(_block(text, ':root[data-theme="dark"] {')))}
    # The default accent's colours stand in the two blocks above; any other is laid over them.
    if accent != "violet":
        light |= dict(_TOKEN.findall(_block(text, f':root[data-accent="{accent}"] {{')))
        opener = f':root[data-theme="dark"][data-accent="{accent}"] {{'
        dark |= dict(_TOKEN.findall(_block(text, opener)))
    return {
        "light": Theme(name="light", base="light", colours=light),
        "dark": Theme(name="dark", base="dark", colours=dark),
    }


def _folder() -> Path:
    return config_root() / THEMES_FOLDER


def user_themes() -> dict[str, Theme]:
    """Return the user's themes by name; a file that does not read is left out.

    Read again only when a theme file changed, by the newest modification time in its folder.
    """
    folder = _folder()
    try:
        stamp = (
            max((path.stat().st_mtime_ns for path in folder.glob("*.yaml")), default=0),
            folder.stat().st_mtime_ns,
        )
    except OSError:
        stamp = (0, 0)
    cached = _USER_THEMES.get(folder)
    if cached is not None and cached[0] == stamp:
        return {name: theme.model_copy(deep=True) for name, theme in cached[1].items()}
    found = _read_user_themes(folder)
    _USER_THEMES[folder] = (stamp, found)
    return {name: theme.model_copy(deep=True) for name, theme in found.items()}


_USER_THEMES: dict[Path, tuple[tuple[int, int], dict[str, Theme]]] = {}


def _read_user_themes(folder: Path) -> dict[str, Theme]:
    found: dict[str, Theme] = {}
    for path in sorted(folder.glob("*.yaml")):
        try:
            raw: Any = load_yaml(path.read_text(encoding="utf-8"))
            theme = Theme.model_validate(raw)
        except (OSError, ValueError, yaml.YAMLError) as error:
            logger.warning("The theme %s is ignored: %s", path, error)
            continue
        if theme.name == path.stem and NAME.match(theme.name):
            found[theme.name] = theme
    return found


def load(name: str, accent: Accent = "violet") -> Theme | None:
    """Return the theme of this name, a user's or a shipped one with this accent, or None."""
    return {**shipped(accent), **user_themes()}.get(name)


def own_accent(name: str) -> bool:
    """Whether the theme of this name is the user's and sets an accent that the page draws."""
    if name in shipped():
        return False
    own = user_themes().get(name)
    return own is not None and HEX.match(own.colours.get("accent", "")) is not None


def save(theme: Theme) -> Path:
    """Write a user's theme; its name, base and colours are checked first.

    Raises
    ------
    InvalidValueError
        If the name is not a file name, shadows a shipped theme, or a colour is not ``#rrggbb``
        or not a token of the default theme.
    """
    if not NAME.match(theme.name) or theme.name in shipped():
        raise InvalidValueError(f"{theme.name} is not a name for a theme of your own.")
    known = shipped()["light"].colours
    for token, value in theme.colours.items():
        if token not in known:
            raise InvalidValueError(f"{token} is not a colour of a theme.")
        if not HEX.match(value):
            title = COLOUR_TITLES.get(token, token)
            raise InvalidValueError(f"{title} takes a colour as #rrggbb, not {value}.")
    path = _folder() / f"{theme.name}.yaml"
    dumped = theme.model_dump(mode="json", by_alias=True)
    write_atomically(path, yaml.safe_dump(dumped, sort_keys=False))
    _USER_THEMES.clear()
    return path


def duplicate(source: Theme) -> Theme:
    """Save a copy of a theme under a free name, ``<name>-copy``, and return it."""
    taken = {*shipped(), *user_themes()}
    name, number = f"{source.name}-copy", 1
    while name in taken:
        number += 1
        name = f"{source.name}-copy-{number}"
    theme = Theme(name=name, base=source.base, colours=dict(source.colours))
    save(theme)
    return theme


def css(theme: Theme) -> str:
    """Return the style rule that sets a user theme's colours on the root it is chosen for.

    A theme file is read from disk and may be hand-edited or shared, so only a token name and a
    ``#rrggbb`` value, as ``save`` accepts, reach the page.
    """
    lines = "".join(
        f"--{token}:{value};"
        for token, value in theme.colours.items()
        if TOKEN_NAME.match(token) and HEX.match(value)
    )
    return f':root[data-user-theme="{theme.name}"][data-theme]{{{lines}}}'
