"""FR-27, QR-08: a store's folders stay inside it, and a killed walk's scratch is cleaned."""

from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from nanopnp.io.store import Store, StoreBusy

DIGEST = "ab" * 32


def test_fr27_a_clean_up_removes_a_killed_walks_scratch_and_never_a_live_ones(
    tmp_path: Path,
) -> None:
    """A killed run's copy of its mesh and solution stayed, and the store's size left it out."""
    store = Store(tmp_path / "store")
    child = textwrap.dedent(
        f"""
        import sys
        from nanopnp.io.store import Store
        store = Store({str(store.root)!r})
        with store.using() as held:
            folder = store.scratch(held=held)
            (folder / "solve").mkdir()
            (folder / "solve" / "state.npz").write_bytes(b"x" * 1000)
            print(folder, flush=True)
            sys.stdin.readline()
        """
    )
    process = subprocess.Popen(
        [sys.executable, "-c", child], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    )
    try:
        assert process.stdout is not None
        folder = Path(process.stdout.readline().strip())
        for clean in (lambda: store.evict(keep=frozenset()), lambda: store.remove(())):
            with pytest.raises(StoreBusy):
                clean()
        assert (folder / "solve" / "state.npz").is_file()
    finally:
        process.kill()
        process.communicate(timeout=30)
    usage = store.usage()
    assert (usage.entries, usage.total_bytes, usage.scratch_bytes) == (0, 1000, 1000)
    assert store.evict(keep=frozenset()) == ()
    assert not folder.exists()
    assert store.usage().total_bytes == 0


def test_fr27_a_clean_up_leaves_the_scratch_of_a_walk_it_cannot_see(tmp_path: Path) -> None:
    """Where a walk could take no lock, its folder may be in use however free the store looks."""
    store = Store(tmp_path / "store")
    folder = store.scratch(held=False)
    store.evict(keep=frozenset())
    assert folder.is_dir()


@pytest.mark.parametrize(
    "name", ["../../../escaped", "..", "/etc/x", "C:\\x", "KCl 0.1/1 M", "a\x00b", ""]
)
def test_qr08_a_name_gives_one_folder_inside_the_store(tmp_path: Path, name: str) -> None:
    """A name is free text of a file someone else may have written; as a path it left the store."""
    store = Store(tmp_path / "store")
    assert store.run_directory(name, DIGEST).parent == store.root / "runs"
    assert store.run_directory(name, DIGEST, upto="mesh").parent == store.root / "runs"
    assert store.sweep_directory(name, DIGEST).parent == store.root / "sweeps"
    project = Store(tmp_path / "store", runs=tmp_path / "runs")
    assert project.run_directory(name, DIGEST).parent.parent == tmp_path / "runs"
    plain = store.run_directory("KCl 0.1 M (cis)", DIGEST).name
    assert plain.startswith("KCl 0.1 M (cis)-")
