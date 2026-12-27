"""Filesystem locations of packaged data and of the result store."""

from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path, PurePath, PureWindowsPath

import yaml

from nanopnp.core.errors import MissingFileError

_PACKAGE_ROOT = Path(__file__).resolve().parent.parent
_PACKAGED_DATA = _PACKAGE_ROOT / "data"
_REPO_DATA = _PACKAGE_ROOT.parents[1] / "data"
_REPO_TEST_STRUCTURES = _PACKAGE_ROOT.parents[1] / "tests" / "data" / "structures"

LICENCE_NOTICE: Path = _PACKAGE_ROOT / "THIRD-PARTY-LICENSES.md"
"""The installation's licence notice, which hatchling packs from ``src/nanopnp/``."""

DATA_DIR: Path = _PACKAGED_DATA if _PACKAGED_DATA.is_dir() else _REPO_DATA

CORRECTIONS_DIR: Path = DATA_DIR / "corrections"


GEOMETRY_DIR: Path = DATA_DIR / "geometry"


RADII_DIR: Path = DATA_DIR / "radii"


CHARGE_DIR: Path = DATA_DIR / "charge"


STRUCTURES_DIR: Path = DATA_DIR / "structures"


PRESETS_DIR: Path = DATA_DIR / "library"


def available_corrections() -> tuple[str, ...]:
    """Return the names of every installed correction parameter file, sorted."""
    try:
        # Each check of a case asks; a file added or removed moves the folder's time.
        return _corrections_in(CORRECTIONS_DIR, CORRECTIONS_DIR.stat().st_mtime_ns)
    except OSError:
        return ()


@lru_cache(maxsize=4)
def _corrections_in(folder: Path, _moved: int) -> tuple[str, ...]:
    return tuple(sorted(path.stem for path in folder.glob("*.yaml")))


def correction_file(name: str) -> Path:
    """Return the path of an installed correction ``<name>.yaml``; MissingFileError if absent."""
    path = CORRECTIONS_DIR / f"{name}.yaml"
    if not path.is_file():
        raise MissingFileError(f"No correction file {name!r} is in {CORRECTIONS_DIR}.")
    return path


def names_a_path(name: str) -> bool:
    """Return whether a correction name is a file path rather than an installed file's name."""
    return name.endswith(".yaml")


def correction_identity(name: str) -> str:
    """Return the identity a correction name carries into an artefact key.

    An installed file's name is its own identity. A path is not: the same file beside two copies
    of one case would key two artefacts for one calculation, so a path stands for its file's name
    alone, and the file's content hash in the artefact's inputs carries what it holds.
    """
    return Path(name).name if names_a_path(name) else name


def reads_a_file(name: str) -> bool:
    """Return whether a correction model name is read from a file: a path, or an installed one."""
    return names_a_path(name) or name in available_corrections()


def correction_source(name: str, *, base: Path | None = None) -> Path:
    """Return the file a correction name stands for.

    A name ending in ``.yaml`` is a path, relative to ``base`` (the working directory when
    ``None``) or absolute; any other is an installed file's name.

    Raises
    ------
    MissingFileError
        If no such file exists.
    """
    if not names_a_path(name):
        return correction_file(name)
    path = Path(name)
    if not path.is_absolute():
        path = (base if base is not None else Path.cwd()) / path
    path = path.resolve()
    if not path.is_file():
        raise MissingFileError(f"No correction file is at {path}.")
    return path


def profile_file(name: str) -> Path:
    """Return the path of a named pore-profile fixture; MissingFileError if not installed."""
    path = GEOMETRY_DIR / f"{name}.yaml"
    if not path.is_file():
        raise MissingFileError(f"No geometry profile {name!r} is in {GEOMETRY_DIR}.")
    return path


