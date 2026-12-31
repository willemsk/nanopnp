"""The outputs registry: what a run can report, and what each quantity needs of a model (MOD-09)."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Literal, TypeAlias, get_args

from nanopnp.core.errors import EXIT_CASE, ComputedValueError, InvalidValueError, NanopnpError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.registry import Registry
from nanopnp.geometry.analyte import ANALYTE_BOUNDARY, ANALYTE_DOMAIN
from nanopnp.mesh.adapter import MeshData
from nanopnp.post import forces as force_post
from nanopnp.post import pore as pore_post
from nanopnp.post import reversal as reversal_post

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import GridFunction
    from nanopnp.numerics.measures import Measures
    from nanopnp.physics.interface import ModelDeclaration, ModelSolution
    from nanopnp.post.qoi import QuantitiesOfInterest
    from nanopnp.post.reversal import BiasSolver

__all__ = [
    "ALWAYS_KEYS",
    "EXTENSION_INNER",
    "EXTENSION_OUTER",
    "OUTPUTS",
    "Extraction",
    "Need",
    "Output",
    "SelectionError",
    "check_selection",
    "extension_shell",
    "output",
    "provided",
    "record_keys",
]

EXTENSION_INNER = 1.2

EXTENSION_OUTER = 3.0

Need: TypeAlias = Literal["transport", "flow"]

Extractor: TypeAlias = Callable[["Extraction"], Mapping[str, Canonicalisable]]

KeyParameters: TypeAlias = Callable[
    [MeshData, Mapping[str, Canonicalisable]], Mapping[str, Canonicalisable]
]


class SelectionError(NanopnpError):
    """A word in ``outputs:`` that this run cannot produce."""

    exit_code = EXIT_CASE


@dataclass(frozen=True)
class Extraction:
    """What stage 11 hands each output: the solution and the one shared extraction result.

    Parameters
    ----------
    indicator
        The current's indicator over ``band_nm``.
    solve_at
        The run's last rung, to solve again at another bias; given only where ``outputs`` names
        a word that needs it.
    equal_reservoirs
        Whether the two reservoirs hold the same salt. Where they do not, water and ions move at
        no bias, and a ratio to the bias is undefined.
    """

    solution: ModelSolution
    measures: Measures
    data: MeshData
    bias_V: float
    band_nm: tuple[float, float]
    quantities: QuantitiesOfInterest
    parameters: Mapping[str, Canonicalisable]
    indicator: GridFunction | None = None
    solve_at: BiasSolver | None = None
    equal_reservoirs: bool = True


ALWAYS_KEYS = frozenset(
    {
        "bias_V",
        "clamp_activations",
        "indicator_band_nm",
        "route_agreement",
        "routes_checked",
        "stabilisation_currents_A",
        "two_pi_included",
    }
)
"""The keys stage 11 writes in every run's record, whatever ``outputs`` selects."""


@dataclass(frozen=True)
class Output:
    """One selectable quantity, what it needs of a model and the record keys it writes."""

    name: str
    needs: frozenset[Need]
    extract: Extractor | None = None
    parameters: KeyParameters | None = None
    export: bool = False
    refusal: str | None = None
    keys: frozenset[str] = frozenset()


def _admit(name: str, entry: Output) -> None:
    unknown = sorted(set(entry.needs) - set(get_args(Need)))
    if unknown:
        # A misspelt need would be met by no model, and the output would never be offered.
        raise InvalidValueError(
            f"The output {name!r} needs {', '.join(unknown)}, which a model never declares. "
            f"The needs are {', '.join(get_args(Need))}."
        )
    if entry.extract is not None and "transport" not in entry.needs:
        # Stage 11 returns before any extractor runs for a model with no transport.
        raise InvalidValueError(
            f"The output {name!r} extracts a quantity but does not need 'transport'. A model "
            "with no transport then offers it and leaves it out of the summary."
        )
    if entry.extract is not None and not entry.keys:
        # Resolution reserves an output's keys from physics.names, so it must know them first.
        raise InvalidValueError(
            f"The output {name!r} extracts a quantity but states no keys. Give the record keys "
            "that its extractor writes."
        )
    taken = sorted(entry.keys & ALWAYS_KEYS)
    if taken:
        raise InvalidValueError(
            f"The output {name!r} states {', '.join(taken)}, which stage 11 writes for every run."
        )


OUTPUTS: Registry[Output] = Registry("output", door="output", case_paths=("outputs",), admit=_admit)
"""The outputs a case selects in ``outputs`` (FR-23)."""


def output(name: str) -> Output:
    """Return the output registered as ``name``; refuse an unknown name."""
    return OUTPUTS.get(name)


def check_selection(words: Iterable[str]) -> None:
    """Refuse a word of ``outputs`` that one run cannot give, as only a sweep does.

    Raises
    ------
    SelectionError
        For the first such word, in the words that its output states.
    """
    for word in words:
        refusal = output(word).refusal
        if refusal is not None:
            raise SelectionError(refusal)


