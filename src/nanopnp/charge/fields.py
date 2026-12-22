"""Supplied fixed-charge and solid-fraction fields, and the conservation gate."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, Literal, TypeAlias

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import (
    EXIT_GATE,
    MissingFileError,
    NanopnpError,
    RuledValueError,
    numbered,
    rules_in,
)
from nanopnp.core.registry import Registry
from nanopnp.core.typing import Expression, Mesh
from nanopnp.density.grid import (
    RadialGrid,
    RingMaximum,
    coefficient,
    read_grid,
)
from nanopnp.io.case import said
from nanopnp.numerics.measures import FixedCharge

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Callable, Mapping, Sequence

    import numpy as np

    from nanopnp.charge.kernel import SourceAtoms
    from nanopnp.core.scaling import Scales
    from nanopnp.io.case import ChargeForm
    from nanopnp.numerics.measures import Measures

FIELD_SCHEMA = "nanopnp/field/v0.5"
"""Schema identifier every supplied field document declares (§5.3.1)."""

FIELD_FORMAT = "field1"
"""``inputs.charge.format`` naming the header document rather than the data."""

Quantity: TypeAlias = Literal["areal_charge_density", "volume_charge_density", "solid_fraction"]
"""The three quantities a supplied field may carry (§5.3.1 NOTE)."""

QUANTITIES: dict[str, dict[str, float]] = {
    # Quantity -> accepted unit -> factor onto the canonical SI unit. Declared
    # rather than inferred: the reference's own table stores the charge sum
    # *without* ``e`` (units m^-2) and its COMSOL assembly multiplies by
    # ``e_const``, so a table read as C m^-2 would be wrong by 1.6e-19 with
    # nothing to say so
    # (`knowledge/04-clya-geometry-and-charge/08-gaps-and-ambiguities-questions-for-the.md` G5,
    # settled on the delivered table).
    "areal_charge_density": {"C/m^2": 1.0, "e/m^2": ELEMENTARY_CHARGE},
    "volume_charge_density": {"C/m^3": 1.0, "e/m^3": ELEMENTARY_CHARGE},
    "solid_fraction": {"1": 1.0},
}
"""Accepted units per quantity, against the factor onto the canonical SI unit."""

CANONICAL_UNITS: dict[str, str] = {
    "areal_charge_density": "C/m^2",
    "volume_charge_density": "C/m^3",
    "solid_fraction": "1",
}
"""The SI unit each quantity is held in once loaded."""

REFUSED_QUANTITIES: dict[str, str] = {
    name: (
        # §4.4
        "an absolute relative-permittivity field cannot carry the permittivity's dependence on "
        "concentration: "
        "eps_w = eps_r,f0 * eps_r,f^c(<c>) and <c> is solved for, so a static field would silently "
        "disable the permittivity correction while the run continued to report ePNP-NS. Supply a "
        "solid fraction chi in [0, 1] instead and the solver blends "
        "eps_r = chi * eps_p + (1 - chi) * eps_r,f(<c>)"
    )
    for name in ("relative_permittivity", "permittivity", "eps_r", "epsilon_r", "dielectric")
}
"""Quantities refused with their own diagnostic rather than as unknown names.

An absolute ``eps_r`` field is the mistake §4.4's NOTE exists to prevent, and
"not one of the three accepted names" would be a true diagnostic that teaches a
reader nothing about why.
"""

REFUSED_RULE: tuple[str, ...] = ("PHY-11", "PHY-12", "PHY-20")
"""The clauses the refusal of a quantity in ``REFUSED_QUANTITIES`` enforces."""

CHARGE_QUANTITIES: frozenset[str] = frozenset({"areal_charge_density", "volume_charge_density"})
"""The quantities :class:`ChargeField` accepts; the third is the dielectric's."""

DEFAULT_AXIS_CUTOFF_NM = 0.01
"""PHY-18's axis guard: ``r < 0.01 nm -> 0``, as the reference model applies it."""

FIELD_QUADRATURE_ORDER = 8
"""Explicit integration rule order evaluated by the source and every conservation leg."""

CONSERVATION_TOL = 1.0e-3
"""QR-03's budget on each leg of the conservation check."""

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

QUADRATURE_TOL = 1.0e-4
"""Budget on the order / order + 3 agreement of the mesh integral.

A tenth of QR-03's, because this is not a physical error but a statement about
whether the deployed mesh resolves the field: without it the gate reports a
number it cannot defend. NUM-07's order floor is about ``1/r`` and says nothing
about a Gaussian of width 0.085 nm on 0.05 nm elements.
"""

