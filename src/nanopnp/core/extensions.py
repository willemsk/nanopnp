"""The installed packages' extensions: found once a process, recorded, or refused by name."""

from __future__ import annotations

import importlib
import threading
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from importlib.metadata import EntryPoint, entry_points
from typing import Protocol

from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError

__all__ = [
    "GROUP",
    "ExtensionLoadError",
    "ExtensionState",
    "Registration",
    "failure",
    "load",
    "record",
    "registrations",
    "used",
]

GROUP = "nanopnp.extensions"
"""The entry-point group an installed package declares its extension in."""

_REGISTRAR_MODULE = "nanopnp.pipeline.registrar"

UNKNOWN = "unknown"
"""The package or version of an entry point whose distribution's metadata does not name it."""


class ExtensionLoadError(NanopnpError):
    """An installed extension failed to import, to declare its version or to register."""

    exit_code = EXIT_CASE


@dataclass(frozen=True)
class Registration:
    """One registration an extension made through its registrar.

    Parameters
    ----------
    kind
        The door it came through: ``model``, ``term``, ``correction_model``, ``steric_model``,
        ``stabilisation``, ``solver``, ``mesher``, ``output``, ``pore_shape``,
        ``charge_form``, ``stage`` or ``workbench_plugin``.
    digest
        The sha256 of the code handed over, so that an edited extension keys another result.
    """

    kind: str
    name: str
    package: str
    version: str
    entry_point: str
    digest: str

    def summary(self) -> dict[str, str]:
        """Return the record as a run's provenance names it."""
        return {
            "kind": self.kind,
            "name": self.name,
            "package": self.package,
            "version": self.version,
            "digest": self.digest,
        }


class _Registrar(Protocol):
    declared: bool


class _RegistrarClass(Protocol):
    def __call__(
        self,
        package: str,
        version: str,
        entry_point: str,
        *,
        record: Callable[[Registration], None],
    ) -> _Registrar: ...


EntryPoints = Callable[[], Iterable[EntryPoint]]


def _installed() -> Iterable[EntryPoint]:
    return entry_points(group=GROUP)


def _distribution(entry: EntryPoint) -> tuple[str, str]:
    found = entry.dist
    try:
        name = None if found is None else found.name
        version = None if found is None else found.version
    except KeyError:
        # A METADATA without the field: older Pythons return None, newer ones raise.
        name = version = None
    return (name or UNKNOWN, version or UNKNOWN)


class ExtensionState:
    """The extensions of one process: read once, then each registration or the failure kept.

    Parameters
    ----------
    entry_points
        Returns the entry points of :data:`GROUP`; a test passes its own.
    """

    def __init__(self, entry_points: EntryPoints = _installed) -> None:
        self._entry_points = entry_points
        self._lock = threading.RLock()
        self._loaded = False
        self._loading = False
        self._failure: ExtensionLoadError | None = None
        self._records: dict[tuple[str, str], Registration] = {}

    def load(self) -> None:
        """Read the group and call each extension, once; raise the kept failure on every call."""
        with self._lock:
            if self._failure is not None:
                raise self._failure
            if self._loaded or self._loading:
                # A registrar that reads a registry re-enters here while its extension loads.
                return
            self._loading = True
            try:
                try:
                    entries = sorted(
                        self._entry_points(), key=lambda entry: (*_distribution(entry), entry.name)
                    )
                except Exception as error:
                    raise ExtensionLoadError(
                        f"The entry points of {GROUP} cannot be read: "
                        f"{type(error).__name__}: {error}"
                    ) from error
                if entries:
                    module = importlib.import_module(_REGISTRAR_MODULE)
                    for entry in entries:
                        self._call(entry, module.Registrar)
                self._loaded = True
            except ExtensionLoadError as error:
                self._failure = error
                raise
            finally:
                self._loading = False

    def _call(self, entry: EntryPoint, registrar_class: _RegistrarClass) -> None:
        package, version = _distribution(entry)
        named = f"{entry.name} = {entry.value}"
        try:
            if UNKNOWN in (package, version):
                raise InvalidValueError(
                    "Its distribution's metadata names no Name or no Version, so no run can "
                    "record it."
                )
            registrar = registrar_class(package, version, named, record=self.record)
            entry.load()(registrar)
            if not registrar.declared:
                version_now = getattr(registrar_class, "API_VERSION", None)
                raise InvalidValueError(
                    "It declared no interface version. Call "
                    f"registrar.written_for({version_now}) first in its function."
                )
        except Exception as error:
            raise ExtensionLoadError(
                f"The extension {package} {version} ({named}) was refused: "
                f"{type(error).__name__}: {error}"
            ) from error

    def record(self, registration: Registration) -> None:
        """Keep one registration; a second of one kind and name is refused."""
        with self._lock:
            key = (registration.kind, registration.name)
            earlier = self._records.get(key)
            if earlier is not None:
                raise InvalidValueError(
                    f"The {registration.kind} {registration.name!r} is already registered by "
                    f"{earlier.package} {earlier.version}."
                )
            self._records[key] = registration

    def registrations(self) -> tuple[Registration, ...]:
        """Return every registration kept, in the order made."""
        with self._lock:
            return tuple(self._records.values())

    def used(self, kind: str, name: str) -> Registration | None:
        """Return the registration of ``kind`` named ``name``, or None for the library's own."""
        with self._lock:
            return self._records.get((kind, name))

    def failure(self) -> ExtensionLoadError | None:
        """Return the kept failure, or None."""
        with self._lock:
            return self._failure


_STATE = ExtensionState()


def load() -> None:
    """Read the installed extensions once a process; raise the kept failure on every call."""
    _STATE.load()


def record(registration: Registration) -> None:
    """Keep one registration of this process; a second of one kind and name is refused."""
    _STATE.record(registration)


def registrations() -> tuple[Registration, ...]:
    """Return every registration of this process."""
    return _STATE.registrations()


def used(kind: str, name: str) -> Registration | None:
    """Return the registration of ``kind`` named ``name``, or None for the library's own."""
    return _STATE.used(kind, name)


def failure() -> ExtensionLoadError | None:
    """Return the kept failure of this process, or None."""
    return _STATE.failure()
