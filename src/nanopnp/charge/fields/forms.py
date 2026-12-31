"""A field document loaded, the analytic forms, and the charge field that the solve is given."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar

import yaml
from pydantic import ValidationError

from nanopnp.charge.fields.document import (
    CANONICAL_UNITS,
    CHARGE_FORMS,
    FIELD_SCHEMA,
    FieldDocument,
    FieldDocumentError,
    Form,
    FormSpec,
)
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import MissingFileError, rules_in
from nanopnp.core.typing import Expression, Mesh
from nanopnp.density.grid import RadialGrid, coefficient, read_grid
from nanopnp.io.case import said
from nanopnp.numerics.measures import FixedCharge

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.scaling import Scales
    from nanopnp.io.case import ChargeForm
    from nanopnp.numerics.measures import Measures

CHARGE_QUANTITIES: frozenset[str] = frozenset({"areal_charge_density", "volume_charge_density"})
"""The quantities :class:`ChargeField` accepts; the third is the dielectric's."""

FIELD_QUADRATURE_ORDER = 8
"""Explicit integration rule order evaluated by the source and every conservation leg."""

QUADRATURE_REFINEMENT = 3
"""Quadrature orders the agreement check adds on top of the assembly order.

Added to the explicit rule the source is assembled with
(:data:`FIELD_QUADRATURE_ORDER`), so the refined leg is a genuinely different
rule. Passing it as ``extra_order`` beside ``singular`` would not be:
:meth:`~nanopnp.numerics.measures.Measures.bonus_order` takes ``max(extra, 3)`` on
a singular form, so ``extra_order=3`` on the ``1/r`` field of PHY-16 step 6
evaluates at *exactly* the same order as ``extra_order=0`` and the two integrals
agree to the last bit [tested]. A gate that passes because its two sides are the
same computation is worse than no gate.
"""

DEFAULT_RAMP_NM = 0.2
"""Width of the per-plane ramp of §4.4's NOTE, in nm.

Two to four times the element size at the reference pore wall, which is the
condition for the mesh side's quadrature error to be negligible while the ramp
stays far below the ~14 nm over which the cumulative varies.
"""