RING_TOL = 1.0e-4
"""Budget on the boundary ring against the grid's interior maximum.

The interpolant is padded to zero outside its box, which hides truncation; this
is the gate that refuses to hide it. PHY-16 step 4's ">= 4 sigma beyond the
protein" delivers ``exp(-16) = 1.1e-7`` of peak, three decades of headroom, and
the reference grid clears it by twenty [tested].
"""

DEFAULT_RAMP_NM = 0.2
"""Width of the per-plane ramp of §4.4's NOTE, in nm.

Two to four times the element size at the reference pore wall, which is the
condition for the mesh side's quadrature error to be negligible while the ramp
stays far below the ~14 nm over which the cumulative varies.
"""

DEFAULT_PLANE_COUNT = 12
"""Planes the per-``z`` cumulative is evaluated at when a caller names none."""

NEUTRAL_Q_NET_E = 1e-6
"""``|Q_net|`` at or below which a deposited charge is net-neutral, in e.

The protonation gate holds every frame's ``Q_net`` to within this of an integer
(``charge.protonation.Q_NET_TOLERANCE_E``), so a frame mean this small is a
zero summed in floating point: ``fsum`` of CHARMM's decimal charges is ~1e-17 e,
not 0, and every relative leg against it is round-off over round-off.
"""

PLANE_SMOOTHING_NM = 0.5
"""``s`` of the producer path's per-plane weight ``1/2 erfc((z - p)/s)``, in nm.

The consumer path keeps its 0.2 nm ramp. A polynomial of the deposit's order
approximates this smooth weight to about ``0.064 h^3 |W'''|`` on an element of
size ``h``, 6e-4 on ClyA's 0.1 nm protein elements, where the ramp's kinks leave
``h/(16 s) = 0.03`` (§4.4 NOTE on the producer path).
"""


class FieldDocumentError(NanopnpError):
    """A field document is not one, or does not describe the data it names."""

    exit_code = EXIT_GATE


class ChargeFieldError(NanopnpError):
    """A charge map's build, or a supplied field, failed one of the charge gates.

    Parameters
    ----------
    criterion
        The check that failed, as ``solid share``; empty where the raise is no named check.
    numbers
        What it measured, by name, in the unit the name ends with: ``_nm`` or ``_e``; a count, a
        share or a relative error has none. A place is ``r_nm`` and ``z_nm``, a plane ``z_nm``.
    """

    exit_code = EXIT_GATE

    def __init__(
        self,
        gate: str,
        quantity: str,
        location: str | None = None,
        *,
        criterion: str = "",
        numbers: Mapping[str, float] | None = None,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
    ) -> None:
        self.criterion = criterion
        self.numbers = numbered(numbers)
        where = f" at {location}" if location is not None else ""
        super().__init__(
            f"Charge gate{where}: {gate}. {quantity}", case_paths=case_paths, file=file, rule=rule
        )
        self.gate = gate
        self.quantity = quantity
        self.location = location


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class GridSpec(_Strict):
    """The grid descriptor the header declares, checked against the data."""

    origin_nm: tuple[float, float] = Field(
        description="Coordinates (r, z) of the first sample, in nm; checked against the data."
    )
    spacing_nm: tuple[float, float] = Field(
        description="Sample spacing (dr, dz), in nm; checked against the data."
    )
    shape: tuple[int, int] = Field(
        description="Sample counts (n_r, n_z); checked against the data."
    )


class DataSpec(_Strict):
    """The data file a header refers to, and how to read it."""

    path: Path = Field(
        description="Data file; a relative path is read from the directory of this document."
    )
    format: str | None = Field(
        default=None,
        description=(
            "Grid file format: npz, dx, mrc or comsolgrid. Unset: read from the file suffix."
        ),
    )
    sha256: str | None = Field(
        default=None,
        description="SHA-256 of the data file; when set, the file is refused if it differs.",
    )


class FormSpec(_Strict):
    """A named analytic form standing in for a data file, with typed parameters."""

    name: str = Field(description="Name of a registered analytic form, such as gaussian_ring.")
    parameters: dict[str, float] = Field(
        default_factory=dict,
        description=(
            "Numeric parameters the form reads, by name. A charge parameter such as "
            "gaussian_ring's charge_e (in e) and q_net_e must have one sign."
        ),
    )
    origin_nm: tuple[float, float] = Field(
        description="Coordinates (r, z) of the first sample the form is evaluated at, in nm."
    )
    spacing_nm: tuple[float, float] = Field(
        description="Sample spacing (dr, dz) of the form's grid, in nm."
    )
    shape: tuple[int, int] = Field(description="Sample counts (n_r, n_z) of the form's grid.")


