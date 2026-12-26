"""Two single terms of an installed package, which the composer's states add to a model.

A server that a states file marks ``"terms": true`` starts with them installed, and no other does.
"Extra migration" joins the ions' equation and names the case that verifies it. "Extra ionic force"
adds a force, writes an equation of its own that nothing joins, and names no case.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.physics import flow, nernst_planck
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.terms import Term

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression
    from nanopnp.physics.kernel import Context, Side
    from nanopnp.pipeline.registrar import Registrar

PACKAGE = "nanopnp-fixture-terms"
MODULE = PACKAGE.replace("-", "_")


def _migration(context: Context, side: Side, species: int) -> Expression:
    return 0.5 * nernst_planck.migration_drift(context, side, species)


def _force(context: Context, side: Side) -> Expression:
    return 0.5 * flow.ionic_force(context, side)


MIGRATION = KernelTerm(
    "Extra migration",
    "PHY-04",
    Term(
        "Extra migration",
        "PHY-04",
        r"+ \tfrac{1}{2} z_i\, \mu_i\, c_i \nabla \phi",
        joins="Nernst\N{EN DASH}Planck",
    ),
    drift=_migration,
    drift_text="0.5 z_i mu_i grad(phi~)",
    verified_by="VER-85",
)
FORCE = KernelTerm(
    "Extra ionic force",
    "PHY-08",
    Term(
        "Extra ionic force",
        "PHY-08",
        r"\mathbf{f}_2 = -\tfrac{1}{2} \left( F \sum_i z_i c_i \right) \nabla \phi",
    ),
    force=_force,
)


def register(registrar: Registrar) -> None:
    """Register the two terms."""
    registrar.written_for(0)
    registrar.term(MIGRATION)
    registrar.term(FORCE)


def install(site: Path) -> Path:
    """Write the fixture distribution into ``site``, made anew, and return it."""
    if site.exists():
        shutil.rmtree(site)
    info = site / f"{MODULE}-1.0.dist-info"
    info.mkdir(parents=True)
    shutil.copy(Path(__file__), site / f"{MODULE}.py")
    (info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {PACKAGE}\nVersion: 1.0\n", encoding="utf-8"
    )
    (info / "entry_points.txt").write_text(
        f"[nanopnp.extensions]\n{MODULE} = {MODULE}:register\n", encoding="utf-8"
    )
    return site
