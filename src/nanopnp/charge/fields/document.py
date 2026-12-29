"""The document of a supplied field, and the registry of the analytic forms."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import EXIT_GATE, NanopnpError, RuledValueError, numbered
from nanopnp.core.registry import Registry

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Callable

    import numpy as np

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

REFUSED_QUANTITIES: dict[str, str] = dict.fromkeys(
    ("relative_permittivity", "permittivity", "eps_r", "epsilon_r", "dielectric"),
    (
        # §4.4
        "an absolute relative-permittivity field cannot carry the permittivity's dependence on "
        "concentration: "
        "eps_w = eps_r,f0 * eps_r,f^c(<c>) and <c> is solved for, so a static field would silently "
        "disable the permittivity correction while the run continued to report ePNP-NS. Supply a "
        "solid fraction chi in [0, 1] instead and the solver blends "
        "eps_r = chi * eps_p + (1 - chi) * eps_r,f(<c>)"
    ),
)
"""Quantities refused with their own diagnostic rather than as unknown names.

An absolute ``eps_r`` field is the mistake §4.4's NOTE exists to prevent, and
"not one of the three accepted names" would be a true diagnostic that teaches a
reader nothing about why.
"""

REFUSED_RULE: tuple[str, ...] = ("PHY-11", "PHY-12", "PHY-20")
"""The clauses the refusal of a quantity in ``REFUSED_QUANTITIES`` enforces."""

DEFAULT_AXIS_CUTOFF_NM = 0.01
"""PHY-18's axis guard: ``r < 0.01 nm -> 0``, as the reference model applies it."""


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