class FieldProvenance(_Strict):
    """Where a field came from, for the manifest."""

    source: str = Field(description="What produced the field, such as a tool, a model or a paper.")
    citation: str | None = Field(
        default=None, description="Reference for the field, recorded in the manifest."
    )
    notes: str | None = Field(
        default=None, description="Free text recorded with the field's provenance."
    )


class FieldDocument(_Strict):
    """A supplied field's header document."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_id: str = Field(
        alias="schema",
        description=f"Schema identifier; must be {FIELD_SCHEMA}.",
    )
    name: str = Field(description="Label for the field, recorded in the manifest.")
    quantity: str = Field(
        description=(
            "What the field holds: areal_charge_density, volume_charge_density or solid_fraction."
        )
    )
    units: str = Field(
        description=(
            "Unit of the data: C/m^2 or e/m^2 (areal charge), C/m^3 or e/m^3 (volume charge), "
            "1 (solid fraction). An analytic form must use the SI unit."
        )
    )
    provenance: FieldProvenance = Field(description="Where the field came from.")
    data: DataSpec | None = Field(
        default=None, description="Data file to read; give exactly one of data and form."
    )
    form: FormSpec | None = Field(
        default=None, description="Analytic form to evaluate; give exactly one of data and form."
    )
    grid: GridSpec | None = Field(
        default=None,
        description="Grid the data file is declared to have; a mismatch is refused.",
    )
    # Finite, or every ``> tol`` conservation test downstream passes on NaN.
    axis_cutoff_nm: float = Field(
        default=DEFAULT_AXIS_CUTOFF_NM,
        allow_inf_nan=False,
        description=(
            # PHY-18
            "Axis cutoff in nm: an areal charge density is set to zero for r below "
            "it. Not negative."
        ),
    )
    q_net_e: float | None = Field(
        default=None,
        allow_inf_nan=False,
        description=(
            "Declared net charge in e: the field's integral over r >= 0, planar for an areal "
            "density and 2 pi r-weighted for a volume density, which the grid is checked against. "
            "Unset: the grid integral is used."
        ),
    )
    model_frame_centre_z_nm: float | None = Field(
        default=None,
        allow_inf_nan=False,
        description=(
            "z of the membrane centre in the frame the field was written in, in nm. On a generated "
            "mesh, a value other than geometry.membrane.centre_z_nm is refused."
        ),
    )

    @model_validator(mode="after")
    def _check(self) -> FieldDocument:
        problems: list[str] = []
        if self.schema_id != FIELD_SCHEMA:
            problems.append(f"schema is {self.schema_id!r} and must be {FIELD_SCHEMA!r}")
        refusal = REFUSED_QUANTITIES.get(self.quantity)
        if refusal is not None:
            raise RuledValueError(
                f"The quantity {self.quantity!r} is refused: {refusal}", rule=REFUSED_RULE
            )
        accepted = QUANTITIES.get(self.quantity)
        if accepted is None:
            raise ValueError(
                f"The quantity {self.quantity!r} is not one this release reads. The quantities "
                f"are {', '.join(sorted(QUANTITIES))}."
            )
        if self.units not in accepted:
            problems.append(
                f"units {self.units!r} do not belong to quantity {self.quantity!r}; the accepted "
                f"units are {', '.join(sorted(accepted))}"
            )
        if (self.data is None) == (self.form is None):
            problems.append(
                "a field document names exactly one of data: (a file on disk) and form: (a "
                "registered analytic form)"
            )
        if self.form is not None and self.units != CANONICAL_UNITS[self.quantity]:
            problems.append(
                f"an analytic form produces SI values, so units must be "
                f"{CANONICAL_UNITS[self.quantity]!r} and not {self.units!r}"
            )
        if self.axis_cutoff_nm < 0.0:
            problems.append(f"axis_cutoff_nm is {self.axis_cutoff_nm} and cannot be negative")
        stated = self._form_charge()
        if stated is not None and self.q_net_e is not None:
            key, charge = stated
            if _sign(charge) != _sign(self.q_net_e):
                problems.append(
                    f"{key} is {charge:g} and q_net_e is {self.q_net_e:g}: the charge is stated "
                    "twice, and the two must have one sign (a zero beside a non-zero is refused); "
                    "correct one of them, or omit q_net_e"
                )
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def _form_charge(self) -> tuple[str, float] | None:
        if self.form is None:
            return None
        registered = CHARGE_FORMS.find(self.form.name)
        parameter = None if registered is None else registered.charge_parameter
        if parameter is None or parameter not in self.form.parameters:
            return None
        return f"form.parameters.{parameter}", self.form.parameters[parameter]

    @property
    def form_charge_key(self) -> str | None:
        """Return the document key of the charge its form states, or None if it states none."""
        stated = self._form_charge()
        return None if stated is None else stated[0]

    @property
    def q_net_C(self) -> float | None:
        """Return the declared net charge in coulombs, or None if none was declared."""
        return None if self.q_net_e is None else self.q_net_e * ELEMENTARY_CHARGE

    @property
    def unit_factor(self) -> float:
        """Return the factor from the declared units onto the SI unit."""
        return QUANTITIES[self.quantity][self.units]

    def summary(self) -> dict[str, object]:
        """Return what the manifest records about this header."""
        return {
            "name": self.name,
            "quantity": self.quantity,
            "units": self.units,
            "canonical_units": CANONICAL_UNITS[self.quantity],
            "axis_cutoff_nm": self.axis_cutoff_nm,
            "q_net_e": self.q_net_e,
            "provenance": self.provenance.model_dump(mode="json"),
            "source": (
                {"file": self.data.path.name}
                if self.data is not None
                else {"form": self.form.name if self.form is not None else "unknown"}
            ),
        }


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


FormBuilder: TypeAlias = "Callable[[np.ndarray, np.ndarray, Mapping[str, float]], np.ndarray]"
"""A named form: the two axes in nm and its parameters, to SI values ``[i_z, i_r]``."""


@dataclass(frozen=True)
class Form:
    """A registered analytic field form, and the parameter that states its charge in e."""

    builder: FormBuilder
    charge_parameter: str | None = None


CHARGE_FORMS: Registry[Form] = Registry(
    "field form", door="charge_form", case_paths=("inputs.charge.form.name",)
)
"""The analytic forms a case names at ``inputs.charge.form.name``, a document at ``form.name``."""


def _sign(value: float) -> int:
    return (value > 0.0) - (value < 0.0)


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
    """A supplied fixed-charge field, ready to be assembled onto a mesh."""

    document: FieldDocument
    grid: RadialGrid
    source: Path | None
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
        """Return the charge the axis guard deletes, in coulombs, measured on the grid."""
        if not self.is_areal:
            return 0.0
        return self.grid.integral(
            weights={"r": self.grid.truncated_weights("r", self.document.axis_cutoff_nm)}
        )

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


def _relative(deviation: float, reference: float) -> float:
    if reference == 0.0:
        return 0.0 if deviation == 0.0 else float("inf")
    return deviation / reference


@dataclass(frozen=True)
class ConservationReport:
    """The PHY-19 conservation check, decomposed.

    Parameters
    ----------
    q_net_C
        Declared net charge in C, or None when none was declared.
    charge_key
        The document key of the charge the field's form states, if it states one.
    """

    q_net_C: float | None
    q_grid_C: float
    q_mesh_C: float
    q_mesh_refined_C: float
    guard_deficit_C: float
    ring: RingMaximum
    interior_maximum: float
    planes_nm: tuple[float, ...]
    grid_cumulative_C: tuple[float, ...]
    mesh_cumulative_C: tuple[float, ...]
    ramp_nm: float
    charge_key: str | None = None

    @property
    def reference_C(self) -> float:
        """Return the magnitude every absolute tolerance is taken against."""
        return abs(self.q_net_C if self.q_net_C is not None else self.q_grid_C)

    @property
    def producer_error(self) -> float | None:
        """Return (Q_grid - Q_net) / |Q_net|, or None if none was declared."""
        if self.q_net_C is None:
            return None
        return _relative(self.q_grid_C - self.q_net_C, abs(self.q_net_C))

    @property
    def consumer_error(self) -> float:
        """Return (Q_mesh - Q_grid) / |Q_grid|."""
        return _relative(self.q_mesh_C - self.q_grid_C, abs(self.q_grid_C))

    @property
    def quadrature_error(self) -> float:
        """Return |Q_mesh(order) - Q_mesh(order + 3)| / reference."""
        return _relative(abs(self.q_mesh_C - self.q_mesh_refined_C), self.reference_C)

    @property
    def ring_ratio(self) -> float:
        """Return the boundary ring against the grid's interior maximum."""
        return self.ring.value / self.interior_maximum if self.interior_maximum else 0.0

    @property
    def worst_plane(self) -> tuple[float, float]:
        """Return the plane with the largest cumulative error, and that error; NaN ranks highest."""
        if not self.planes_nm:
            return (float("nan"), 0.0)
        errors = [
            (_relative(abs(mesh - grid), self.reference_C), plane)
            for plane, grid, mesh in zip(
                self.planes_nm, self.grid_cumulative_C, self.mesh_cumulative_C, strict=True
            )
        ]
        error, plane = max(errors, key=lambda item: math.inf if math.isnan(item[0]) else item[0])
        return (plane, error)

    def summary(self) -> dict[str, object]:
        """Return the manifest's record of this check."""
        plane, plane_error = self.worst_plane
        return {
            "q_net_e": None if self.q_net_C is None else self.q_net_C / ELEMENTARY_CHARGE,
            "q_grid_e": self.q_grid_C / ELEMENTARY_CHARGE,
            "q_mesh_e": self.q_mesh_C / ELEMENTARY_CHARGE,
            "producer": (
                {"status": "not run", "reason": "the field document declares no q_net_e"}
                if self.producer_error is None
                else {"relative_error": self.producer_error, "tolerance": CONSERVATION_TOL}
            ),
            "consumer": {
                "relative_error": self.consumer_error,
                "tolerance": CONSERVATION_TOL,
            },
            "quadrature_agreement": {
                "relative_error": self.quadrature_error,
                "tolerance": QUADRATURE_TOL,
            },
            "axis_guard_deficit_e": self.guard_deficit_C / ELEMENTARY_CHARGE,
            "boundary_ring": {**self.ring.summary(), "ratio": self.ring_ratio},
            "per_plane": {
                "ramp_nm": self.ramp_nm,
                "count": len(self.planes_nm),
                "worst_plane_z_nm": plane,
                "worst_relative_error": plane_error,
            },
            "interpolation": "bilinear",
        }


