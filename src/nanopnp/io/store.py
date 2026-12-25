"""The content-addressed artefact store (SPECIFICATION.md section 5.3.2)."""

from __future__ import annotations

import contextlib
import copy
import errno
import json
import logging
import os
import re
import secrets
import shutil
import sys
import tempfile
import time
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import IO, TYPE_CHECKING

if sys.platform == "win32":  # pragma: no cover - the Windows runners
    import msvcrt
else:
    import fcntl

from nanopnp.core.errors import EXIT_GATE, NanopnpError
from nanopnp.core.paths import store_root
from nanopnp.core.stages import descriptions
from nanopnp.io.artefact import CHARGE_GRID_SCHEMA, PROTONATION_FRAME_SCHEMA, Artefact, timestamp

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.hashing import Canonicalisable

logger = logging.getLogger(__name__)

META = "meta.json"

READ_MARK = "last-read"
"""The empty file whose modification time is an entry's last read."""

ARTEFACTS = "artefacts"
"""The folder of a store's entries, each at ``<schema's slug>/<two characters>/<digest>``."""

CLEANED = "cleaned"
"""The file a clean-up that removed an entry writes anew, which another program can watch."""

LOCKS = ".locks"
"""The store's lock folder, beside ``artefacts/``."""

_GATE = "gate"

BUSY_MESSAGE = (
    "A run is active in another program. The clean-up removed nothing. Wait for that run to end."
)

FANOUT = 2

WORKSPACE_DIRNAME = "tmp"
"""The folder of the store's root that each walk's scratch folder is made in."""

_SCRATCH = "run-"

_UNSEEN_SCRATCH = "unseen-"
"""The prefix of the scratch folder of a walk that could take no lock, so runs unseen."""

STALE_STAGING_SECONDS = 24 * 3600
"""Age after which a hidden staging directory is a killed put's, not a slow copy."""


_SCHEMA_PATTERN = re.compile(r"^(?P<family>nanopnp/[a-z-]+/)v(?P<version>\d+(?:\.\d+)*)$")

AUXILIARY_SCHEMAS = (PROTONATION_FRAME_SCHEMA, CHARGE_GRID_SCHEMA)
"""Schemas that stages store besides the ones they register."""


class StoreError(NanopnpError):
    """A stored artefact could not be read, or a write could not be completed."""

    exit_code = EXIT_GATE


class StoreBusy(StoreError):  # noqa: N818 - the plan's name, read as a state
    """A clean-up found a walk holding the store, and removed nothing."""


@dataclass(frozen=True)
class StaleEntry:
    """One stored entry: its schema, key, directory and size on disk."""

    schema: str
    hash: str
    path: Path
    size_bytes: int


@dataclass(frozen=True)
class StoreUsage:
    """What a store holds on disk, and how much of it a kept set names.

    ``total_bytes`` counts the walks' scratch folders too, ``scratch_bytes`` of it: a killed
    walk leaves its folder, which the next clean-up removes.
    """

    total_bytes: int
    entries: int
    kept_bytes: int
    kept_entries: int
    scratch_bytes: int = 0


@dataclass(frozen=True)
class _Held:
    entry: StaleEntry
    read: float


