"""The sections of a case that say what is solved: electrolyte, boundaries, physics and numerics."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, model_validator

from nanopnp.core import extensions
from nanopnp.core.errors import RuledValueError
from nanopnp.core.paths import names_a_path
from nanopnp.io.case.build import _Strict
from nanopnp.io.expressions import NAME
from nanopnp.io.keying import KEYED_WHEN_SET


class Species(_Strict):
    """One solved ionic species, by the name the parameter file gives it."""

    name: str
    z: int


class CorrectionChoice(_Strict):
    """One property's correction: a registered model and its concentration and wall parts."""

    model: str = "none"
    concentration: bool = True
    wall: bool = True


class Steric(_Strict):
    """The size-modified flux and the diameters it is built on."""

    model: str = "none"
    a_ion_nm: float | None = None
    a_water_nm: float | None = None


class Corrections(_Strict):
    """The nine independently switchable corrections."""

    diffusivity: CorrectionChoice = Field(default_factory=CorrectionChoice)
    mobility: CorrectionChoice = Field(default_factory=CorrectionChoice)
    viscosity: CorrectionChoice = Field(default_factory=CorrectionChoice)
    permittivity: CorrectionChoice = Field(default_factory=CorrectionChoice)
    density: CorrectionChoice = Field(default_factory=CorrectionChoice)
    steric: Steric = Field(default_factory=Steric)


class Electrolyte(_Strict):
    """Stage 8: the electrolyte, its reference parameter file and its corrections."""

    species: list[Species]
    concentration_M: float
    # FR-48.
    trans_concentration_M: Annotated[float | None, KEYED_WHEN_SET] = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The trans reservoir's bulk concentration, in mol/L; none holds both reservoirs at "
            "concentration_M, which stays cis's."
        ),
    )
    temperature_K: float = 298.15
    parameters: str = "willems2020_nacl"
    driver: Literal["average", "ionic_strength"] = "average"
    corrections: Corrections = Field(default_factory=Corrections)


class Wall(_Strict):
    """The conditions applied on the pore and membrane walls."""

    ion_flux: Literal["no_flux", "prescribed"] = "no_flux"
    slip: Literal["no_slip", "navier", "free"] = "no_slip"


class BoundaryConditions(_Strict):
    """The applied bias, the grounded electrode and the wall conditions."""

    bias_V: float
    ground: Literal["cis", "trans"] = "cis"
    walls: Wall = Field(default_factory=Wall)
    wall_charge_C_m2: Annotated[float, KEYED_WHEN_SET] = Field(
        default=0.0,
        allow_inf_nan=False,
        description=(
            "The uniform surface charge density of an idealised pore's wall, in C/m^2; read "
            "only beside geometry.pore."
        ),
    )


def _names_are_names(names: dict[str, str]) -> dict[str, str]:
    # On the type, not the block: a model file's leaf is checked by its type alone.
    for key, value in names.items():
        for word in (key, value):
            if NAME.match(word) is None:
                raise ValueError(
                    f"names: {word!r} is no name. A name is a letter, then letters, digits "
                    "or underscores."
                )
    owners: dict[str, str] = {}
    for key, value in names.items():
        if value in owners:
            raise ValueError(
                f"names: {owners[value]!r} and {key!r} are both named {value!r}. Give each "
                "field a name of its own."
            )
        owners[value] = key
    return names


def _terms_named_once(terms: list[str] | None) -> list[str] | None:
    if terms is None:
        return None
    if not terms:
        raise RuledValueError(
            "physics.terms names no term. Name the model's terms, or remove the key.",
            case_paths=("physics.terms",),
            rule=("§5.3.1",),
        )
    repeated = [name for name in dict.fromkeys(terms) if terms.count(name) > 1]
    if repeated:
        raise RuledValueError(
            f"physics.terms names {', '.join(repeated)} more than once. Name each term once.",
            case_paths=("physics.terms",),
            rule=("§5.3.1",),
        )
    return terms


class Physics(_Strict):
    """The named physics model and its switches."""

    model: str = "epnp-ns"
    terms: Annotated[list[str] | None, KEYED_WHEN_SET, AfterValidator(_terms_named_once)] = Field(
        default=None,
        description=(
            "The model's terms, by the names the Equations screen shows: those of physics.model "
            "that the case keeps, and any single term that an installed package registers. None "
            "takes every term of physics.model. A list that names other terms than the model's "
            "own takes numerics.continuation: none."
        ),
    )
    flow: bool = True
    migration: Annotated[bool, KEYED_WHEN_SET] = Field(
        default=True,
        description=(
            "Keep the drift of each ion in the electric field in its flux: on by default and a "
            "deviation when off. The electrostatic models take it on alone, and the "
            "continuation ladder refuses it off."
        ),
    )
    variable_density: bool = True
    inertia: bool = True
    # PHY-07's density continuity.
    density_continuity: Annotated[bool | None, KEYED_WHEN_SET] = Field(
        default=None,
        description=(
            "Add the flow's density continuity, u . grad(rho), to its continuity row, so "
            "that it reads div(rho u) = 0. None takes the default of the case, and a value that "
            "differs from it is a deviation. It requires physics.flow and "
            "physics.variable_density."
        ),
    )
    dielectric_gradient_forces: bool = False
    solid_permittivities: dict[str, Annotated[float, Field(gt=0.0, allow_inf_nan=False)]] = Field(
        default_factory=dict
    )
    names: Annotated[dict[str, str], AfterValidator(_names_are_names)] = Field(
        default_factory=dict,
        description=(
            "The model's names of its solved fields, from the library's name (phi, u, c_Na) to "
            "the model's; a formula reads each field by it, and no stage key reads it"
        ),
    )