def radii_file(name: str) -> Path:
    """Return the path of a named radius set; MissingFileError if not installed."""
    path = RADII_DIR / f"{name}.yaml"
    if not path.is_file():
        raise MissingFileError(f"No radius set {name!r} is in {RADII_DIR}.")
    return path


def charge_data_file(name: str) -> Path:
    """Return the path of a named charge data file; MissingFileError if not installed."""
    path = CHARGE_DIR / name
    if not path.is_file():
        raise MissingFileError(f"No charge data file {name!r} is in {CHARGE_DIR}.")
    return path


def structure_file(name: str) -> Path:
    """Return the path of a named structure file; MissingFileError if none is installed.

    ``name`` is a file name, such as ``2wcd.pdb.gz``, or a bare stem read as ``<stem>.pdb``.
    In a development checkout, ``tests/data/structures/`` is searched after the packaged ones.
    """
    # The name as given first, so a stem with a dot in it is still read as a stem.
    file_names = (name,) if name.endswith(".pdb") else (name, f"{name}.pdb")
    places = [STRUCTURES_DIR]
    if _REPO_DATA.is_dir() and _REPO_TEST_STRUCTURES.is_dir():
        places.append(_REPO_TEST_STRUCTURES)
    for place in places:
        for file_name in file_names:
            if (place / file_name).is_file():
                return place / file_name
    searched = ", ".join(str(place) for place in places)
    tried = " or ".join(repr(file_name) for file_name in file_names)
    raise MissingFileError(f"No structure file {tried} is in {searched}.")


STORE_ROOT_VARIABLE = "NANOPNP_STORE"

DEFAULT_STORE_DIRNAME = "nanopnp-store"


def without_root(text: str, root: PurePath) -> str:
    """Return ``text`` with each path inside the folder ``root`` written from that folder.

    A Windows path is found with either separator, and as an ``OSError`` writes it, with each
    backslash doubled. The rest of the path keeps the separators it has.
    """
    if not isinstance(root, PureWindowsPath):
        return text.replace(f"{root}/", "")
    native = f"{root}\\"
    for prefix in (native.replace("\\", "\\\\"), native, f"{root}/", f"{root.as_posix()}/"):
        text = text.replace(prefix, "")
    return text


def store_root() -> Path:
    """Return the artefact store root: ``$NANOPNP_STORE``, else ``./nanopnp-store``."""
    configured = os.environ.get(STORE_ROOT_VARIABLE)
    if configured:
        return Path(configured).expanduser().resolve()
    return (Path.cwd() / DEFAULT_STORE_DIRNAME).resolve()


CONFIG_VARIABLE = "NANOPNP_CONFIG"

LAST_PROJECT_FILENAME = "last-project"


def config_root() -> Path:
    """Return the per-user configuration directory: ``$NANOPNP_CONFIG``, else the platform's."""
    configured = os.environ.get(CONFIG_VARIABLE)
    if configured:
        return Path(configured).expanduser().resolve()
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return (base / "nanopnp").resolve()


LIBRARY_VARIABLE = "NANOPNP_LIBRARY"

LIBRARY_DIRNAME = "library"

SETTINGS_FILENAME = "workbench.yaml"
"""The user's settings, in :func:`config_root`."""

LIBRARY_SETTING = "library_folder"
"""The setting that names the folder of the user's library of models."""


def library_root() -> Path:
    """Return the folder of the user's own library of models.

    It is ``$NANOPNP_LIBRARY``, else the folder the user's setting names, else ``library/`` in
    :func:`config_root`. A settings file that does not read, or a folder in it that is not
    absolute, counts as no setting.
    """
    configured = os.environ.get(LIBRARY_VARIABLE)
    if configured:
        return Path(configured).expanduser().resolve()
    # Imported here: the command line imports this module, and starts without the reader.
    from nanopnp.core.documents import load_yaml

    try:
        held = load_yaml((config_root() / SETTINGS_FILENAME).read_text(encoding="utf-8"))
        named = held.get(LIBRARY_SETTING) if isinstance(held, dict) else None
        if isinstance(named, str) and (folder := Path(named).expanduser()).is_absolute():
            return folder.resolve()
    except (OSError, ValueError, RuntimeError, yaml.YAMLError):
        # No settings file, one that does not read, or a home folder that is not known.
        pass
    return config_root() / LIBRARY_DIRNAME


