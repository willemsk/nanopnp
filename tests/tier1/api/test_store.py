"""The artefact store's run directories, its stale listing, its clean-up and its lock."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.api.session import Session
from nanopnp.io import store as store_module
from nanopnp.io.artefact import Artefact
from nanopnp.io.store import CLEANED, META, READ_MARK, StaleEntry, Store, StoreBusy, StoreError
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import keyed_walk
from tests import REPOSITORY

ROOT = REPOSITORY

QUICKSTART = ROOT / "examples" / "01-quickstart" / "quickstart.case.yaml"

DIGEST = "ab" * 32


def _put(store: Store, schema: str, directory: Path, tag: str) -> Artefact:
    payload = directory / f"{tag}.bin"
    payload.write_bytes(b"x" * 1000)
    return store.put(Artefact(schema=schema, parameters={"tag": tag}, payload={"data": payload}))


def _size(directory: Path) -> int:
    return sum(path.stat().st_size for path in directory.rglob("*") if path.is_file())


def test_rev32_the_store_lists_and_removes_only_entries_of_an_older_schema(
    tmp_path: Path,
) -> None:
    store = Store(tmp_path / "store")
    case = Case.load(QUICKSTART)
    Session(store, write=False).run(case, upto="mesh")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    old_case = _put(store, "nanopnp/case/v0.5", scratch, "a")
    old_fields = _put(store, "nanopnp/fields/v0.4", scratch, "b")
    # A newer release's entry, and a stage of one's own, are not this release's to remove.
    newer = _put(store, "nanopnp/fields/v0.7", scratch, "c")
    own = _put(store, "nanopnp/stage/x/v0.8", scratch, "d")

    stale = store.stale()
    assert {(entry.schema, entry.hash) for entry in stale} == {
        (old_case.schema, old_case.hash),
        (old_fields.schema, old_fields.hash),
    }
    for entry in stale:
        assert entry.size_bytes == _size(entry.path) >= 1000

    assert store.remove(stale) == 2
    assert store.stale() == ()
    assert store.get(newer.schema, newer.hash) is not None
    assert store.get(own.schema, own.hash) is not None
    assert store.get(old_case.schema, old_case.hash) is None

    misses = store.misses
    Session(store, write=False).run(case, upto="mesh")
    assert store.misses == misses


def test_ver62_a_store_given_no_runs_root_writes_run_directories_where_it_did(
    tmp_path: Path,
) -> None:
    short = DIGEST[:12]
    store = Store(tmp_path / "s")
    assert store.run_directory("a", DIGEST) == store.root / "runs" / f"a-{short}"
    assert store.run_directory("a", DIGEST, upto="mesh") == (
        store.root / "runs" / f"a-upto-mesh-{short}"
    )
    placed = Store(tmp_path / "s", runs=tmp_path / "runs", sweeps=tmp_path / "sweeps")
    assert placed.run_directory("a", DIGEST) == tmp_path / "runs" / "a" / short
    assert placed.run_directory("a", DIGEST, upto="mesh") == (
        tmp_path / "runs" / "a" / f"upto-mesh-{short}"
    )
    assert placed.sweep_directory("w", DIGEST) == tmp_path / "sweeps" / f"w-{short}"


def _age(store: Store, artefact: Artefact, seconds: float) -> None:
    mark = store.location(artefact.schema, artefact.hash) / READ_MARK
    mark.touch()
    os.utime(mark, (seconds, seconds))


def _hashes(store: Store) -> set[str]:
    return {path.parent.name for path in (store.root / "artefacts").glob(f"*/*/*/{META}")}


def test_fr27_a_cleaned_store_rebuilds_what_it_removed_and_never_reads_half_an_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = Store(tmp_path / "store")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    schema = "nanopnp/stage/x/v0.8"
    a, b, c = (_put(store, schema, scratch, tag) for tag in "abc")
    for age, artefact in zip((300.0, 100.0, 200.0), (a, b, c), strict=True):
        _age(store, artefact, age)

    # (1) The least recently read goes first.
    assert [e.hash for e in store.evict(keep=frozenset(), to_bytes=2 * _size(store.root) // 3)] == [
        b.hash
    ]
    # (2) A kept digest survives a clean to nothing.
    assert {e.hash for e in store.evict(keep=frozenset({a.hash}), to_bytes=0)} == {c.hash}
    assert store.get(a.schema, a.hash) is not None

    # (3) An evicted key misses, and its rebuild gives back its digest and payload bytes.
    assert store.get(b.schema, b.hash) is None
    assert not store.contains(b)
    remade = scratch / "b.bin"
    remade.write_bytes(b"x" * 1000)
    rebuilt = store.get_or_compute(
        b, lambda: Artefact(schema=schema, parameters={"tag": "b"}, payload={"data": remade})
    )
    assert rebuilt.hash == b.hash
    assert Path(rebuilt.payload["data"]).read_bytes() == b"x" * 1000

    # (4) An entry whose removal stopped half-way is a miss: it was renamed away first.
    monkeypatch.setattr(shutil, "rmtree", lambda *_args, **_kwargs: None)
    store.evict(keep=frozenset({a.hash}))
    monkeypatch.undo()
    assert store.get(b.schema, b.hash) is None
    assert not store.contains(b)
    left = [p for p in store.location(b.schema, b.hash).parent.iterdir() if p.name.startswith(".")]
    assert left and (left[0] / META).is_file()

    # (5) A young staging directory survives a clean-up and the put after it.
    staging = store.location(a.schema, a.hash).with_name(f".{'cd' * 32}.1.feed")
    staging.mkdir()
    (staging / META).write_text("{}", encoding="utf-8")
    store.evict(keep=frozenset())
    _put(store, schema, scratch, "d")
    assert staging.is_dir()
    # (7) A hidden directory is never an entry: it is neither counted nor evicted.
    assert store.usage().entries == len(_hashes(store) - {staging.name, left[0].name})
    assert all(not e.path.name.startswith(".") for e in store.evict(keep=frozenset()))
    assert staging.is_dir()


def test_ver124_e_a_clean_up_that_removes_an_entry_writes_the_stores_mark_even_where_it_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A clean-up that leaves the mark as it was leaves another program saying a stage is stored.
    store = Store(tmp_path / "store")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    a, b, c, d = (_put(store, "nanopnp/stage/x/v0.8", scratch, tag) for tag in "abcd")
    mark = store.root / CLEANED

    def entry(artefact: Artefact) -> StaleEntry:
        place = store.location(artefact.schema, artefact.hash)
        return StaleEntry(artefact.schema, artefact.hash, place, 0)

    store.evict(keep=frozenset(each.hash for each in (a, b, c, d)))
    assert not mark.exists()
    store.evict(keep=frozenset(each.hash for each in (b, c, d)))
    evicted = mark.read_bytes()
    assert store.remove([entry(a)]) == 0
    assert mark.read_bytes() == evicted
    assert store.remove([entry(b)]) == 1
    removed = mark.read_bytes()
    assert removed != evicted
    outside = StaleEntry("nanopnp/stage/x/v0.8", "0" * 64, scratch, 0)
    with pytest.raises(StoreError, match="is not an entry"):
        store.remove([entry(c), outside])
    failed = mark.read_bytes()
    assert failed != removed

    def refused(_target: Path, _data: bytes) -> None:
        raise OSError("no space left on the device")

    monkeypatch.setattr(store_module, "atomic_write_bytes", refused)
    assert [each.hash for each in store.evict(keep=frozenset())] == [d.hash]
    assert mark.read_bytes() == failed


@pytest.mark.parametrize("left", [b"", b"\0" * 512], ids=["empty", "zero-bytes"])
def test_fr27_an_entry_a_power_cut_left_empty_is_none_and_is_made_again(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, left: bytes
) -> None:
    """Refused as damaged, the record stopped every later run that needed its key."""
    store = Store(tmp_path / "store")
    held = _put(store, "nanopnp/stage/x/v0.8", tmp_path, "a")
    record = store.location(held.schema, held.hash) / META
    whole = record.read_bytes()
    record.write_bytes(left)
    Path(held.payload["data"]).write_bytes(b"")
    with caplog.at_level("WARNING"):
        assert store.get(held.schema, held.hash) is None
        assert not store.contains(held)
    assert all(str(record) in each.getMessage() for each in caplog.records)
    assert len(caplog.records) == 2
    again = _put(store, "nanopnp/stage/x/v0.8", tmp_path, "a")
    assert Path(again.payload["data"]).read_bytes() == b"x" * 1000
    assert store.contains(held)
    # Damaged in another way, it is refused: something else wrote to it.
    record.write_bytes(whole[: len(whole) // 2])
    with pytest.raises(StoreError, match="cannot be read as JSON"):
        store.get(held.schema, held.hash)


def test_fr27_an_entry_is_on_the_disk_before_it_has_its_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Renamed first, a power cut left the entry's name over an empty record."""
    store = Store(tmp_path / "store")
    done: list[str] = []
    flush, publish = store_module._flush, store_module._publish

    def flushed(path: Path) -> None:
        flush(path)
        done.append(path.name)

    def published(staging: Path, directory: Path) -> None:
        publish(staging, directory)
        done.append("renamed")

    monkeypatch.setattr(store_module, "_flush", flushed)
    monkeypatch.setattr(store_module, "_publish", published)
    _put(store, "nanopnp/stage/x/v0.8", tmp_path, "a")
    assert sorted(done[:-1]) == ["a.bin", META]
    assert done[-1] == "renamed"


