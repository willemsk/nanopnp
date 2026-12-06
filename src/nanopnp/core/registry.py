"""One shape for every registry: a named set of entries, its refusals and its extension door."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager

from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError, UnknownNameError

__all__ = ["Registry"]


class Registry[T]:
    """Entries by name, registered in order, each refused once taken or once unknown.

    Parameters
    ----------
    noun
        What an entry is, as a refusal names it: ``"solver"``.
    door
        The kind an installed extension registers through, as ``Registrar`` records it; with
        one, every read loads the installed extensions first. ``None`` where no door reaches
        the registry, or where no case selects an entry and the reader loads them itself.
    case_paths
        The case paths that name an entry, which an unknown name's refusal carries.
    first
        A name ``options`` puts first, a member or not: ``"none"``.
    admit
        Called with a new entry before it is kept; it raises to refuse it.
    found
        Names known beside the registered ones, such as shipped files, which ``find`` and
        ``get`` do not return.
    """

    def __init__(
        self,
        noun: str,
        *,
        door: str | None = None,
        case_paths: tuple[str, ...] = (),
        first: str | None = None,
        admit: Callable[[str, T], None] | None = None,
        found: Callable[[], Iterable[str]] | None = None,
    ) -> None:
        self.noun = noun
        self.door = door
        self.case_paths = case_paths
        self.first = first
        self._admit = admit
        self._found = found
        self._entries: dict[str, T] = {}

    def _load(self) -> None:
        if self.door is not None:
            extensions.load()

    def register(self, name: str, entry: T) -> None:
        """Keep ``entry`` under ``name``.

        Raises
        ------
        InvalidValueError
            If ``admit`` refuses the entry, or ``name`` is already registered.
        """
        if self._admit is not None:
            self._admit(name, entry)
        if name in self._entries:
            raise InvalidValueError(f"The {self.noun} {name!r} is already registered.")
        self._entries[name] = entry

    def remove(self, name: str) -> T:
        """Remove and return the entry under ``name``.

        Raises
        ------
        UnknownNameError
            If no entry is registered under ``name``.
        """
        if name not in self._entries:
            raise self._unknown(name)
        return self._entries.pop(name)

    def names(self) -> tuple[str, ...]:
        """Return every name, registered or found, sorted."""
        self._load()
        found = set(self._found()) if self._found is not None else set()
        return tuple(sorted(set(self._entries) | found))

    def order(self) -> tuple[str, ...]:
        """Return the registered names in the order they were registered."""
        self._load()
        return tuple(self._entries)

    def items(self) -> tuple[tuple[str, T], ...]:
        """Return each registered name with its entry, in the order they were registered."""
        self._load()
        return tuple(self._entries.items())

    def find(self, name: str) -> T | None:
        """Return the entry registered under ``name``, or None."""
        self._load()
        return self._entries.get(name)

    def get(self, name: str) -> T:
        """Return the entry registered under ``name``.

        Raises
        ------
        UnknownNameError
            If no entry is registered under ``name``; it carries the registry's case paths.
        """
        found = self.find(name)
        if found is None:
            raise self._unknown(name)
        return found

    def options(self) -> tuple[str, ...]:
        """Return the names a case may give, ``first`` at the front."""
        names = self.names()
        if self.first is None:
            return names
        return (self.first, *(name for name in names if name != self.first))

    def used(self, name: str) -> extensions.Registration | None:
        """Return the extension's registration of ``name``; None for the library's own."""
        if self.door is None:
            return None
        self._load()
        return extensions.used(self.door, name)

    @contextmanager
    def scoped(self) -> Iterator[Registry[T]]:
        """Restore the entries as they stand now when the block ends."""
        kept = dict(self._entries)
        try:
            yield self
        finally:
            self._entries.clear()
            self._entries.update(kept)

    def _unknown(self, name: str) -> UnknownNameError:
        known = ", ".join(self.names()) or "none"
        return UnknownNameError(
            f"The {self.noun} {name!r} is unknown. The registered ones are {known}.",
            case_paths=self.case_paths,
        )
