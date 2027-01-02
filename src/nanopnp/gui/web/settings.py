"""The workbench's settings: one declared list, the user's file, and a project's values over it."""

from __future__ import annotations

import logging
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Any, Literal, cast

import yaml
from pydantic import AfterValidator, Field, JsonValue, TypeAdapter, ValidationError

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, RuledValueError
from nanopnp.core.paths import (
    LIBRARY_SETTING,
    RECENT_PROJECTS_KEPT,
    SETTINGS_FILENAME,
    config_root,
)
from nanopnp.core.plugins import PluginSetting, workbench_plugins
from nanopnp.gui.web.glossary import GLOSSARY
from nanopnp.io.case import said
from nanopnp.io.store import atomic_write_bytes

__all__ = [
    "SECTIONS",
    "SETTINGS",
    "SETTINGS_FILENAME",
    "Accent",
    "Setting",
    "Settings",
    "load",
    "plugin_settings",
    "register",
    "rows",
    "save",
    "search",
    "write_atomically",
]

logger = logging.getLogger(__name__)

Scope = Literal["user", "project", "both"]
"""Whose file holds a setting: the user's, the project's, or either, the project's winning."""

Applies = Literal["at once", "next run", "next start"]

Accent = Literal["violet", "amber"]
"""The accent of the shipped themes."""

SECTIONS: dict[str, str] = {
    "appearance": "Appearance and accessibility",
    "keyboard": "Keyboard and confirmations",
    "runs": "Runs and storage",
    "compute": "Compute",
    "numbers": "Units and numbers",
    "network": "Network",
}
"""The settings page's sections, by identifier, in the order it lists them."""


@dataclass(frozen=True)
class Setting:
    """One setting: where it is listed, whose file holds it, its default and its values.

    Parameters
    ----------
    keywords
        The words the search and the palette find it by, besides its title and description.
    adapter
        Validates a value read from a file or entered on the page.
    choices
        Each allowed value and its label, where the values are a list.
    applies
        When a change takes effect: ``at once``, at the ``next run`` or at the ``next start``.
    terms
        The ids of the glossary's terms the description uses, which the workbench marks.
    unit
        The unit of a number, written at the right of its box.
    hint
        A warning, or what an empty box stands for, kept in sight under the description.
    """

    id: str
    section: str
    title: str
    description: str
    keywords: tuple[str, ...]
    scope: Scope
    default: JsonValue
    adapter: TypeAdapter[Any]
    choices: Mapping[str, str] | None = None
    applies: Applies = "at once"
    terms: tuple[str, ...] = ()
    unit: str | None = None
    hint: str | None = None

    def validate(self, value: object) -> JsonValue:
        """Return ``value`` checked against the setting; ValidationError where it is not one."""
        checked: JsonValue = self.adapter.validate_python(value)
        return checked

    @property
    def per_project(self) -> bool:
        """Whether a project may set it."""
        return self.scope in ("project", "both")

    def words(self) -> str:
        """Return the text a search reads: title, description and keywords, in lower case."""
        return " ".join((self.title, self.description, self.hint or "", *self.keywords)).lower()


SETTINGS: dict[str, Setting] = {}
"""Every declared setting, by identifier; a later package or a plugin adds to it."""


def register(setting: Setting) -> Setting:
    """Declare a setting; InvalidValueError for a taken id, unknown section or term, bad default."""
    if setting.id in SETTINGS:
        raise InvalidValueError(f"The setting {setting.id} is declared already.")
    if setting.section not in SECTIONS:
        raise InvalidValueError(
            f"The setting {setting.id} names no section of the settings: {setting.section}."
        )
    setting.validate(setting.default)
    if setting.choices is not None and setting.default not in setting.choices:
        raise InvalidValueError(
            f"The default {setting.default} of the setting {setting.id} is not a choice."
        )
    listed = {term.id for term in GLOSSARY}
    if unlisted := [term for term in setting.terms if term not in listed]:
        raise InvalidValueError(f"{setting.id}: the glossary lists no term {', '.join(unlisted)}.")
    SETTINGS[setting.id] = setting
    return setting


PLUGIN_SECTION = "plugin:"
"""The start of a plugin's section's identifier, ``plugin:<plugin>``."""

# A setting a plugin declares, ``<plugin>.<name>``: kept as read while no plugin declares it.
_PLUGIN_SETTING = re.compile(r"[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*")