def default_planes(field: ChargeField, count: int = DEFAULT_PLANE_COUNT) -> tuple[float, ...]:
    """Return a ladder of z planes spanning the grid, ends excluded."""
    (_, _), (z_min, z_max) = field.grid.extent_nm
    step = (z_max - z_min) / (count + 1)
    return tuple(z_min + step * (index + 1) for index in range(count))


def conservation(
    field: ChargeField,
    mesh: Mesh,
    measures: Measures,
    *,
    planes_nm: Sequence[float] | None = None,
    ramp_nm: float = DEFAULT_RAMP_NM,
) -> ConservationReport:
    """Measure the conservation check on the deployed mesh, without gating it."""
    planes = tuple(planes_nm) if planes_nm is not None else default_planes(field)
    return ConservationReport(
        q_net_C=field.document.q_net_C,
        q_grid_C=field.planar_integral_C(),
        q_mesh_C=field.mesh_integral_C(mesh, measures),
        q_mesh_refined_C=field.mesh_integral_C(mesh, measures, refined=True),
        guard_deficit_C=field.guard_deficit_C(),
        ring=field.grid.boundary_ring_maximum(),
        interior_maximum=field.grid.interior_maximum(),
        planes_nm=planes,
        grid_cumulative_C=field.grid_cumulative_C(planes, ramp_nm=ramp_nm),
        mesh_cumulative_C=field.mesh_cumulative_C(mesh, measures, planes, ramp_nm=ramp_nm),
        ramp_nm=ramp_nm,
        charge_key=field.document.form_charge_key,
    )