def load_document(path: str | Path) -> FieldDocument:
    """Read and validate a field header document; refuse invalid YAML or fields."""
    source = Path(path)
    if not source.is_file():
        raise MissingFileError(f"There is no field document at {str(source)!r}.")
    try:
        payload = load_yaml(source.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        raise FieldDocumentError(
            f"{source.name}: the file is not UTF-8 text. Save it as UTF-8."
        ) from None
    except yaml.YAMLError as error:
        raise FieldDocumentError(f"{source.name}: not valid YAML: {error}") from error
    if not isinstance(payload, dict):
        raise FieldDocumentError(
            f"{source.name}: a field document is a mapping, not {type(payload).__name__}."
        )
    try:
        document = FieldDocument.model_validate(payload)
    except ValidationError as error:
        raise FieldDocumentError(
            f"{source.name}: {_problems(error)}", rule=rules_in(error.errors())
        ) from error
    installed = None if document.form is None else CHARGE_FORMS.used(document.form.name)
    if installed is not None:
        raise FieldDocumentError(
            f"{source.name}: the form {installed.name!r} is {installed.package} "
            f"{installed.version}'s, and a field document records no package. Write it in the "
            "case at inputs.charge.form.",
            case_paths=("inputs.charge.form",),
        )
    return document


def _pair(values: Sequence[float]) -> str:
    return f"({', '.join(f'{value:g}' for value in values)})"


def _problems(error: ValidationError) -> str:
    return " ".join(
        f"{'.'.join(str(part) for part in problem['loc']) or 'The document'}: {said(problem)}"
        for problem in error.errors()
    )


def load_grid(document: FieldDocument, *, base: Path) -> RadialGrid:
    """Return the grid a document describes, with its values converted to SI.

    Parameters
    ----------
    base
        Directory a relative data.path is resolved against.
    """
    import numpy as np

    if document.form is not None:
        grid = create_form(document.form)
    else:
        assert document.data is not None  # the validator admits no third case
        path = document.data.path
        resolved = path if path.is_absolute() else base / path
        # Ahead of the read, not after it: a declared digest is a statement about
        # the bytes, and checking it costs one pass over the buffer where parsing
        # the 77 MB reference table before refusing it costs a couple of seconds
        # (1.6 s measured for an 84 MB %Grid table).
        if document.data.sha256 is not None:
            from nanopnp.core.hashing import file_hash

            digest = file_hash(resolved)
            if digest != document.data.sha256:
                raise FieldDocumentError(
                    f"{resolved.name!r} hashes to {digest}, and the document declares "
                    f"{document.data.sha256}. The header describes different bytes."
                )
        grid = read_grid(resolved, format=document.data.format)
    factor = document.unit_factor
    if factor != 1.0:
        grid = RadialGrid(
            origin_nm=grid.origin_nm,
            spacing_nm=grid.spacing_nm,
            values=grid.values * factor,
        )
    declared = document.grid
    if declared is not None:
        found = (tuple(grid.origin_nm), tuple(grid.spacing_nm), tuple(grid.shape))
        expected = (
            tuple(declared.origin_nm),
            tuple(declared.spacing_nm),
            tuple(declared.shape),
        )
        if found[2] != expected[2] or not np.allclose(found[:2], expected[:2], rtol=0.0, atol=1e-9):
            raise FieldDocumentError(
                f"The document declares the grid origin {_pair(declared.origin_nm)} nm, "
                f"spacing {_pair(declared.spacing_nm)} nm and shape {_pair(declared.shape)}. "
                f"The data has the origin {_pair(grid.origin_nm)} nm, spacing "
                f"{_pair(grid.spacing_nm)} nm and shape {_pair(grid.shape)}."
            )
    return grid


def create_form(spec: FormSpec) -> RadialGrid:
    """Return the grid a FormSpec describes, in canonical SI units."""
    import numpy as np

    registered = CHARGE_FORMS.find(spec.name)
    if registered is None:
        raise FieldDocumentError(
            f"The field form {spec.name!r} is not registered. The forms are "
            f"{', '.join(CHARGE_FORMS.names()) or 'none'}."
        )
    n_r, n_z = spec.shape
    r_nm = spec.origin_nm[0] + spec.spacing_nm[0] * np.arange(n_r, dtype=np.float64)
    z_nm = spec.origin_nm[1] + spec.spacing_nm[1] * np.arange(n_z, dtype=np.float64)
    try:
        values = registered.builder(r_nm, z_nm, spec.parameters)
    except KeyError as error:
        raise FieldDocumentError(
            f"The field form {spec.name!r} needs the parameter {error.args[0]!r}, which the "
            "document does not set."
        ) from error
    return RadialGrid.from_axes(r_nm, z_nm, values)


def _uniform(r_nm: np.ndarray, z_nm: np.ndarray, parameters: Mapping[str, float]) -> np.ndarray:
    import numpy as np

    return np.full((z_nm.size, r_nm.size), float(parameters["value"]), dtype=np.float64)


def _gaussian_ring(
    r_nm: np.ndarray, z_nm: np.ndarray, parameters: Mapping[str, float]
) -> np.ndarray:
    import numpy as np

    r0 = float(parameters["centre_r_nm"])
    z0 = float(parameters["centre_z_nm"])
    width_m = float(parameters["width_nm"]) * 1e-9
    charge_C = float(parameters["charge_e"]) * ELEMENTARY_CHARGE
    dr = (r_nm[None, :] - r0) * 1e-9
    dz = (z_nm[:, None] - z0) * 1e-9
    return charge_C / (np.pi * width_m**2) * np.exp(-(dr**2 + dz**2) / width_m**2)


def _slab(r_nm: np.ndarray, z_nm: np.ndarray, parameters: Mapping[str, float]) -> np.ndarray:
    import numpy as np

    inside_r = (r_nm[None, :] >= parameters["r_min_nm"]) & (r_nm[None, :] <= parameters["r_max_nm"])
    inside_z = (z_nm[:, None] >= parameters["z_min_nm"]) & (z_nm[:, None] <= parameters["z_max_nm"])
    return np.where(inside_r & inside_z, float(parameters["value"]), 0.0)


CHARGE_FORMS.register("uniform", Form(_uniform))
CHARGE_FORMS.register("gaussian_ring", Form(_gaussian_ring, charge_parameter="charge_e"))
CHARGE_FORMS.register("slab", Form(_slab))


@dataclass(frozen=True)
class ChargeField:
    """A supplied fixed-charge field, ready to be assembled onto a mesh.

    Parameters
    ----------
    deposit
        Whether a solve hands each grid point's charge to the mesh cell that holds it, in place of
        sampling the map; :func:`nanopnp.charge.stage.place` does so.
    """

    document: FieldDocument
    grid: RadialGrid
    source: Path | None
    deposit: bool = False
    quadrature_order: ClassVar[int] = FIELD_QUADRATURE_ORDER

    def __post_init__(self) -> None:
        if self.document.quantity not in CHARGE_QUANTITIES:
            raise FieldDocumentError(
                f"inputs.charge names the quantity {self.document.quantity!r}. A fixed-charge "
                f"field is one of {', '.join(sorted(CHARGE_QUANTITIES))}. A solid fraction is "
                "the dielectric field. Put it under inputs.eps_r.",
                case_paths=("inputs.charge",),
                rule=("§4.4",),
            )

    @property
    def is_areal(self) -> bool:
        """Return whether the 1/(2 pi r) projection and the axis guard apply."""
        return self.document.quantity == "areal_charge_density"

    def volume_density_C_m3(self) -> Expression:
        """Return the SI volume charge density in C m^-3 as a coefficient function."""
        import ngsolve as ngs

        interpolant = coefficient(self.grid)
        if not self.is_areal:
            return interpolant
        cutoff = self.document.axis_cutoff_nm
        # ``ngs.x`` is r in nm; the projection needs it in metres.
        projected = interpolant / (2.0 * ngs.pi * ngs.x * 1e-9)
        return ngs.IfPos(ngs.x - cutoff, projected, 0.0)

    def fixed_charge_C_m3(self) -> FixedCharge:
        """Return the SI volume density with the rule it is assembled with."""
        return FixedCharge(self.volume_density_C_m3(), self.quadrature_order)

    def assemble(self, scales: Scales) -> FixedCharge:
        """Return the dimensionless rho~_pore the weak form takes, scaled by scales."""
        return self.fixed_charge_C_m3().scaled(1.0 / scales.charge_density_C_m3)

    def guard_deficit_C(self) -> float:
        """Return the charge the axis guard deletes, in coulombs, measured on the grid.

        It deletes none of a map that is deposited, since nothing is then divided by r.
        """
        if self.deposit or not self.is_areal:
            return 0.0
        return self.grid.integral(
            weights={"r": self.grid.truncated_weights("r", self.document.axis_cutoff_nm)}
        )

    def areal_grid(self) -> RadialGrid:
        """Return the grid as an areal density in C m^-2, a volume one times ``2πr``."""
        import numpy as np

        if self.is_areal:
            return self.grid
        jacobian = 2.0 * np.pi * self.grid.r_nm * 1e-9
        return replace(self.grid, values=self.grid.values * jacobian[None, :])

    def planar_integral_C(self) -> float:
        """Return the source grid's own charge, Q_grid, in coulombs."""
        if self.is_areal:
            return self.grid.planar_integral()
        return self.grid.integral(radial=True)

    def mesh_integral_C(self, mesh: Mesh, measures: Measures, *, refined: bool = False) -> float:
        """Return the assembled density integrated over the mesh, Q_mesh, in coulombs.

        Parameters
        ----------
        refined
            Also evaluate the refinement orders above the assembly rule.
        """
        rule_order = self.quadrature_order + (QUADRATURE_REFINEMENT if refined else 0)
        integral_nm = measures.integrate(
            self.volume_density_C_m3(),
            mesh,
            rule_order=rule_order,
            what="the assembled fixed charge",
        )
        # nm^3 -> m^3 for the (r dr dz) the measure returned, and the 2 pi the
        # axisymmetric volume element carries.
        return 2.0 * math.pi * 1e-27 * integral_nm

    def mesh_cumulative_C(
        self,
        mesh: Mesh,
        measures: Measures,
        planes_nm: Sequence[float],
        *,
        ramp_nm: float = DEFAULT_RAMP_NM,
    ) -> tuple[float, ...]:
        """Return the mesh-side cumulative charge below each plane, ramped."""
        import ngsolve as ngs

        density = self.volume_density_C_m3()
        values: list[float] = []
        for plane in planes_nm:
            raw = (plane + 0.5 * ramp_nm - ngs.y) / ramp_nm
            weight = ngs.IfPos(raw, ngs.IfPos(raw - 1.0, 1.0, raw), 0.0)
            values.append(
                2.0
                * math.pi
                * 1e-27
                * measures.integrate(
                    density * weight,
                    mesh,
                    rule_order=self.quadrature_order,
                    what=f"the cumulative fixed charge below z = {plane:g} nm",
                )
            )
        return tuple(values)

    def grid_cumulative_C(
        self, planes_nm: Sequence[float], *, ramp_nm: float = DEFAULT_RAMP_NM
    ) -> tuple[float, ...]:
        """Return the grid-side cumulative charge below each plane, ramped alike."""
        return self.grid.cumulative(planes_nm, ramp_nm=ramp_nm, radial=not self.is_areal)


def load_field(path: str | Path) -> ChargeField:
    """Read a field document and its grid, and return the charge field."""
    source = Path(path)
    document = load_document(source)
    return ChargeField(
        document=document, grid=load_grid(document, base=source.parent), source=source
    )


def case_field(form: ChargeForm) -> ChargeField:
    """Return the charge field a form written in the case at ``inputs.charge.form`` describes."""
    payload: dict[str, object] = {
        "schema": FIELD_SCHEMA,
        "name": form.name,
        "quantity": form.quantity,
        "units": CANONICAL_UNITS[form.quantity],
        "provenance": {"source": "inputs.charge.form"},
        "form": {
            "name": form.name,
            "parameters": dict(form.parameters),
            "origin_nm": form.origin_nm,
            "spacing_nm": form.spacing_nm,
            "shape": form.shape,
        },
        "q_net_e": form.q_net_e,
    }
    if form.axis_cutoff_nm is not None:
        payload["axis_cutoff_nm"] = form.axis_cutoff_nm
    try:
        document = FieldDocument.model_validate(payload)
    except ValidationError as error:
        raise FieldDocumentError(
            f"inputs.charge.form: {_problems(error)}",
            case_paths=("inputs.charge.form",),
            rule=rules_in(error.errors()),
        ) from error
    return ChargeField(document=document, grid=load_grid(document, base=Path()), source=None)