def plugin_settings() -> tuple[Setting, ...]:
    """Declare each registered plugin's settings, ``<plugin>.<name>``, in a section of its title.

    The plugins' settings declared before are taken away first, so the list follows the
    plugins registered now. Raises InvalidValueError where a plugin's setting is refused.
    """
    for identifier in [k for k, v in SETTINGS.items() if v.section.startswith(PLUGIN_SECTION)]:
        del SETTINGS[identifier]
    for section in [k for k in SECTIONS if k.startswith(PLUGIN_SECTION)]:
        del SECTIONS[section]
    declared: list[Setting] = []
    for plugin in workbench_plugins():
        if not plugin.settings:
            continue
        section = f"{PLUGIN_SECTION}{plugin.name}"
        SECTIONS[section] = plugin.title
        declared.extend(
            register(_declared(plugin.name, plugin.title, section, each))
            for each in plugin.settings
        )
    return tuple(declared)


def _declared(plugin: str, title: str, section: str, each: PluginSetting) -> Setting:
    adapter: TypeAdapter[Any]
    choices: dict[str, str] | None = None
    if each.kind == "boolean":
        adapter = _BOOL
    elif each.kind == "number":
        adapter = TypeAdapter(Annotated[float, Field(ge=each.minimum, le=each.maximum)])
    elif each.kind == "text":
        adapter = TypeAdapter(Annotated[str, Field(max_length=4096)])
    else:
        offered = tuple(each.choices or ())
        choices = {value: value for value in offered}

        def chosen(value: str) -> str:
            if value not in offered:
                raise RuledValueError(f"Choose one of: {', '.join(offered)}.")
            return value

        adapter = TypeAdapter(Annotated[str, AfterValidator(chosen)])
    return Setting(
        f"{plugin}.{each.name}",
        section,
        each.title,
        each.description,
        (title.lower(), plugin),
        "both" if each.scope == "project" else "user",
        each.default,
        adapter,
        choices,
        each.applies,
    )


def search(text: str) -> tuple[Setting, ...]:
    """Return the settings whose title, description or keywords hold every word of ``text``."""
    words = text.lower().split()
    return tuple(s for s in SETTINGS.values() if all(word in s.words() for word in words))


def rows(section: str) -> tuple[Setting, ...]:
    """Return one section's settings, in the order they were declared."""
    return tuple(s for s in SETTINGS.values() if s.section == section)


_BOOL: TypeAdapter[Any] = TypeAdapter(bool)

register(
    Setting(
        "theme",
        "appearance",
        "Theme",
        "Light, dark or a theme of your own.",
        ("colour", "color", "dark", "light", "palette"),
        "user",
        "system",
        TypeAdapter(Annotated[str, Field(min_length=1, max_length=64)]),
        {"system": "Follow the system", "light": "Light", "dark": "Dark"},
    )
)
register(
    Setting(
        "accent",
        "appearance",
        "Accent colour",
        "Colour of selections, buttons and links. Amber looks more like the warning colour than "
        "Violet does.",
        ("accent", "violet", "purple", "amber", "orange", "highlight"),
        "user",
        "violet",
        TypeAdapter(Accent),
        {"violet": "Violet", "amber": "Amber"},
    )
)
register(
    Setting(
        "density",
        "appearance",
        "Row height",
        "Also sets the height of buttons and boxes.",
        ("density", "compact", "rows", "size"),
        "user",
        "medium",
        TypeAdapter(Literal["medium", "compact"]),
        {"medium": "Medium", "compact": "Compact"},
    )
)
register(
    Setting(
        "spacing",
        "appearance",
        "Group spacing",
        "Tight shows more of a panel.",
        ("spacing", "tight", "padding", "gaps"),
        "user",
        "default",
        TypeAdapter(Literal["default", "tight"]),
        {"default": "Default", "tight": "Tight"},
    )
)
register(
    Setting(
        "charge_colours",
        "appearance",
        "Charge colours",
        "Used in the 3D view, maps of signed quantities and saved figures.",
        ("colour map", "red", "blue", "positive", "negative", "electrostatics"),
        "user",
        "blue-positive",
        TypeAdapter(Literal["blue-positive", "red-positive"]),
        {
            "blue-positive": "Positive blue, negative red",
            "red-positive": "Positive red, negative blue",
        },
    )
)
register(
    Setting(
        "viewer_background",
        "appearance",
        "3D view background",
        "Behind the molecule and mesh views.",
        ("viewer", "canvas", "black", "white"),
        "user",
        "near-black",
        TypeAdapter(Literal["near-black", "theme", "white"]),
        {"near-black": "Near-black", "theme": "The theme's", "white": "White"},
    )
)
register(
    Setting(
        "reduced_motion",
        "appearance",
        "Reduced motion",
        "Animation of panels and menus.",
        ("animation", "motion", "accessibility"),
        "user",
        "system",
        TypeAdapter(Literal["system", "on", "off"]),
        {"system": "Follow the system", "on": "Reduce motion", "off": "Full motion"},
    )
)
register(
    Setting(
        "keys",
        "keyboard",
        "Keyboard shortcuts",
        "The keys that run each command.",
        ("shortcuts", "keybindings", "chords", "hotkeys"),
        "user",
        {},
        TypeAdapter(dict[str, str]),
    )
)
register(
    Setting(
        "confirm",
        "keyboard",
        "Ask before resetting or quitting",
        "When off, Reset layout, Cancel all, Quit and plugin actions run without asking.",
        ("guard", "confirm", "reset", "quit"),
        "user",
        True,
        _BOOL,
    )
)
register(
    Setting(
        "recent_projects",
        "runs",
        "Recent projects",
        "Number of projects listed on the welcome screen and in dialogs.",
        ("recent", "history", "projects"),
        "user",
        8,
        TypeAdapter(Annotated[int, Field(ge=1, le=RECENT_PROJECTS_KEPT)]),
        terms=("project",),
    )
)
register(
    Setting(
        "open_last_project",
        "runs",
        "Open the last project at start",
        "Unless nanopnp is started with a project.",
        ("startup", "start", "reopen", "projects"),
        "user",
        True,
        _BOOL,
        applies="next start",
    )
)


