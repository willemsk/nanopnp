"""VER-43, VER-60, RSK-13, CON-11: the self-test exercises the payloads an installation needs."""

from __future__ import annotations

import ast
import importlib.util
import shutil
import sys
from pathlib import Path

import pytest

from nanopnp.charge.protonation import driver
from nanopnp.cli import main as cli_main
from nanopnp.core.paths import LICENCE_NOTICE
from nanopnp.gui.workbench import selftest
from nanopnp.gui.workbench.app import STATIC
from nanopnp.gui.workbench.selftest import (
    CONSOLE,
    FRAGMENT,
    FRAGMENT_Q_NET_E,
    PAYLOADS,
    WORKBENCH,
    WORKBENCH_FILES,
    PayloadError,
    exercise_payloads,
)
from nanopnp.io.resolved import ResolvedProtonation
from tests.gui.gui_server import require_front_end

AMENDED_PAYLOAD_SET = frozenset(
    {
        "ngsolve",
        "netgen",
        "workbench",
        "MDAnalysis",
        "gemmi",
        "skimage.measure",
        "shapely.geometry",
        "gmsh",
        "pdb2pqr",
        "propka",
    }
)

# The payloads that are modules; the workbench is the built front end, served by a server child.
MODULES = tuple(payload for payload in PAYLOADS if payload != WORKBENCH)

# CON-11
NOTICE_NAMES = {
    "ngsolve": "NGSolve",
    "netgen": "Netgen",
    "MDAnalysis": "MDAnalysis",
    "gemmi": "gemmi",
    "skimage": "scikit-image",
    "shapely": "Shapely",
    "gmsh": "Gmsh",
    "pdb2pqr": "PDB2PQR",
    "propka": "PROPKA",
}