RECENT_PROJECTS_FILENAME = "recent-projects"

RECENT_PROJECTS_KEPT = 30
"""How many project folders the recent list keeps; a setting shows fewer."""


def _recorded() -> list[Path]:
    try:
        text = (config_root() / RECENT_PROJECTS_FILENAME).read_text(encoding="utf-8")
    except OSError:
        text = ""
    found = [Path(line) for line in text.splitlines() if line.strip()]
    if not found:
        # The single-entry file an earlier release wrote.
        try:
            older = (config_root() / LAST_PROJECT_FILENAME).read_text(encoding="utf-8").strip()
        except OSError:
            older = ""
        found = [Path(older)] if older else []
    return found


def recent_projects(limit: int = RECENT_PROJECTS_KEPT) -> tuple[Path, ...]:
    """Return the project folders the workbench opened, newest first, skipping any now gone."""
    return tuple(folder for folder in _recorded() if folder.is_dir())[:limit]


def last_project() -> Path | None:
    """Return the project folder the workbench opened last, or None if it is gone or unrecorded."""
    recent = recent_projects(1)
    return recent[0] if recent else None


def remember_project(folder: Path) -> None:
    """Put ``folder`` first among the recent projects, the one opened when given none."""
    root = config_root()
    root.mkdir(parents=True, exist_ok=True)
    chosen = folder.resolve()
    kept = [chosen, *(path for path in _recorded() if path != chosen)][:RECENT_PROJECTS_KEPT]
    text = "".join(f"{path}\n" for path in kept)
    temporary = root / f".{RECENT_PROJECTS_FILENAME}.{os.getpid()}.tmp"
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(root / RECENT_PROJECTS_FILENAME)


REFERENCE_DATA_VARIABLE = "NANOPNP_REFERENCE_DATA"


def reference_data_root() -> Path | None:
    """Return the reference-data directory named by ``$NANOPNP_REFERENCE_DATA``, or None."""
    configured = os.environ.get(REFERENCE_DATA_VARIABLE)
    if not configured:
        return None
    root = Path(configured).expanduser().resolve()
    return root if root.is_dir() else None


def reference_file(name: str) -> Path | None:
    """Return an archived reference file by name, or None if the archive is absent."""
    root = reference_data_root()
    if root is None:
        return None
    path = root / name
    return path if path.is_file() else None


STRUCTURE_SERVER_VARIABLE = "NANOPNP_STRUCTURE_SERVER"

DEFAULT_STRUCTURE_SERVER = "https://files.rcsb.org/download"


def structure_server() -> str:
    """Return the address structures are fetched from: ``$NANOPNP_STRUCTURE_SERVER``, else RCSB's.

    The address is the folder that holds ``<ID>.cif.gz``, without its trailing slash.
    """
    configured = os.environ.get(STRUCTURE_SERVER_VARIABLE, "").strip()
    return (configured or DEFAULT_STRUCTURE_SERVER).rstrip("/")


OPM_SERVER_VARIABLE = "NANOPNP_OPM_SERVER"

DEFAULT_OPM_SERVER = "https://biomembhub.org/shared/opm-assets/pdb"


def opm_server() -> str:
    """Return the address OPM's structures are fetched from: ``$NANOPNP_OPM_SERVER``, else OPM's.

    The address is the folder that holds ``<id>.pdb``, without its trailing slash.
    """
    configured = os.environ.get(OPM_SERVER_VARIABLE, "").strip()
    return (configured or DEFAULT_OPM_SERVER).rstrip("/")