@dataclass(frozen=True)
class DepositConservation:
    """The conservation check for a deposited charge, against the source atoms.

    Parameters
    ----------
    q_net_C
        Declared net charge, in C.
    planes_nm, smoothing_nm
        The planes and the smoothing width of their weight, in nm.
    """

    q_net_C: float
    q_grid_C: float
    q_mesh_C: float
    q_mesh_refined_C: float
    guard_deficit_C: float
    ring: RingMaximum
    interior_maximum: float
    planes_nm: tuple[float, ...]
    smoothing_nm: float
    source_cumulative_C: tuple[float, ...]
    grid_cumulative_C: tuple[float, ...]
    mesh_cumulative_C: tuple[float, ...]

    @property
    def reference_C(self) -> float:
        """Return |Q_net|, the magnitude every relative error is taken against."""
        return abs(self.q_net_C)

    @property
    def producer_error(self) -> float:
        """Return (Q_grid - Q_net) / |Q_net|."""
        return _relative(self.q_grid_C - self.q_net_C, abs(self.q_net_C))

    @property
    def consumer_error(self) -> float:
        """Return (Q_mesh - Q_grid) / |Q_grid|."""
        return _relative(self.q_mesh_C - self.q_grid_C, abs(self.q_grid_C))

    @property
    def quadrature_error(self) -> float:
        """Return |Q_mesh(order) - Q_mesh(order + 3)| / |Q_net|."""
        return _relative(abs(self.q_mesh_C - self.q_mesh_refined_C), self.reference_C)

    @property
    def ring_ratio(self) -> float:
        """Return the lattice's boundary ring against its interior maximum."""
        return self.ring.value / self.interior_maximum if self.interior_maximum else 0.0

    def worst_plane(self, side: str) -> tuple[float, float]:
        """Return the plane where side is furthest from the atoms, and that error."""
        values = self.grid_cumulative_C if side == "grid" else self.mesh_cumulative_C
        if not self.planes_nm:
            return (float("nan"), 0.0)
        errors = [
            (_relative(abs(found - source), self.reference_C), plane)
            for plane, source, found in zip(
                self.planes_nm, self.source_cumulative_C, values, strict=True
            )
        ]
        error, plane = max(errors, key=lambda item: math.inf if math.isnan(item[0]) else item[0])
        return (plane, error)

    def summary(self) -> dict[str, object]:
        """Return the manifest's record of this check."""
        grid_plane, grid_error = self.worst_plane("grid")
        mesh_plane, mesh_error = self.worst_plane("mesh")
        return {
            "q_net_e": self.q_net_C / ELEMENTARY_CHARGE,
            "q_grid_e": self.q_grid_C / ELEMENTARY_CHARGE,
            "q_mesh_e": self.q_mesh_C / ELEMENTARY_CHARGE,
            "producer": {"relative_error": self.producer_error, "tolerance": CONSERVATION_TOL},
            "consumer": {"relative_error": self.consumer_error, "tolerance": CONSERVATION_TOL},
            "quadrature_agreement": {
                "relative_error": self.quadrature_error,
                "tolerance": QUADRATURE_TOL,
            },
            "axis_guard_deficit_e": self.guard_deficit_C / ELEMENTARY_CHARGE,
            "boundary_ring": {**self.ring.summary(), "ratio": self.ring_ratio},
            "per_plane": {
                "reference": "source atoms, in closed form",
                "weight": "1/2 erfc((z - p)/s)",
                "smoothing_nm": self.smoothing_nm,
                "count": len(self.planes_nm),
                "planes_nm": list(self.planes_nm),
                "grid_worst_plane_z_nm": grid_plane,
                "grid_worst_relative_error": grid_error,
                "mesh_worst_plane_z_nm": mesh_plane,
                "mesh_worst_relative_error": mesh_error,
                "tolerance": CONSERVATION_TOL,
            },
            "interpolation": "deposited",
        }