def _runtime_imports(source: Path) -> set[str]:
    tree = ast.parse(source.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.dump(node.test):
            node.body = []
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module is not None and node.level == 0:
            found.add(node.module)
            found |= {f"{node.module}.{alias.name}" for alias in node.names}
    return found


def test_rsk13_the_selftest_names_the_payloads_it_must_carry() -> None:
    assert frozenset(PAYLOADS) == AMENDED_PAYLOAD_SET

    imported = _runtime_imports(Path(selftest.__file__))
    missing = sorted(payload for payload in MODULES if payload not in imported)
    assert not missing, (
        f"{missing} are declared in nanopnp.gui.workbench.selftest.PAYLOADS but the module does "
        "not import them at run time, so the self-test would pass without them"
    )


# CON-09, CON-10
def test_rsk13_the_selftest_imports_no_undeclared_binary_payload() -> None:
    third_party = {
        name.split(".")[0]
        for name in _runtime_imports(Path(selftest.__file__))
        if name.split(".")[0] not in sys.stdlib_module_names and name.split(".")[0] != "nanopnp"
    }
    declared = {payload.split(".")[0] for payload in MODULES}
    assert third_party == declared, (
        f"the self-test imports {sorted(third_party)}; amendment A4 declares {sorted(declared)}"
    )


def test_con11_the_licence_notice_states_the_installations_licence() -> None:
    text = LICENCE_NOTICE.read_text(encoding="utf-8")
    for obligation in ("BSD-3-Clause", "LGPL-2.1", "LGPL-3", "GPL-2+"):
        assert obligation in text, f"the licence notice does not name {obligation}"
    assert "is used under the GNU General Public License, version 2 or later" in text
    assert "UMFPACK" in text


def test_ver60_the_notice_has_a_row_for_each_payload() -> None:
    assert set(NOTICE_NAMES) == {payload.split(".")[0] for payload in MODULES}
    rows = [
        line.split("|")[1]
        for line in LICENCE_NOTICE.read_text(encoding="utf-8").splitlines()
        if line.startswith("| ")
    ]
    unlisted = sorted(
        name for name in NOTICE_NAMES.values() if not any(name in row for row in rows)
    )
    assert not unlisted, f"the licence notice has no row for {unlisted}"


def test_con11_nanopnp_env_states_the_gpl_obligation_and_the_notice(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli_main(["--env"]) == 0
    printed = capsys.readouterr().out
    assert "GPL-2+" in printed
    assert str(LICENCE_NOTICE) in printed


def test_con11_an_installation_without_its_licence_notice_fails_the_selftest(
    tmp_path: Path,
) -> None:
    with pytest.raises(PayloadError) as failed:
        selftest.notice_line(tmp_path / LICENCE_NOTICE.name)
    assert failed.value.payload == LICENCE_NOTICE.name


def test_ver43_a_hidden_ngsolve_fails_naming_ngsolve(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "ngsolve", None)
    with pytest.raises(PayloadError) as failed:
        exercise_payloads({"ngsolve"})
    assert failed.value.payload == "ngsolve"


def test_ver43_an_unbuilt_front_end_fails_naming_the_workbench_and_its_build(
    tmp_path: Path,
) -> None:
    with pytest.raises(PayloadError) as failed:
        exercise_payloads({WORKBENCH}, static=tmp_path)
    assert failed.value.payload == WORKBENCH
    assert "uv run just web" in str(failed.value)


def test_ver43_a_served_file_of_other_bytes_fails_naming_the_workbench(tmp_path: Path) -> None:
    require_front_end()
    shutil.copy2(STATIC / "index.html", tmp_path / "index.html")
    for name in WORKBENCH_FILES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(STATIC / name, tmp_path / name)
    changed = tmp_path / WORKBENCH_FILES[0]
    changed.write_bytes(changed.read_bytes() + b"\n// not the built file\n")
    with pytest.raises(PayloadError) as failed:
        exercise_payloads({WORKBENCH}, static=tmp_path)
    assert failed.value.payload == WORKBENCH
    assert f"/{WORKBENCH_FILES[0]}" in str(failed.value)
    assert "not the built file" in str(failed.value)


def test_ver43_the_server_child_serves_the_built_files_unchanged() -> None:
    require_front_end()
    report = exercise_payloads({WORKBENCH})
    assert list(report) == [WORKBENCH]
    assert "served the built front end" in report[WORKBENCH]


def test_ver43_the_whole_selftest_passes(capsys: pytest.CaptureFixture[str]) -> None:
    require_front_end()
    assert cli_main(["gui", "--selftest"]) == 0
    printed = capsys.readouterr().out.splitlines()
    assert any("served the built front end" in line for line in printed)
    assert printed[-1] == f"found the licence notice at {LICENCE_NOTICE}"
    # A line per payload exercised, one for the console's shell, and the notice's.
    assert len(printed) == len([p for p in PAYLOADS if p not in ("netgen", "propka")]) + 2, printed


def test_ver115_g_the_selftest_runs_the_consoles_shell_where_ipython_imports() -> None:
    pytest.importorskip("IPython")
    report = exercise_payloads({CONSOLE})
    assert list(report) == [CONSOLE]
    assert report[CONSOLE].endswith("the console's shell ran 1 + 1 to Out[1]: 2")


pdb2pqr_installed = pytest.mark.skipif(
    not all(importlib.util.find_spec(name) for name in ("pdb2pqr", "propka")),
    reason="the structure extra carries PDB2PQR and PROPKA",
)


@pdb2pqr_installed
def test_ver60_the_selftest_protonates_the_fragment_at_both_ph_values() -> None:
    assert FRAGMENT_Q_NET_E == {2.0: 0.0, 8.0: -3.0}
    report = exercise_payloads({"pdb2pqr"})
    assert list(report) == ["pdb2pqr"]
    assert f"protonated {FRAGMENT}, +0 e at pH 2, -3 e at pH 8" in report["pdb2pqr"]


@pdb2pqr_installed
def test_ver60_charges_that_ignore_the_ph_fail_naming_propka(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    arguments = driver.pdb2pqr_arguments

    def untitrated(settings: ResolvedProtonation) -> tuple[str, ...]:
        return tuple(
            flag
            for flag in arguments(settings)
            if not flag.startswith(("--with-ph", "--titration-state-method"))
        )

    monkeypatch.setattr(driver, "pdb2pqr_arguments", untitrated)
    with pytest.raises(PayloadError) as failed:
        exercise_payloads({"pdb2pqr"})
    assert failed.value.payload == "propka"
    assert "at every pH" in str(failed.value)