def _folder(value: str) -> str:
    try:
        full = not value or Path(value).expanduser().is_absolute()
    except RuntimeError:  # ~name, of a user this computer does not know
        full = False
    if not full:
        raise RuledValueError("Enter the folder's full path.", rule=("FR-50",))
    return value


register(
    Setting(
        LIBRARY_SETTING,
        "runs",
        "Your library's folder",
        "Contains the models you share between projects.",
        ("library", "models", "folder", "share", "path"),
        "user",
        "",
        TypeAdapter(Annotated[str, Field(max_length=4096), AfterValidator(_folder)]),
        hint="Blank: the folder beside these settings.",
    )
)
register(
    Setting(
        "store_cap_gb",
        "runs",
        "Storage limit",
        "Deletes the oldest unused results first.",
        ("store", "disk", "cache", "storage", "limit", "clean", "gb"),
        "both",
        None,
        TypeAdapter(Annotated[float, Field(ge=0.5, le=10_000)] | None),
        unit="GB",
        applies="next run",
        hint="Blank: no limit.",
    )
)
register(
    Setting(
        "watch_store_folders",
        "runs",
        "Watch storage folder",
        "Checks every 5 seconds.",
        ("store", "watch", "follow", "deleted", "removed", "clean", "disk"),
        "both",
        False,
        _BOOL,
        hint="Slow on network drives.",
    )
)
_COUNT: TypeAdapter[Any] = TypeAdapter(Annotated[int, Field(ge=1, le=64)])

register(
    Setting(
        "solves_at_once",
        "compute",
        "Parallel solves",
        "Further builds and runs are queued.",
        ("parallel", "concurrent", "queue", "processes", "workers", "builds"),
        "user",
        1,
        _COUNT,
        applies="next run",
        terms=("queue",),
    )
)
register(
    Setting(
        "threads_per_solve",
        "compute",
        "Threads per solve",
        "",
        ("threads", "cores", "cpu", "blas", "parallel", "performance"),
        "user",
        1,
        _COUNT,
        applies="next run",
        hint="More threads can change the last digits of a result.",
    )
)
register(
    Setting(
        "significant_figures",
        "numbers",
        "Significant figures",
        "Display only. Stored values keep every figure.",
        ("digits", "precision", "figures", "numbers"),
        "both",
        4,
        TypeAdapter(Annotated[int, Field(ge=2, le=10)]),
    )
)
register(
    Setting(
        "number_style",
        "numbers",
        "Number style",
        "How numbers and units are shown.",
        ("prefixes", "powers", "scientific", "units", "numbers"),
        "both",
        "prefixes",
        TypeAdapter(Literal["prefixes", "powers"]),
        {"prefixes": "Unit prefixes (12.5 nm)", "powers": "Powers of ten (1.25e-8 m)"},
    )
)

register(
    Setting(
        "units",
        "numbers",
        "Units",
        "Display and input only. Stored values keep their units.",
        ("units", "natural", "si", "molar", "coulomb", "concentration", "charge", "numbers"),
        "both",
        "natural",
        TypeAdapter(Literal["natural", "si"]),
        {"natural": "Natural (0.15 M, \u221212 e)", "si": "SI (150 mol m⁻³, \u22121.92 aC)"},
    )
)

register(
    Setting(
        "fetch_structures",
        "network",
        "Fetch structures by PDB ID",
        "Prepare structure downloads an entry by its PDB ID from RCSB (files.rcsb.org) or OPM "
        "(biomembhub.org). When off, no structure is downloaded.",
        ("network", "internet", "download", "fetch", "pdb", "rcsb", "opm", "databank", "structure"),
        "user",
        False,
        _BOOL,
    )
)