class Elements(_Strict):
    """Element orders per field; an equal-order pair needs a stabilising flow mode."""

    phi: str | None = Field(
        default=None,
        description=(
            "The potential's element order, which must be the concentrations'; none takes P2, or "
            "P3 in a case that would solve for the logarithms of the ions but for a setting that "
            "refuses them."
        ),
    )
    c: str | None = Field(
        default=None,
        description=(
            "The concentrations' element order, which must be the potential's; none takes the "
            "order that an unset potential takes."
        ),
    )
    u: str = "P2"
    p: str = "P1"


# Section 5.2.2's table gives each default size.
class MeshSizes(_Strict):
    """The element sizes besides the global and the wall's, in nm; none takes the default."""

    protein_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description="The pore domain's element size, in nm; none takes the default, 0.1.",
    )
    electrolyte_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description="The reservoir domain's element size, in nm; none takes the default, 2.8.",
    )
    arc_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The element size on the reservoir's outer boundary, in nm; none takes the "
            "default, 5 nm."
        ),
    )
    axis_in_pore_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The element size on the axis inside the pore, in nm; none takes the default, 0.075 nm."
        ),
    )


class Mesh(_Strict):
    """Stage 6: the mesher and its size field."""

    # Section 5.5.
    backend: str = Field(
        default="netgen",
        description="The mesher backend, checked against the mesher registry.",
    )
    wall_h_nm: float | Literal["auto"] = "auto"
    wall_for_concentration_M: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The concentration, in mol/L, at whose Debye length `wall_h_nm: auto` is sized; "
            "none sizes it at the case's own."
        ),
    )
    # Section 5.2.2's table gives the default.
    maxh_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The global element size of a generated mesh, in nm; none takes the default, 10 nm."
        ),
    )
    sizes: Annotated[MeshSizes, KEYED_WHEN_SET] = Field(default_factory=MeshSizes)
    size_scale: float = Field(default=1.0, gt=0.0, allow_inf_nan=False)
    boundary_layer: bool = False


class Nonlinear(_Strict):
    """The damped-Newton policy; the defaults are the reference settings."""

    strategy: Literal["newton", "hybrid"] = "newton"
    damping: Literal["residual", "backtracking"] = "residual"
    max_iter: int = Field(default=100, ge=1)
    rtol: float = Field(default=1.0e-6, gt=0.0, lt=1.0, allow_inf_nan=False)


class Linear(_Strict):
    """The direct linear solver."""

    # Section 5.5.
    solver: str = Field(
        default="umfpack",
        description="Direct linear solver, checked against the solver registry.",
    )


class WallDistance(_Strict):
    """The wall-distance field: its source boundaries, as a regular expression, and its cap."""

    sources: str = "wall"
    max_distance_nm: float = 3.0


class Numerics(_Strict):
    """Discretisation, meshing, continuation, stabilisation and the solvers."""

    elements: Elements = Field(default_factory=Elements)
    mesh: Mesh = Field(default_factory=Mesh)
    nonlinear: Nonlinear = Field(default_factory=Nonlinear)
    continuation: Literal["default_ladder", "none"] = "default_ladder"
    # Section 5.5.
    stabilisation: str = Field(
        default="none",
        description="Residual stabilisation mode, checked against the stabilisation registry.",
    )
    wall_distance: WallDistance = Field(default_factory=WallDistance)
    linear: Linear = Field(default_factory=Linear)
    # NUM-02.
    log_variables: Annotated[bool | None, KEYED_WHEN_SET] = Field(
        default=None,
        description=(
            "Solve for w_i = ln(c~_i) in place of each concentration. None takes the default of "
            "the case, and a value that differs from it is a deviation. It excludes "
            "physics.dielectric_gradient_forces."
        ),
    )


def _installed(name: str, installed: Sequence[str]) -> bool:
    # A name ending in .yaml is a path; resolution finds the file against the case's directory.
    return names_a_path(name) or name in installed


def _extension_correction(name: str) -> bool:
    extensions.load()
    return extensions.used("correction_model", name) is not None


def _extension_corrections() -> list[str]:
    return sorted(
        each.name for each in extensions.registrations() if each.kind == "correction_model"
    )


class Models(_Strict):
    """The molecular, continuum and physics model files a study names; at least one."""

    molecular: Path | None = Field(
        default=None,
        description=(
            "A molecular-model file (schema nanopnp/molecular-model/v0.6): the structure, the "
            "protonation and the charge edits, read beside the file that names it"
        ),
    )
    continuum: Path | None = Field(
        default=None,
        description=(
            "A continuum-model file (schema nanopnp/continuum-model/v0.6): the geometry, the "
            "region's exclusion offset and the mesh, read beside the file that names it"
        ),
    )
    physics: Path | None = Field(
        default=None,
        description=(
            "A physics-model file (schema nanopnp/physics-model/v0.10): the equations and their "
            "switches, the electrolyte, the boundary conditions, the element orders, the "
            "stabilisation and the wall distance, read beside the file that names it"
        ),
    )

    @model_validator(mode="after")
    def _names_one(self) -> Models:
        if self.molecular is None and self.continuum is None and self.physics is None:
            raise ValueError(
                "The models: block names no model file. Name at least one of a molecular:, a "
                "continuum: and a physics: file."
            )
        return self