class Store:
    """A directory of content-addressed artefacts; the root is created on first write.

    ``runs`` and ``sweeps`` place run and sweep directories outside the root, so that a project
    keeps them beside its store; by default both stay under the root.
    """

    def __init__(
        self,
        root: str | Path | None = None,
        *,
        runs: str | Path | None = None,
        sweeps: str | Path | None = None,
    ) -> None:
        self._root = Path(root).expanduser().resolve() if root is not None else store_root()
        self._runs = Path(runs).expanduser().resolve() if runs is not None else None
        self._sweeps = Path(sweeps).expanduser().resolve() if sweeps is not None else None
        self.hits = 0
        self.misses = 0
        self._marks = True

    def unmarked(self) -> Store:
        """Return this store as a reader that records no read mark, as a forecast reads it."""
        view = copy.copy(self)
        view._marks = False
        return view

    @property
    def root(self) -> Path:
        """The store root."""
        return self._root

    def location(self, schema: str, digest: str) -> Path:
        """Return the directory one artefact occupies, whether or not it exists."""
        slug = schema.replace("/", "-")
        return self._root / ARTEFACTS / slug / digest[:FANOUT] / digest

    def run_directory(self, name: str, digest: str, *, upto: str | None = None) -> Path:
        """Return the directory a run's manifest, case and QoIs are written to.

        ``upto`` names the last stage of a walk that stopped before the end.
        """
        from nanopnp.core.hashing import short

        if self._runs is not None:
            leaf = f"upto-{upto}-{short(digest)}" if upto is not None else short(digest)
            return self._runs / _folder_name(name) / leaf
        label = _folder_name(name if upto is None else f"{name}-upto-{upto}")
        return self._root / "runs" / f"{label}-{short(digest)}"

    def sweep_directory(self, name: str, digest: str) -> Path:
        """Return the directory one sweep's plan, member records and dataset live in."""
        from nanopnp.core.hashing import short

        base = self._sweeps if self._sweeps is not None else self._root / "sweeps"
        return base / f"{_folder_name(name)}-{short(digest)}"

    def contains(self, artefact: Artefact, *, mark: bool = True) -> bool:
        """Whether an artefact with this key is already stored; ``mark`` records the read."""
        directory = self.location(artefact.schema, artefact.hash)
        found = _has_record(directory)
        if found and mark and self._marks:
            _mark_read(directory)
        return found

    def put(self, artefact: Artefact) -> Artefact:
        """Store an artefact; return the entry held, the first writer's if the key was taken.

        Raises StoreError if a payload is missing or the entry cannot be published.
        """
        directory = self.location(artefact.schema, artefact.hash)
        for name, source in artefact.payload.items():
            if not Path(source).is_file():
                raise StoreError(
                    f"Payload {name!r} of artefact {artefact.short_hash} is not a file: {source}."
                )
        # A put is no read: an entry's own record time stands for its last read until one comes.
        held = self.get(artefact.schema, artefact.hash, mark=False)
        if held is not None:
            return held
        directory.parent.mkdir(parents=True, exist_ok=True)
        _sweep_staging(directory.parent)
        # One writer's payloads and record arrive together or not at all: two puts of one key
        # never interleave their files into a record that disagrees with its payloads.
        staging = directory.with_name(f".{directory.name}.{os.getpid()}.{secrets.token_hex(4)}")
        staging.mkdir()
        try:
            stored_payload: dict[str, Path] = {}
            for name, source in sorted(artefact.payload.items()):
                shutil.copyfile(source, staging / Path(source).name)
                stored_payload[name] = staging / Path(source).name
            record = Artefact(
                schema=artefact.schema,
                parameters=artefact.parameters,
                inputs=artefact.inputs,
                payload=stored_payload,
                summary=artefact.summary,
                created_at=artefact.created_at or timestamp(),
            )
            (staging / META).write_bytes(
                json.dumps(record.meta(), indent=2, sort_keys=True).encode("utf-8")
            )
            # On the disk before the entry has its name, or a power cut leaves the name with an
            # empty record or payload behind it.
            for file in staging.iterdir():
                _flush(file)
            _flush_folder(staging)
            _publish(staging, directory)
            _flush_folder(directory.parent)
        finally:
            shutil.rmtree(staging, ignore_errors=True)
        stored = self.get(artefact.schema, artefact.hash, mark=False)
        if stored is None:
            raise StoreError(f"Artefact {artefact.short_hash} is not in the store after the put.")
        logger.debug("stored %s %s", stored.schema, stored.short_hash)
        return stored

    def get(self, schema: str, digest: str, *, mark: bool = True) -> Artefact | None:
        """Return a stored artefact, or None if absent; StoreError if its record is unreadable.

        An entry whose record is empty, as a power cut leaves it, is absent: the next
        :meth:`put` of its key replaces it. ``mark`` records the read, which orders the entries
        a clean-up removes.
        """
        directory = self.location(schema, digest)
        meta_path = directory / META
        if not _has_record(directory):
            return None
        if mark and self._marks:
            _mark_read(directory)
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None  # a clean-up renamed the entry away after the check above
        except json.JSONDecodeError as error:
            raise StoreError(
                f"The file cannot be read as JSON: {error}", file=str(meta_path)
            ) from error
        if not isinstance(meta, dict):
            raise StoreError("A stored record must be a JSON object.", file=str(meta_path))
        try:
            entries = _payload_entries(meta)
            artefact = Artefact(
                schema=str(meta["schema"]),
                parameters=meta["parameters"],
                inputs=meta.get("inputs", {}),
                payload={name: directory / str(entry["file"]) for name, entry in entries.items()},
                summary=meta.get("summary", {}),
                created_at=meta.get("created_at"),
                recorded_hash=str(meta["hash"]),
                recorded_payload={name: str(entry["sha256"]) for name, entry in entries.items()},
            )
        except (KeyError, TypeError) as error:
            raise StoreError(
                f"The artefact record is incomplete: {error}", file=str(meta_path)
            ) from error
        if artefact.recorded_hash != artefact.hash:
            logger.warning(
                "Artefact %s records hash %s, but its parameters hash to %s. It is read as a "
                "hand substitution.",
                meta_path,
                artefact.recorded_hash,
                artefact.hash,
                extra={"rule": ("FR-27",)},
            )
        return artefact

    def get_or_compute(self, key: Artefact, compute: Callable[[], Artefact]) -> Artefact:
        """Return the stored artefact for ``key``, computing it on a miss."""
        found = self.get(key.schema, key.hash)
        if found is not None:
            self.hits += 1
            logger.debug("cache hit %s %s", key.schema, key.short_hash)
            return found
        self.misses += 1
        produced = compute()
        if produced.hash != key.hash:
            raise StoreError(
                f"The stage produced artefact {produced.short_hash} under key {key.short_hash}. "
                "The parameters that the stage declared do not determine the artefact that it "
                "made. A later cache hit returns the answer of a different run. Declare "
                "all the parameters of the stage."
            )
        return self.put(produced)

    def stale(self) -> tuple[StaleEntry, ...]:
        """List the entries of an older version of a schema this release writes.

        A newer version's entry, and any entry of a schema this release does not write, is kept:
        a store may be shared with a newer release.
        """
        current = _current_schemas()
        found: list[StaleEntry] = []
        for meta_path in sorted((self._root / ARTEFACTS).glob("*/*/*/" + META)):
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                schema = str(meta["schema"])
                digest = str(meta["hash"])
            except (OSError, ValueError, KeyError, TypeError):
                continue
            if not _is_older(schema, current):
                continue
            directory = meta_path.parent
            size = sum(file.stat().st_size for file in directory.rglob("*") if file.is_file())
            found.append(StaleEntry(schema, digest, directory, size))
        return tuple(found)

    def remove(self, entries: Iterable[StaleEntry]) -> int:
        """Delete the given entries and killed walks' scratch folders; return the entries' count.

        Raises StoreBusy, removing nothing, while a walk holds the store.
        """
        with self.cleaning():
            self._sweep_scratch()
            return len(self._remove(entries))

    def scratch(self, *, held: bool) -> Path:
        """Make a walk's own scratch folder, which the walk removes at its end.

        Parameters
        ----------
        held
            Whether the walk's lock is seen by a clean-up, as :meth:`using` returns it. The
            folder of a walk that no clean-up sees is never cleaned.
        """
        folder = self._root / WORKSPACE_DIRNAME
        folder.mkdir(parents=True, exist_ok=True)
        return Path(tempfile.mkdtemp(prefix=_SCRATCH if held else _UNSEEN_SCRATCH, dir=folder))

    def _scratch_bytes(self) -> int:
        total = 0
        for file in (self._root / WORKSPACE_DIRNAME).rglob("*"):
            with contextlib.suppress(OSError):  # a walk ended between the listing and here
                total += file.stat().st_size if file.is_file() else 0
        return total

    def _sweep_scratch(self) -> None:
        # Called with the store held for a clean-up: no walk runs, so each folder left here is a
        # killed walk's. Without the lock folder no walk was asked, and none is removed.
        if not (self._root / LOCKS).is_dir():
            return
        for left in (self._root / WORKSPACE_DIRNAME).glob(f"{_SCRATCH}*"):
            shutil.rmtree(left, ignore_errors=True)
            logger.info("removed the scratch folder %s, which a killed run left", left)

    def _remove(self, entries: Iterable[StaleEntry]) -> list[StaleEntry]:
        removed: list[StaleEntry] = []
        artefacts = self._root / ARTEFACTS
        root = artefacts.resolve()
        try:
            for entry in entries:
                directory = entry.path.resolve()
                if root not in directory.parents:
                    raise StoreError(f"{directory} is not an entry of the store at {self._root}.")
                if not directory.is_dir():
                    continue
                try:
                    _discard(directory)
                except OSError as error:
                    # A file of the entry held open (Windows) keeps it whole; the next clean-up
                    # retries.
                    logger.warning("%s was not removed: %s", directory, error)
                    continue
                removed.append(entry)
            _sweep_evicted(artefacts)
        finally:
            if removed:
                self._mark_cleaned()
        return removed

    def _mark_cleaned(self) -> None:
        # The entries are gone whether or not the mark can be written, so it fails no clean-up.
        try:
            atomic_write_bytes(self._root / CLEANED, f"{time.time_ns()}\n".encode())
        except OSError as error:
            logger.warning("The store at %s was cleaned, and its mark not: %s", self._root, error)

    def _entries(self) -> list[_Held]:
        # A hidden directory is a put's staging or a removal under way, never an entry.
        held: list[_Held] = []
        for meta_path in (self._root / ARTEFACTS).glob("*/*/*/" + META):
            directory = meta_path.parent
            if directory.name.startswith("."):
                continue
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                schema = str(meta["schema"])
            except (OSError, ValueError, KeyError, TypeError):
                schema = directory.parent.parent.name
            try:
                size = sum(file.stat().st_size for file in directory.rglob("*") if file.is_file())
                read = _last_read(directory)
            except OSError:  # pragma: no cover - the entry went between the glob and the stat
                continue
            held.append(_Held(StaleEntry(schema, directory.name, directory, size), read))
        held.sort(key=lambda item: (item.read, str(item.entry.path)))
        return held

    def usage(self, keep: frozenset[str] = frozenset()) -> StoreUsage:
        """Return the store's size on disk, and the part of it the digests in ``keep`` hold."""
        entries = [item.entry for item in self._entries()]
        kept = [entry for entry in entries if entry.hash in keep]
        scratch = self._scratch_bytes()
        return StoreUsage(
            total_bytes=sum(entry.size_bytes for entry in entries) + scratch,
            entries=len(entries),
            kept_bytes=sum(entry.size_bytes for entry in kept),
            kept_entries=len(kept),
            scratch_bytes=scratch,
        )

    def evict(self, *, keep: frozenset[str], to_bytes: int | None = None) -> tuple[StaleEntry, ...]:
        """Remove the least recently read entries outside ``keep``, and return them.

        Entries go, oldest read first, until the store holds at most ``to_bytes``; every entry
        outside ``keep`` goes when it is None. Each is renamed away before it is deleted, so a
        reader finds it whole or not at all. A killed walk's scratch folder goes too, and is not
        among those returned. Raises StoreBusy, removing nothing, while a walk holds the store.
        """
        with self.cleaning():
            self._sweep_scratch()
            held = self._entries()
            total = sum(item.entry.size_bytes for item in held)
            chosen: list[StaleEntry] = []
            for item in held:
                if to_bytes is not None and total <= to_bytes:
                    break
                if item.entry.hash in keep:
                    continue
                chosen.append(item.entry)
                total -= item.entry.size_bytes
            return tuple(self._remove(chosen))

    def evict_only(self, digests: Collection[str]) -> tuple[StaleEntry, ...]:
        """Remove the entries with those digests, and return them.

        It takes no lock: the caller holds :meth:`cleaning`, so that it reads what the digests
        are and removes their entries with no walk between.
        """
        chosen = [item.entry for item in self._entries() if item.entry.hash in digests]
        return tuple(self._remove(chosen))

    def inputs_closure(self, digests: Iterable[str]) -> frozenset[str]:
        """Return ``digests`` with every stored entry their records name as inputs, transitively."""
        # Each entry's directory by its key, unsized: a hidden directory is none.
        where = {
            meta.parent.name: meta.parent
            for meta in (self._root / ARTEFACTS).glob("*/*/*/" + META)
            if not meta.parent.name.startswith(".")
        }
        closed: set[str] = set()
        pending = list(digests)
        while pending:
            digest = pending.pop()
            if digest in closed:
                continue
            closed.add(digest)
            directory = where.get(digest)
            if directory is None:
                continue
            try:
                meta = json.loads((directory / META).read_text(encoding="utf-8"))
                inputs = meta.get("inputs", {})
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(inputs, dict):
                pending.extend(str(value) for value in inputs.values() if str(value) in where)
        return frozenset(closed)

    @contextlib.contextmanager
    def using(self) -> Iterator[bool]:
        """Hold the store for a walk: a clean-up in any program removes nothing meanwhile.

        Yields whether it is held, so that a clean-up sees the walk.

        A walk that starts during a clean-up waits for it. A store that cannot be written, or
        whose filesystem takes no file lock, takes none, and the walk runs.
        """
        folder = self._lock_folder()
        held = None if folder is None else _hold_walk(folder)
        try:
            yield held is not None
        finally:
            if held is not None:
                handle, path = held
                _unlock(handle)
                handle.close()
                # A clean-up probing it holds it open on Windows; the next clean-up clears it.
                with contextlib.suppress(OSError):
                    path.unlink()

    @contextlib.contextmanager
    def cleaning(self) -> Iterator[None]:
        """Hold the store for a clean-up; StoreBusy if any program's walk holds it.

        Raises StoreError, removing nothing, where the lock folder exists but its lock cannot be
        taken, as on a filesystem with no file locks.
        """
        folder = self._lock_folder()
        if folder is None:
            yield
            return
        try:
            gate = _open_gate(folder)
        except OSError as error:
            raise StoreError(
                f"The store at {self._root} cannot take its lock ({error}). The clean-up cannot "
                "tell if a walk holds the lock. It removed nothing."
            ) from error
        try:
            for walk in sorted(folder.glob("walk-*")):
                try:
                    handle = walk.open("a+b")
                except OSError:  # pragma: no cover - its walk ended between the glob and here
                    continue
                try:
                    if not _lock(handle, blocking=False):
                        raise StoreBusy(BUSY_MESSAGE)
                    _unlock(handle)
                finally:
                    handle.close()
                # Lockable, so its walk is gone: a killed program's leftover. Windows refuses
                # while the walk's own handle is still open; the next clean-up clears it.
                with contextlib.suppress(OSError):
                    walk.unlink()
            yield
        finally:
            _close_gate(gate)

    def _lock_folder(self) -> Path | None:
        folder = self._root / LOCKS
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            # A store that cannot be written cannot be cleaned either.
            logger.debug("no lock folder at %s: %s", folder, error)
            return None
        return folder