def deposit_conservation(
    atoms: SourceAtoms,
    grid: RadialGrid,
    density_C_m3: Expression,
    mesh: Mesh,
    measures: Measures,
    *,
    planes_nm: Sequence[float] | None = None,
    smoothing_nm: float | None = None,
) -> DepositConservation:
    """Measure the conservation check for a deposited charge, without gating it."""
    import ngsolve as ngs
    import numpy as np
    from scipy.special import erfc

    smoothing = PLANE_SMOOTHING_NM if smoothing_nm is None else smoothing_nm
    planes = tuple(planes_nm) if planes_nm is not None else atoms.planes_nm()

    def mesh_charge(integrand: Expression, *, extra: int = 0, what: str) -> float:
        return (
            2.0
            * math.pi
            * 1e-27
            * measures.integrate(integrand, mesh, extra_order=extra, what=what)
        )

    mesh_cumulative = tuple(
        mesh_charge(
            density_C_m3 * 0.5 * (1.0 - ngs.erf((ngs.y - plane) / smoothing)),
            what=f"the deposited charge below z = {plane:g} nm",
        )
        for plane in planes
    )
    return DepositConservation(
        q_net_C=atoms.q_net_e() * ELEMENTARY_CHARGE,
        q_grid_C=grid.planar_integral(),
        q_mesh_C=mesh_charge(density_C_m3, what="the deposited fixed charge"),
        q_mesh_refined_C=mesh_charge(
            density_C_m3,
            extra=measures.bonus_order() + QUADRATURE_REFINEMENT,
            what="the deposited fixed charge, refined",
        ),
        guard_deficit_C=grid.integral(
            weights={"r": grid.truncated_weights("r", DEFAULT_AXIS_CUTOFF_NM)}
        ),
        ring=grid.boundary_ring_maximum(),
        interior_maximum=grid.interior_maximum(),
        planes_nm=planes,
        smoothing_nm=smoothing,
        source_cumulative_C=tuple(
            value * ELEMENTARY_CHARGE
            for value in atoms.cumulative_e(planes, smoothing_nm=smoothing)
        ),
        grid_cumulative_C=tuple(
            grid.integral(z_weight=0.5 * erfc((np.asarray(grid.z_nm) - plane) / smoothing))
            for plane in planes
        ),
        mesh_cumulative_C=mesh_cumulative,
    )