def test_fr27_a_file_written_whole_is_on_the_disk_before_it_takes_its_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A project file or a run record renamed first was left empty by a power cut."""
    target = tmp_path / "project.yaml"
    target.write_bytes(b"before")
    held: list[tuple[bytes, bytes]] = []
    flush = store_module._flush

    def flushed(path: Path) -> None:
        flush(path)
        held.append((path.read_bytes(), target.read_bytes()))

    monkeypatch.setattr(store_module, "_flush", flushed)
    store_module.atomic_write_bytes(target, b"after")
    assert held == [(b"after", b"before")]
    assert target.read_bytes() == b"after"


def test_fr27_a_project_clean_keeps_what_its_runs_and_its_window_hold(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "p")
    study = project.import_case(Case.load(QUICKSTART))
    case = project.studies.case(study)
    session = project.session()
    session.run(case, upto="mesh")
    variant = case.with_({"geometry.pore.radius_nm": 2.5})
    held = Session(session.store, write=False).run(variant, upto="mesh")
    holding = frozenset(artefact.hash for artefact in held.artefacts.values())
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    unused = _put(session.store, "nanopnp/stage/x/v0.8", scratch, "u")
    before = _hashes(session.store)
    assert holding - project.storage.kept(), "the window's walk is one no record names"

    # (6) The unused clean takes only what no run and no window holds, inputs kept.
    removed = project.storage.clean(holding=holding)
    assert {entry.hash for entry in removed} == {unused.hash}
    assert _hashes(session.store) == before - {unused.hash}
    assert project.storage.usage(holding).kept_entries == len(before) - 1
    assert {entry.hash for entry in project.storage.clean(everything=True)} == before - {
        unused.hash
    }
    assert _hashes(session.store) == set()
    misses = session.store.misses
    session.run(case, upto="mesh")
    assert session.store.misses > misses
    assert project.storage.kept() <= _hashes(session.store)


def test_ver126_e_only_the_entries_named_are_removed_under_the_callers_lock(tmp_path: Path) -> None:
    # A clean-up that already holds the store has no second lock to take: it would refuse itself.
    store = Store(tmp_path / "store")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    a, b, c = (_put(store, "nanopnp/stage/x/v0.8", scratch, name) for name in "abc")
    with store.cleaning():
        removed = store.evict_only(frozenset({a.hash, c.hash, "none"}))
    assert {entry.hash for entry in removed} == {a.hash, c.hash}
    assert _hashes(store) == {b.hash}
    with store.cleaning():
        assert store.evict_only(frozenset()) == ()


def test_fr27_a_walk_in_another_program_stops_a_clean_up(tmp_path: Path) -> None:
    store = Store(tmp_path / "store")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    entry = _put(store, "nanopnp/stage/x/v0.8", scratch, "a")
    child = textwrap.dedent(
        f"""
        import sys
        from nanopnp.io.store import Store
        with Store({str(store.root)!r}).using():
            print("holding", flush=True)
            sys.stdin.readline()
        """
    )
    process = subprocess.Popen(
        [sys.executable, "-c", child], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    )
    try:
        assert process.stdout is not None
        assert process.stdout.readline().strip() == "holding"
        # (8) A walk in another program makes a clean-up refuse, removing nothing.
        with pytest.raises(StoreBusy, match="removed nothing"):
            store.evict(keep=frozenset())
        assert store.get(entry.schema, entry.hash) is not None
    finally:
        assert process.stdin is not None and process.stdout is not None
        process.stdin.close()
        process.wait(timeout=30)
        process.stdout.close()
    assert [e.hash for e in store.evict(keep=frozenset())] == [entry.hash]


def test_fr27_a_forecast_moves_no_read_mark(tmp_path: Path) -> None:
    store = Store(tmp_path / "store")
    case = Case.load(QUICKSTART)
    Session(store, write=False).run(case, upto="mesh")
    marks = [meta.with_name(READ_MARK) for meta in store.root.glob(f"artefacts/*/*/*/{META}")]
    assert marks
    for mark in marks:
        mark.touch()
        os.utime(mark, (100.0, 100.0))
    # (9) A forecast keys every stage against the store and records no read.
    keyed_walk(resolve(case, base=case.source.base), store=store, planned=set())
    assert {mark.stat().st_mtime for mark in marks} == {100.0}