def _folder_name(name: str) -> str:
    # A name is free text of a file someone else may have written: one folder, never a path.
    return re.sub(r'[\x00-\x1f/\\:*?"<>|]', "_", name).lstrip(".") or "_"


def _current_schemas() -> tuple[str, ...]:
    return tuple(d.artefact_schema for d in descriptions()) + AUXILIARY_SCHEMAS


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split("."))


def _is_older(schema: str, current: Iterable[str]) -> bool:
    # Compared as numbers: v0.10 is newer than v0.9.
    mine = _SCHEMA_PATTERN.match(schema)
    if mine is None:
        return False
    for other in current:
        theirs = _SCHEMA_PATTERN.match(other)
        if (
            theirs is not None
            and theirs["family"] == mine["family"]
            and _version(mine["version"]) < _version(theirs["version"])
        ):
            return True
    return False


def _sweep_staging(parent: Path) -> None:
    # A put killed before its rename (a time limit, SIGKILL) leaves its staging directory behind.
    cutoff = time.time() - STALE_STAGING_SECONDS
    for entry in parent.glob(".*"):
        try:
            stale = entry.is_dir() and entry.stat().st_mtime < cutoff
        except OSError:  # pragma: no cover - the entry vanished between the glob and the stat
            continue
        if stale:
            shutil.rmtree(entry, ignore_errors=True)