def _valid(values: Mapping[str, object], where: str, *, project: bool) -> dict[str, JsonValue]:
    kept: dict[str, JsonValue] = {}
    for key, value in values.items():
        setting = SETTINGS.get(str(key))
        if setting is None and not project and _PLUGIN_SETTING.fullmatch(str(key)) is not None:
            # A plugin's setting no plugin declares now is kept as read, and saved back, so a
            # plugin uninstalled for a while finds its values again.
            kept[str(key)] = cast("JsonValue", value)
            continue
        if setting is None or (project and not setting.per_project):
            logger.warning("%s: %s is ignored, as it is no setting here.", where, key)
            continue
        try:
            kept[setting.id] = setting.validate(value)
        except ValidationError as error:
            logger.warning(
                "%s: the setting %s is ignored: %s", where, setting.id, said(error.errors()[0])
            )
    return kept


@dataclass(frozen=True)
class Settings:
    """The user's values, and a project's over them where a setting's scope allows."""

    user: Mapping[str, JsonValue] = field(default_factory=dict)
    project: Mapping[str, JsonValue] = field(default_factory=dict)

    def value(self, identifier: str) -> JsonValue:
        """Return a setting's value: the project's, else the user's, else the default."""
        setting = SETTINGS[identifier]
        if setting.per_project and identifier in self.project:
            return self.project[identifier]
        return self.user.get(identifier, setting.default)

    def source(self, identifier: str) -> Literal["project", "user", "default"]:
        """Return whose value :meth:`value` gives."""
        if SETTINGS[identifier].per_project and identifier in self.project:
            return "project"
        return "user" if identifier in self.user else "default"

    def with_user(self, identifier: str, value: object) -> Settings:
        """Return these settings with the user's value of one setting replaced, checked first."""
        return Settings(
            {**self.user, identifier: SETTINGS[identifier].validate(value)}, self.project
        )

    def without_user(self, identifier: str) -> Settings:
        """Return these settings with the user's value of one setting back at its default."""
        return Settings({k: v for k, v in self.user.items() if k != identifier}, self.project)

    def with_project(self, values: Mapping[str, object], where: str = "the project") -> Settings:
        """Return the user's values with a project's over them; an invalid value is dropped."""
        return Settings(self.user, _valid(values, where, project=True))

    @property
    def theme(self) -> str:
        """The chosen theme's name, or ``system``."""
        return str(self.value("theme"))

    @property
    def accent(self) -> Accent:
        """``violet`` or ``amber``."""
        return cast("Accent", self.value("accent"))

    @property
    def density(self) -> str:
        """``medium`` or ``compact``."""
        return str(self.value("density"))

    @property
    def spacing(self) -> str:
        """``default`` or ``tight``."""
        return str(self.value("spacing"))

    @property
    def viewer_background(self) -> str:
        """``near-black``, ``theme`` or ``white``."""
        return str(self.value("viewer_background"))

    @property
    def reduced_motion(self) -> str:
        """``system``, ``on`` or ``off``."""
        return str(self.value("reduced_motion"))

    @property
    def keys(self) -> dict[str, str]:
        """The user's key bindings, by command identifier."""
        chosen = self.value("keys")
        return {str(k): str(v) for k, v in chosen.items()} if isinstance(chosen, dict) else {}


def write_atomically(target: Path, text: str) -> None:
    """Write ``text`` to ``target`` through a temporary file, so a reader never sees half of it."""
    target.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(target, text.encode("utf-8"))


def load() -> Settings:
    """Read the user's settings; each entry is checked alone, and one that fails is dropped."""
    path = config_root() / SETTINGS_FILENAME
    try:
        raw: Any = load_yaml(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        return Settings()
    except (OSError, ValueError, yaml.YAMLError) as error:
        logger.warning("The settings in %s are ignored: %s", path, error)
        return Settings()
    if not isinstance(raw, Mapping):
        logger.warning("The settings in %s are ignored, as the file is not a mapping.", path)
        return Settings()
    return Settings(_valid(raw, str(path), project=False))


def _reads(path: Path) -> bool:
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except (ValueError, yaml.YAMLError):
        return False
    return raw is None or isinstance(raw, Mapping)


def save(settings: Settings) -> Path:
    """Write the user's values and return the file; a project's values stay in its own file.

    A file that does not read, whose values are not in ``settings``, is kept beside it as ``.bak``.
    """
    path = config_root() / SETTINGS_FILENAME
    if path.is_file() and not _reads(path):
        kept = path.with_name(f"{path.name}.bak")
        path.replace(kept)
        logger.warning("The settings that do not read are kept as %s.", kept)
    write_atomically(path, yaml.safe_dump(dict(settings.user), sort_keys=False))
    return path
