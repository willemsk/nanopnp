"""VER-43 and VER-44: the workbench's view-models, asserted without a front-end framework."""

from __future__ import annotations

import ast
import subprocess
import sys

from nanopnp.gui.convergence import ConvergenceModel
from tests import REPOSITORY

VOCABULARY = (
    "epnp-ns",
    "pnp-ns",
    "willems2020_nacl",
    "borukhov",
    "umfpack",
    "superlu",
    "no_slip",
    "supg",
    "taubin",
    '"propka"',
    "'propka'",
    "CHARMM",
    "PEOEPB",
    "SWANSON",
    "phi_V",
    "u_m_s",
    "p_Pa",
    "mol_m3",
    "profile1",
    '"hand-edit"',
    "rho_fixed_C_m3",
)


# CON-09, VER-55, CON-10, VER-60
def test_if09_the_view_models_import_no_qt_and_no_ngsolve() -> None:
    probe = (
        "import sys;"
        "import nanopnp.gui.run_model, nanopnp.api.solver,"
        " nanopnp.gui.convergence, nanopnp.gui.render,"
        " nanopnp.gui.geometry, nanopnp.gui.assess, nanopnp.gui.charge,"
        " nanopnp.gui.web.continuum, nanopnp.gui.web.physics, nanopnp.gui.web.plane;"
        "print(sorted(m for m in ('PySide6','PyQt5','PyQt6','ngsolve','netgen',"
        " 'MDAnalysis','skimage','shapely','gmsh','pdb2pqr','propka','nicegui')"
        " if m in sys.modules))"
    )
    found = subprocess.run(
        [sys.executable, "-c", probe], capture_output=True, text=True, check=True
    )
    assert found.stdout.strip() == "[]", found.stdout


# VER-43
def test_ver43_importing_the_server_loads_no_ngsolve_and_no_structure_payload() -> None:
    probe = (
        "import sys; import nanopnp.gui.workbench.server;"
        "print(sorted(m for m in ('ngsolve','netgen','MDAnalysis','skimage','shapely','gmsh',"
        " 'pdb2pqr','propka','gemmi') if m in sys.modules))"
    )
    found = subprocess.run(
        [sys.executable, "-c", probe], capture_output=True, text=True, check=True
    )
    assert found.stdout.strip() == "[]", found.stdout


def _without_payloads(source: str) -> str:
    tree = ast.parse(source)
    for node in tree.body:
        targets = (
            [node.target]
            if isinstance(node, ast.AnnAssign)
            else node.targets
            if isinstance(node, ast.Assign)
            else []
        )
        if any(isinstance(target, ast.Name) and target.id == "PAYLOADS" for target in targets):
            segment = ast.get_source_segment(source, node)
            assert segment is not None
            return source.replace(segment, "")
    return source


# FR-25
def test_if09_no_option_list_is_written_in_the_shell() -> None:
    root = REPOSITORY / "src" / "nanopnp" / "gui"
    offenders = {
        f"{path.relative_to(root)}: {value}"
        for path in root.rglob("*.py")
        for value in VOCABULARY
        if value in _without_payloads(path.read_text(encoding="utf-8"))
    }
    assert not offenders, (
        f"{sorted(offenders)} name case-file values inside gui/; every enumeration must come "
        "from the schema or from a live registry, through nanopnp.pipeline.checks.options_at"
    )


# FR-24
def test_a_warm_start_that_failed_is_not_shown_as_a_rung_that_converged() -> None:
    """The ladder starting again looked like a ladder moving on, so the failed rung closed."""
    model = ConvergenceModel()
    model.rung("target", stage=10, index=0, total=1, reporting=True, tolerance=1e-6)
    model.step(1, 1e-3, 1e-1, 1.0, 1, False)
    for index in range(2):
        model.rung(f"rung-{index}", stage=index, index=index, total=2, reporting=True, tolerance=1)
    model.settle(finished=True)
    assert [(band.failed, band.closed) for band in model.bands] == [
        (True, False),
        (False, True),
        (False, True),
    ]
    assert "failed" in model.bands[0].note()