def _mark_read(directory: Path) -> None:
    with contextlib.suppress(OSError):  # a read-only store keeps its order by meta.json
        (directory / READ_MARK).touch()


def _last_read(directory: Path) -> float:
    mark = directory / READ_MARK
    if mark.is_file():
        return mark.stat().st_mtime
    return (directory / META).stat().st_mtime


_EVICTED = ".evict."


def _discard(directory: Path) -> None:
    # Renamed first: the entry's own path then holds nothing, never a record without its payload.
    hidden = directory.with_name(f".{directory.name}{_EVICTED}{os.getpid()}.{secrets.token_hex(4)}")
    directory.rename(hidden)
    shutil.rmtree(hidden, ignore_errors=True)
    with contextlib.suppress(OSError):  # the fan-out directory still holds others
        directory.parent.rmdir()


def _sweep_evicted(artefacts: Path) -> None:
    # A removal whose deletion stopped (a file held open) left its renamed directory, which no key
    # reaches and no listing counts; the clean-up holding the lock deletes it whatever its age.
    for leftover in artefacts.glob(f"*/*/.*{_EVICTED}*"):
        shutil.rmtree(leftover, ignore_errors=True)
        with contextlib.suppress(OSError):
            leftover.parent.rmdir()


def _lock(handle: IO[bytes], *, blocking: bool) -> bool:
    if sys.platform == "win32":  # pragma: no cover - the Windows runners
        while True:
            try:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                if not blocking:
                    return False
                time.sleep(0.05)
            else:
                return True
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
    except BlockingIOError:
        return False
    return True