def check_deposit_conservation(report: DepositConservation) -> DepositConservation:
    """Gate a deposit's conservation report, aborting on the first failure."""
    if not report.reference_C > NEUTRAL_Q_NET_E * ELEMENTARY_CHARGE:
        raise ChargeFieldError(
            gate="the protonation artefact carries no net charge",
            quantity=f"|Q_net| is {report.reference_C / ELEMENTARY_CHARGE:.3g} e, a "
            f"net-neutral structure to within {NEUTRAL_Q_NET_E:g} e. Every leg of this check is "
            "relative to it, so no tolerance means anything.",
            criterion="net charge",
            numbers={
                "q_net_e": report.reference_C / ELEMENTARY_CHARGE,
                "limit_e": NEUTRAL_Q_NET_E,
            },
            rule=("QR-03",),
        )
    if not report.ring_ratio <= RING_TOL:
        raise ChargeFieldError(
            gate="the export lattice is truncated",
            quantity=f"Its boundary ring reaches {report.ring_ratio:.3g} of its interior maximum, "
            f"against {RING_TOL:g}. The lattice must extend 6 w beyond every atom.",
            location=f"(r, z) = ({report.ring.r_nm:.4g}, {report.ring.z_nm:.4g}) nm",
            criterion="lattice extent",
            numbers={
                "ratio": report.ring_ratio,
                "tolerance": RING_TOL,
                "widths": 6.0,
                "r_nm": report.ring.r_nm,
                "z_nm": report.ring.z_nm,
            },
            rule=("PHY-16",),
        )
    if not report.quadrature_error <= QUADRATURE_TOL:
        raise ChargeFieldError(
            gate="the deposited field's integral depends on the quadrature order",
            quantity=f"It moves by {report.quadrature_error:.3g} of Q_net between the solve's "
            f"order and three orders above it, against {QUADRATURE_TOL:g}.",
            criterion="quadrature",
            numbers={
                "error": report.quadrature_error,
                "orders": 3.0,
                "tolerance": QUADRATURE_TOL,
            },
        )
    if not abs(report.producer_error) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            gate="the export lattice does not carry Q_net (producer leg)",
            quantity=f"It integrates to {report.q_grid_C / ELEMENTARY_CHARGE:.9g} e against Q_net "
            f"{report.q_net_C / ELEMENTARY_CHARGE:.9g} e, a relative error of "
            f"{report.producer_error:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "kernel's: its per-atom renormalisation and its patches.",
            criterion="producer leg",
            numbers={
                "q_grid_e": report.q_grid_C / ELEMENTARY_CHARGE,
                "q_net_e": report.q_net_C / ELEMENTARY_CHARGE,
                "error": report.producer_error,
                "tolerance": CONSERVATION_TOL,
            },
            rule=("QR-03",),
        )
    if not abs(report.consumer_error) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            gate="the deposited charge is not conserved on the deployed mesh (consumer leg)",
            quantity=f"The mesh carries {report.q_mesh_C / ELEMENTARY_CHARGE:.9g} e against the "
            f"lattice's {report.q_grid_C / ELEMENTARY_CHARGE:.9g} e, a relative error of "
            f"{report.consumer_error:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "projection's: its r weight and the mesh's coverage of the lattice.",
            criterion="consumer leg",
            numbers={
                "q_mesh_e": report.q_mesh_C / ELEMENTARY_CHARGE,
                "q_grid_e": report.q_grid_C / ELEMENTARY_CHARGE,
                "error": report.consumer_error,
                "tolerance": CONSERVATION_TOL,
            },
            rule=("QR-03",),
        )
    for side, what, named in (
        ("grid", "the export lattice", "lattice"),
        ("mesh", "the deployed field", "mesh"),
    ):
        plane, error = report.worst_plane(side)
        if not error <= CONSERVATION_TOL:
            raise ChargeFieldError(
                gate=(
                    f"the cumulative charge of {what} disagrees with the source atoms at a z plane"
                ),
                quantity=f"{what[:1].upper()}{what[1:]} carries {error:.3g} of |Q_net| more or "
                "less than the atoms below this plane, under 1/2 erfc((z - p)/"
                f"{report.smoothing_nm:g} nm), against {CONSERVATION_TOL:g}. A globally conserved "
                "charge can hide a compensating Jacobian error, and this check finds it.",
                location=f"z = {plane:.4g} nm",
                criterion=f"cumulative charge ({named})",
                numbers={
                    "error": error,
                    "smoothing_nm": report.smoothing_nm,
                    "tolerance": CONSERVATION_TOL,
                    "z_nm": plane,
                },
                rule=("PHY-19",),
            )
    return report