def record_keys(words: Iterable[str]) -> frozenset[str]:
    """Return the record keys a run selecting ``words`` in ``outputs`` can write."""
    keys = set(ALWAYS_KEYS)
    for word in words:
        keys |= OUTPUTS.get(word).keys
    return frozenset(keys)


def provided(declaration: ModelDeclaration, *, flow: bool = True) -> tuple[str, ...]:
    """Return the outputs a model declaration offers: those whose needs it meets.

    ``flow`` is the case's ``physics.flow``; where it is False, none that needs the flow is offered.
    """
    offered: set[str] = set()
    if declaration.transport:
        offered.add("transport")
    if flow and True in declaration.switches["flow"]:
        offered.add("flow")
    return tuple(sorted(name for name, found in OUTPUTS.items() if found.needs <= offered))


def extension_shell(data: MeshData, *, material: str = ANALYTE_DOMAIN) -> tuple[float, float]:
    """Return the extension shell in nm, scaled to the body; SelectionError if absent."""
    import numpy as np

    if material not in data.materials:
        known = ", ".join(data.materials) or "none"
        raise SelectionError(
            "The list outputs: asks for analyte_force, which requires the mesh to carry an "
            f"{material!r} material. This mesh has {known}. The force is a force *on a body*. "
            "There is none in this domain to take it on.",
            rule=("NUM-28",),
        )
    index = data.materials.index(material)
    selected = data.triangles[data.triangle_material == index]
    points = data.vertices[np.unique(selected)]
    radial = float(points[:, 0].max())
    axial = 0.5 * float(points[:, 1].max() - points[:, 1].min())
    semi_axis = max(radial, axial)
    return (EXTENSION_INNER * semi_axis, EXTENSION_OUTER * semi_axis)


def _shell(data: MeshData, options: Mapping[str, Canonicalisable]) -> tuple[float, float]:
    supplied = options.get("extension_shell_nm")
    if supplied is None:
        return extension_shell(data)
    inner, outer = supplied
    return (float(inner), float(outer))


def _picking(keys: frozenset[str]) -> Extractor:
    def pick(extraction: Extraction) -> Mapping[str, Canonicalisable]:
        record = extraction.quantities.summary()
        return {key: value for key, value in record.items() if key in keys}

    return pick


def _force_parameters(
    data: MeshData, options: Mapping[str, Canonicalisable]
) -> Mapping[str, Canonicalisable]:
    return {"extension_shell_nm": list(_shell(data, options))}