def _unlock(handle: IO[bytes]) -> None:
    if sys.platform == "win32":  # pragma: no cover - the Windows runners
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        return
    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _open_gate(folder: Path) -> IO[bytes]:
    handle = (folder / _GATE).open("a+b")
    try:
        _lock(handle, blocking=True)
    except BaseException:
        handle.close()
        raise
    return handle


def _close_gate(handle: IO[bytes]) -> None:
    _unlock(handle)
    handle.close()


def _hold_walk(folder: Path) -> tuple[IO[bytes], Path] | None:
    try:
        gate = _open_gate(folder)
    except OSError as error:
        # A store that cannot be written, or a filesystem with no file locks (a cluster's
        # parallel filesystem mounted without them), takes no lock: the walk runs unseen.
        logger.warning("The store at %s takes no lock, so a clean-up refuses: %s", folder, error)
        return None
    try:
        path = folder / f"walk-{os.getpid()}-{secrets.token_hex(4)}"
        handle = path.open("a+b")
        try:
            _lock(handle, blocking=True)
        except BaseException:
            handle.close()
            raise
    finally:
        _close_gate(gate)
    return handle, path


def _has_record(directory: Path) -> bool:
    # A record of no bytes, or of zero bytes alone, is what a power cut leaves of one that was
    # not on the disk yet: it says nothing of the entry, which is then made again. A record
    # damaged in any other way is refused where it is read.
    path = directory / META
    try:
        with path.open("rb") as handle:
            blank = not handle.read(1).strip(b"\0") and not handle.read().strip(b"\0")
    except OSError:
        return path.is_file()
    if blank:
        logger.warning(
            "The record %s is empty, as a power cut leaves it. The entry is not used, and the "
            "next run that needs it makes it again.",
            path,
        )
    return not blank