def check_conservation(report: ConservationReport) -> ConservationReport:
    """Gate a conservation report, aborting on the first failure; return the report."""
    if report.reference_C == 0.0:
        raise ChargeFieldError(
            gate="the supplied field carries no reference charge",
            quantity="Every leg of this check is a relative error, and its reference "
            f"({'the declared q_net_e' if report.q_net_C is not None else 'the grid integral'}) "
            "is zero, so no tolerance means anything. A field with no net charge cannot be "
            "gated against the relative budget. Omit q_net_e if the producer declared "
            "it wrongly, or supply a field that carries charge.",
            rule=("QR-03",),
        )
    if not report.ring_ratio <= RING_TOL:
        raise ChargeFieldError(
            gate="the supplied grid is truncated",
            quantity=f"Its boundary ring reaches {report.ring.value:.6g} against an interior "
            f"maximum of {report.interior_maximum:.6g}, a ratio of {report.ring_ratio:.3g} "
            f"against the {RING_TOL:g} this gate allows. The interpolant is zero outside the "
            "grid box, so this charge is discarded in silence. Extend the grid at least 4 "
            "sigma beyond the structure.",
            location=f"(r, z) = ({report.ring.r_nm:.4g}, {report.ring.z_nm:.4g}) nm",
            rule=("PHY-16",),
        )
    if not report.quadrature_error <= QUADRATURE_TOL:
        raise ChargeFieldError(
            gate="the deployed mesh under-resolves the supplied field",
            quantity=f"The charge integral moves by {report.quadrature_error:.3g} of the "
            "reference charge between the assembly order and three orders above it, against "
            f"the {QUADRATURE_TOL:g} this gate allows. The conservation check below it then "
            "measures the quadrature on this mesh, and its number cannot be defended.",
        )
    producer = report.producer_error
    declared_C = report.q_net_C
    if producer is not None and declared_C is not None and not abs(producer) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            rule=("QR-03",),
            gate="the supplied field does not carry the charge it declares (producer leg)",
            quantity=f"Its grid integrates to {report.q_grid_C / ELEMENTARY_CHARGE:.6g} e against "
            f"a declared q_net_e of {declared_C / ELEMENTARY_CHARGE:.6g}"
            f", a relative error of {producer:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "producer's: smearing, projection and the annular volumes."
            + (
                ""
                if report.charge_key is None
                else f" The form states its charge as {report.charge_key}. q_net_e is the "
                "field's integral over r >= 0, planar for an areal density and 2 pi r-weighted "
                "for a volume density. An areal ring on the axis carries half its charge. Set "
                "q_net_e to that integral, or omit it."
            ),
        )
    if not abs(report.consumer_error) <= CONSERVATION_TOL:
        raise ChargeFieldError(
            rule=("QR-03",),
            gate="the assembled charge is not conserved on the deployed mesh (consumer leg)",
            quantity=f"The mesh carries {report.q_mesh_C / ELEMENTARY_CHARGE:.6g} e against the "
            f"grid's {report.q_grid_C / ELEMENTARY_CHARGE:.6g} e, a relative error of "
            f"{report.consumer_error:.3g} against {CONSERVATION_TOL:g}. This leg is the "
            "consumer's: interpolation, quadrature, the mesh's coverage of the grid and the axis "
            f"guard, which deletes {report.guard_deficit_C / ELEMENTARY_CHARGE:.3g} e.",
        )
    plane, plane_error = report.worst_plane
    if not plane_error <= CONSERVATION_TOL:
        raise ChargeFieldError(
            gate="the cumulative charge disagrees with the source grid at a z plane",
            quantity=f"The mesh carries {plane_error:.3g} of the reference charge more or less "
            f"than the grid below this plane, against {CONSERVATION_TOL:g}. A globally satisfied "
            "check can hide compensating local errors, and this one finds them.",
            location=f"z = {plane:.4g} nm",
            rule=("PHY-19",),
        )
    return report