def _force(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    shell = extraction.parameters["extension_shell_nm"]
    inner, outer = shell
    extension = force_post.axial_extension(
        extraction.solution.space.mesh,
        inner_nm=inner,
        outer_nm=outer,
        order=extraction.measures.element_order,
    )
    record: dict[str, Canonicalisable] = force_post.extract(
        extraction.solution,
        extraction.measures,
        extension,
        boundary=ANALYTE_BOUNDARY,
        data=extraction.data,
    ).summary()
    return {"analyte_force": record, "extension_shell_nm": shell}


def _layer_parameters(
    data: MeshData, _: Mapping[str, Canonicalisable]
) -> Mapping[str, Canonicalisable]:
    pore_post.check_wall(data)
    return {"pore_layer_depth_nm": pore_post.WALL_LAYER_NM}


def _section_parameters(
    data: MeshData, _: Mapping[str, Canonicalisable]
) -> Mapping[str, Canonicalisable]:
    pore_post.check_wall(data)
    return {"pore_section_heights": pore_post.SECTION_HEIGHTS}


def _pore_averages(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    quadrature = pore_post.pore_quadrature(extraction.data)
    means = pore_post.pore_averages(extraction.solution, quadrature).concentrations_M
    return {
        "pore_concentrations_M": dict(means),
        "pore_volume_nm3": quadrature.volume_nm3,
        "pore_wall_layer_nm3": quadrature.layer_nm3,
    }


def _pore_charge(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    found = pore_post.pore_averages(extraction.solution, pore_post.pore_quadrature(extraction.data))
    return {
        "pore_charge_e": found.charge_e,
        "pore_wall_charge_e": found.wall_charge_e,
        "pore_bulk_charge_e": found.bulk_charge_e,
    }


def _pore_potential(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    profile = pore_post.radial_potential(extraction.solution, extraction.data)
    found = pore_post.peaks(profile)
    largest = max(found, key=lambda peak: abs(peak.potential_V), default=None)
    return {
        "pore_potential_profile": {
            "z_nm": profile.z_nm.tolist(),
            "potential_V": profile.potential_V.tolist(),
        },
        "pore_potential_peaks": [asdict(peak) for peak in found],
        "pore_potential_peak_V": None if largest is None else largest.potential_V,
        "pore_potential_peak_z_nm": None if largest is None else largest.z_nm,
    }


def _water_conductance(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    flow = extraction.quantities.eof_m3_s
    if flow is None:
        raise ComputedValueError(
            "The run solved for no flow, so there is no water flow to divide by the bias.",
            rule=("FR-61",),
        )
    if not extraction.equal_reservoirs:
        # The ratio diverges near zero bias, as the ions' chord conductance does.
        return {"water_conductance_m3_Vs": None}
    return {"water_conductance_m3_Vs": pore_post.water_conductance(flow, extraction.bias_V)}


_CURRENT_KEYS = frozenset({"current_A", "currents_A", "conductance_S"})
_TRANSPORT_KEYS = frozenset({"transport_number", "currents_A"})
_EOF_KEYS = frozenset({"eof_m3_s"})

OUTPUTS.register(
    "current",
    Output(
        name="current",
        needs=frozenset({"transport"}),
        extract=_picking(_CURRENT_KEYS),
        keys=_CURRENT_KEYS,
    ),
)
OUTPUTS.register(
    "transport_numbers",
    Output(
        name="transport_numbers",
        needs=frozenset({"transport"}),
        extract=_picking(_TRANSPORT_KEYS),
        keys=_TRANSPORT_KEYS,
    ),
)
OUTPUTS.register(
    "eof_rate",
    Output(
        name="eof_rate",
        needs=frozenset({"transport", "flow"}),
        extract=_picking(_EOF_KEYS),
        keys=_EOF_KEYS,
    ),
)
OUTPUTS.register(
    "rectification",
    Output(
        name="rectification",
        needs=frozenset({"transport"}),
        # FR-24
        refusal="The list outputs: asks for rectification, the two-point ratio I(+V)/I(-V). This "
        "run has one operating point. The second bias can only come from a sweep. An "
        "invented one reports a ratio that the run did not measure.",
    ),
)
OUTPUTS.register(
    "analyte_force",
    Output(
        name="analyte_force",
        needs=frozenset({"transport", "flow"}),
        extract=_force,
        parameters=_force_parameters,
        keys=frozenset({"analyte_force", "extension_shell_nm"}),
    ),
)
OUTPUTS.register(
    "reversal_potential",
    Output(
        name="reversal_potential",
        needs=frozenset({"transport"}),
        extract=reversal_post.reversal_potential,
        keys=frozenset({"reversal_potential_V", "electrode_offset_V", "reversal_search"}),
    ),
)
OUTPUTS.register(
    "reversal_crossing",
    Output(
        name="reversal_crossing",
        needs=frozenset({"transport"}),
        # FR-24
        refusal="The list outputs: asks for reversal_crossing. It is the bias at which the "
        "current changes sign between two sweep members that differ only in bias. This run has "
        "one operating point. Ask a sweep over the bias for it, or ask this run for "
        "reversal_potential, which searches for it.",
    ),
)
OUTPUTS.register(
    "mesh_error",
    Output(
        name="mesh_error",
        needs=frozenset(),
        # FR-46
        refusal="The list outputs: asks for mesh_error, the estimate of each quantity's mesh "
        "error from a ladder of finer meshes. This run has one mesh. Run nanopnp mesh-error on "
        "the case, or ask a sweep over numerics.mesh.size_scale for it.",
    ),
)
OUTPUTS.register(
    "slope_conductance",
    Output(
        name="slope_conductance",
        needs=frozenset({"transport"}),
        extract=reversal_post.slope_conductance,
        keys=frozenset({"slope_conductance_S", "slope_step_V"}),
    ),
)
OUTPUTS.register(
    "pore_averages",
    Output(
        name="pore_averages",
        needs=frozenset({"transport"}),
        extract=_pore_averages,
        parameters=_layer_parameters,
        keys=frozenset({"pore_concentrations_M", "pore_volume_nm3", "pore_wall_layer_nm3"}),
    ),
)
OUTPUTS.register(
    "pore_charge",
    Output(
        name="pore_charge",
        needs=frozenset({"transport"}),
        extract=_pore_charge,
        parameters=_layer_parameters,
        keys=frozenset({"pore_charge_e", "pore_wall_charge_e", "pore_bulk_charge_e"}),
    ),
)
OUTPUTS.register(
    "pore_potential",
    Output(
        name="pore_potential",
        needs=frozenset({"transport"}),
        extract=_pore_potential,
        parameters=_section_parameters,
        keys=frozenset(
            {
                "pore_potential_profile",
                "pore_potential_peaks",
                "pore_potential_peak_V",
                "pore_potential_peak_z_nm",
            }
        ),
    ),
)
OUTPUTS.register(
    "water_conductance",
    Output(
        name="water_conductance",
        needs=frozenset({"transport", "flow"}),
        extract=_water_conductance,
        keys=frozenset({"water_conductance_m3_Vs"}),
    ),
)
OUTPUTS.register("fields", Output(name="fields", needs=frozenset(), export=True))