def _flush(path: Path) -> None:
    # Windows flushes only a file opened for writing; elsewhere a read-only one is flushed too.
    with path.open("r+b" if sys.platform == "win32" else "rb") as handle:
        try:
            os.fsync(handle.fileno())
        except OSError as error:
            if error.errno not in (errno.EINVAL, errno.ENOTSUP, errno.ENOSYS):
                raise


def _flush_folder(folder: Path) -> None:
    # The names in the folder; Windows opens no folder, and some file systems flush none.
    if sys.platform == "win32":
        return
    with contextlib.suppress(OSError):
        opened = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(opened)
        finally:
            os.close(opened)


def _publish(staging: Path, directory: Path) -> None:
    # A rename onto a non-empty directory fails: the first complete entry stays, and a
    # directory without a record (an older put's) is cleared and replaced.
    refused: OSError | None = None
    for _ in range(3):
        try:
            staging.rename(directory)
        except OSError as error:
            if _has_record(directory):
                return
            refused = error
            shutil.rmtree(directory, ignore_errors=True)
        else:
            return
    raise StoreError(f"Cannot publish the artefact at {directory}: {refused}") from refused


def _payload_entries(meta: Mapping[str, Canonicalisable]) -> dict[str, dict[str, str]]:
    payload = meta.get("payload", {})
    if not isinstance(payload, dict):
        raise StoreError("The payload block of a stored record must be a JSON object.")
    return {str(name): dict(entry) for name, entry in payload.items()}


def atomic_write_bytes(target: Path, data: bytes) -> None:
    """Write bytes to ``target`` atomically, through a same-directory temporary file.

    The bytes are on the disk before the file takes its name, so a power cut leaves no empty file.
    """
    # The temporary name carries the pid and a token: job-array workers on a shared filesystem
    # run on different hosts, where pids repeat.
    temporary = target.with_name(f".{target.name}.{os.getpid()}.{secrets.token_hex(4)}.tmp")
    try:
        temporary.write_bytes(data)
        _flush(temporary)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
