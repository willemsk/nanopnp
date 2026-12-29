"""A build a check stopped, in the workbench's words: structure, outline, region, mesh, charge."""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal
    from nanopnp.gui.web.look import Look

__all__ = ["CHECKS", "Said", "said"]

CENTRE = "geometry.membrane.centre_z_nm"
THICKNESS = "geometry.membrane.thickness_nm"
RESERVOIR = "geometry.reservoir.radius_nm"
OFFSET = "charge.exclusion_offset_nm"
GLOBAL = "numerics.mesh.maxh_nm"
SCALE = "numerics.mesh.size_scale"
STRUCTURE_FILE = "structure.source.path"
CHAINS = "structure.source.chains"
POINT_GROUP = "structure.symmetry.point_group"
AXIS = "structure.symmetry.axis"
ISOLEVEL = "geometry.contour.isolevel"
SIMPLIFY = "geometry.contour.simplify_tol_nm"
LATTICE = "charge.smearing.grid_spacing_nm"

AGAIN = "If it fails again, report it with the full message below."
OFFSET_REMEDY = "Try another ion-exclusion offset, or 0 for no shell."
REPORT = (
    "A check of the method itself failed, not of a value you typed. Report it with the full "
    "message below."
)
FRAMES = (
    "No value of this form causes it. Build the density and the outline again over this "
    "molecular model, so that the structure and the region are in one frame, then build again."
)


@dataclass(frozen=True)
class Said:
    """A stopped build as the workbench says it: a title, what is wrong and what to change.

    Parameters
    ----------
    field
        The case path of the value to change, which the note links to; None where no value
        is the cause.
    """

    title: str
    lines: tuple[str, ...]
    field: str | None = None


_GIVEN = frozenset(
    {
        "bound",
        "bound_nm",
        "budget_nm",
        "closing_nm",
        "factor",
        "h_c_nm",
        "isolevel",
        "limit_deg",
        "limit_e",
        "limit_nm",
        "minimum",
        "needed_nm",
        "nominal_deg",
        "offset_nm",
        "radius_nm",
        "spacing_nm",
        "target_nm",
        "tolerance",
        "tolerance_nm",
    }
)
"""The numbers of a check that nothing measured: a value the user typed, a limit, a spacing."""


class _Facts:
    """What a check measured, each number as the workbench shows it."""

    def __init__(self, refusal: Refusal, look: Look, named: dict[str, str]) -> None:
        self.numbers = dict(refusal.numbers)
        self.text = look.text
        self.named = named

    def __getitem__(self, name: str) -> float:
        return self.numbers[name]

    def shown(self, name: str, unit: str) -> str:
        return self.text(self.numbers[name], unit, exact=name in _GIVEN)

    def nm(self, name: str) -> str:
        return self.shown(name, "nm")

    def times(self, name: str) -> str:
        count = round(self.numbers[name])
        return {0: "no times", 1: "once", 2: "twice"}.get(count, f"{count} times")

    def count(self, name: str) -> str:
        return str(round(self.numbers[name]))

    def under(self, name: str) -> str:
        # A quality at or below its floor, rounded down, so that it never reads as above it.
        return f"{math.floor(self.numbers[name] * 1000.0) / 1000.0:.3f}"

    def at(self) -> str:
        return f"(r, z) = ({self.nm('r_nm')}, {self.nm('z_nm')})"

    def deg(self, name: str) -> str:
        return self.shown(name, "°")

    def plain(self, name: str) -> str:
        return self.shown(name, "")

    def e(self, name: str) -> str:
        return self.shown(name, "e")

    def share(self, name: str) -> str:
        return self.text(100.0 * self.numbers[name], "%", exact=name in _GIVEN)

    def area(self, name: str) -> str:
        return self.shown(name, "nm²")

    def has(self, name: str) -> bool:
        return name in self.numbers


Words = Callable[[_Facts], str]


@dataclass(frozen=True)
class _Check:
    title: str | Words
    lines: tuple[Words, ...]
    field: str | Callable[[dict[str, str]], str | None] | None = None
    carries: str = ""
    """A number only this check's case carries, where cases share a criterion."""


def _say(*words: str | Words) -> tuple[Words, ...]:
    return tuple(word if callable(word) else (lambda _, said=word: said) for word in words)


def _planes_needed(facts: _Facts) -> str:
    # A line through the channel needs two planes, whatever fraction the gate asks for.
    return str(max(2, math.ceil(facts["limit"] * facts["planes"] - 1e-9)))


_REGION_ITSELF = _Check(
    "The region was not drawn",
    _say(
        "A check of the drawing itself failed, not of a value you typed.",
        f"Change a value of the region a little and build again. {AGAIN}",
    ),
)
_MESH_ITSELF = _Check(
    "The mesh was not made",
    _say(
        "A check of the mesh itself failed, not of a value you typed.",
        f"Change a size of the mesh a little and build again. {AGAIN}",
    ),
)
_SHELL = _Check(
    "The ion-exclusion shell cannot be drawn",
    _say("At this offset the shell around the protein comes out invalid.", OFFSET_REMEDY),
    OFFSET,
)
_DOMAIN_REMEDY = {
    "membrane": ("Change the membrane's thickness or centre, so that it is one piece.", THICKNESS),
    "electrolyte": ("Make the reservoir radius larger, so that the water is one piece.", RESERVOIR),
    "exclusion": (OFFSET_REMEDY, OFFSET),
}


_DOMAIN_ELSE = (f"Change the region's values. {AGAIN}", None)


def _domain(facts: _Facts) -> str:
    return _DOMAIN_REMEDY.get(facts.named["name"], _DOMAIN_ELSE)[0]


def _domain_field(named: dict[str, str]) -> str | None:
    return _DOMAIN_REMEDY.get(named["name"], _DOMAIN_ELSE)[1]


def _reaching(facts: _Facts) -> str:
    # The reservoir's check runs on the pore's outline and on the shell's ring, an offset its own.
    return "ion-exclusion shell" if "offset_nm" in facts.numbers else "pore"


def _offset_limit(facts: _Facts) -> str:
    room = facts["least_nm"] - facts["h_c_nm"]
    if room <= 0.0:
        return "Set the ion-exclusion offset to 0, for no shell."
    return (
        f"Make the ion-exclusion offset smaller than {facts.text(room, 'nm')}, or 0 for no shell."
    )


def _closed_over(facts: _Facts) -> str:
    spans = round(facts["closed_spans"]) if facts.has("closed_spans") else 1
    first = "" if spans < 2 else f" in {spans} places, the first"
    over = (
        f"{first} from z = {facts.nm('z_low_nm')} to {facts.nm('z_high_nm')}"
        if facts.has("z_low_nm")
        else ""
    )
    return (
        f"At the isolevel of {facts.plain('isolevel')} the density closes over the axis{over}, "
        "so the outline is open there."
    )


def _crossing(facts: _Facts) -> str:
    if facts.has("r_nm"):
        return f"The outline crosses or touches itself at {facts.at()}."
    if facts["vertices"] < 3:
        return f"The outline has {facts.count('vertices')} vertices. It needs at least three."
    return "The outline crosses or touches itself."


def _of_residue(facts: _Facts) -> str:
    return f" of residue {facts.count('resid')}" if facts.has("resid") else ""


def _positive_spacing(facts: _Facts) -> str:
    return f"The lattice spacing is {facts.nm('spacing_nm')}. It must be above 0 and finite."


def _shifted(facts: _Facts) -> str:
    # The atoms took z <- z - shift into the region's frame: a positive shift moved them down.
    shift = facts["shift_nm"]
    way = "down" if shift >= 0.0 else "up"
    return f"The structure was moved {facts.text(abs(shift), 'nm')} {way} along z"


_MADE = "The charge map was not made"


def _not_made(check: Words) -> _Check:
    return _Check(_MADE, _say(check, REPORT))


def _allowed(facts: _Facts) -> str:
    return f"At most {facts.plain('tolerance')} is allowed."


CHECKS: tuple[tuple[str, str, _Check], ...] = (
    # Stage 1, the structure (§5.2's NOTE on stage 1; FR-01, FR-02).
    (
        "SymmetryGateError",
        "azimuthal spacing",
        _Check(
            "The chains are not evenly spaced round the axis",
            _say(
                lambda f: (
                    f"Under C{f.count('n')} the chains stand {f.deg('nominal_deg')} apart. One "
                    f"gap is {f.deg('gap_deg')}, {f.deg('error_deg')} away from it. At most "
                    f"{f.deg('limit_deg')} is allowed."
                ),
                "Choose the chains of one ring of the pore, in their order round the axis, and "
                "build again.",
            ),
            CHAINS,
        ),
    ),
    (
        "SymmetryGateError",
        "rotation angle",
        _Check(
            "The chains do not turn into one another",
            _say(
                lambda f: (
                    f"A turn that puts each chain on the next is {f.deg('angle_deg')}, "
                    f"{f.deg('error_deg')} away from the {f.deg('nominal_deg')} of "
                    f"C{f.count('n')}. At most {f.deg('limit_deg')} is allowed."
                ),
                "Set the point group to the number of chains round the axis, or choose the "
                "chains of one ring, and build again.",
            ),
            POINT_GROUP,
        ),
    ),
    (
        "SymmetryGateError",
        "orientation",
        _Check(
            "The structure is tilted from the z axis",
            _say(
                lambda f: (
                    f"The pore's axis is {f.deg('tilt_deg')} from the file's z axis. At most "
                    f"{f.deg('limit_deg')} is allowed, so that +z names the cis end."
                ),
                "Open Prepare structure, estimate the tilt, save the prepared structure and "
                "build again.",
            ),
            STRUCTURE_FILE,
        ),
    ),
    (
        "SymmetryGateError",
        "axis displacement",
        _Check(
            "The file's z axis is off the pore's axis",
            _say(
                lambda f: (
                    f"Along the protein the file's z axis passes {f.nm('displacement_nm')} from "
                    f"the pore's axis: a tilt of {f.deg('tilt_deg')} and an offset of "
                    f"{f.text(f['offset_nm'], 'nm')}. At most {f.nm('budget_nm')} is allowed."
                ),
                "Set the axis to auto, so that the pore's own axis is used, and build again.",
            ),
            AXIS,
        ),
    ),
    (
        "SymmetryGateError",
        "channel",
        _Check(
            "The atoms enclose no channel",
            _say(
                lambda f: (
                    f"The {f.count('atoms')} atoms chosen lie flat or in a line, so they hold no "
                    "space between them."
                ),
                "Choose all the chains of the pore, and build again.",
            ),
            CHAINS,
        ),
    ),
    (
        "SymmetryGateError",
        "channel coverage",
        _Check(
            "No channel runs the length of the structure",
            _say(
                lambda f: (
                    f"{f.count('planes_open')} of the {f.count('planes')} planes across the axis "
                    f"hold an open channel. At least {_planes_needed(f)} must."
                ),
                "Choose all the chains of the pore, or set the axis to the pore's own, and build "
                "again.",
            ),
            CHAINS,
        ),
    ),
    (
        "SymmetryGateError",
        "channel convergence",
        _Check(
            "The pore's axis was not found",
            _say(
                lambda f: (
                    f"After {f.count('iterations')} tries the line through the channel still "
                    f"turned {f.text(f['turn_rad'], 'rad')} and moved {f.nm('move_nm')}."
                ),
                "A check of the method itself failed, not of a value you typed. Report it with "
                "the full message below.",
            ),
        ),
    ),
    # Stage 4, the outline (§5.2.1; FR-07, FR-08), at a build and at Measure.
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "The outline closes on the axis",
            _say(
                _closed_over,
                "Make the isolevel larger, so that the pore stays open along the axis, and build "
                "again.",
            ),
            ISOLEVEL,
            "closed_spans",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "The outline runs off the map",
            _say(
                lambda f: (
                    f"At the isolevel of {f.plain('isolevel')} the outline leaves the map at "
                    f"{f.at()}. The map spans r up to {f.nm('edge_r_nm')}, and z from "
                    f"{f.nm('edge_low_z_nm')} to {f.nm('edge_high_z_nm')}."
                ),
                "Make the isolevel larger, so that the outline closes inside the map, and build "
                "again.",
            ),
            ISOLEVEL,
            "edge_r_nm",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "Nothing of the map reaches the isolevel",
            _say(
                lambda f: (
                    f"The isolevel is {f.plain('isolevel')}, and the map's largest value is "
                    f"{f.plain('largest')}."
                ),
                lambda f: f"Make the isolevel smaller than {f.plain('largest')}, and build again.",
            ),
            ISOLEVEL,
            "largest",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "Nothing of the map reaches the isolevel",
            _say(
                lambda f: (
                    f"With its gaps and spurs of {f.nm('closing_nm')} smoothed away, nothing of "
                    "the map stays above the isolevel."
                ),
                "Make the isolevel smaller, and build again.",
            ),
            ISOLEVEL,
            "closing_nm",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "The outline is in pieces",
            _say(
                lambda f: (
                    f"Above the isolevel the map forms {f.count('parts')} pieces, not one. The "
                    f"largest covers {f.area('body_area_nm2')}. The next, at {f.at()}, "
                    f"covers {f.area('part_area_nm2')}."
                ),
                "Make the isolevel smaller, so that the pieces join, and build again.",
            ),
            ISOLEVEL,
            "parts",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "The outline comes too close to the axis",
            _say(
                lambda f: (
                    f"At {f.at()} the outline is {f.nm('clearance_nm')} from the axis. It must "
                    f"keep at least {f.nm('h_c_nm')} away, the density's grid spacing."
                ),
                "Make the isolevel larger, so that the outline stands off the axis, and build "
                "again.",
            ),
            ISOLEVEL,
            "clearance_nm",
        ),
    ),
    (
        "ContourGateError",
        "validity",
        _Check(
            "Simplifying broke the outline",
            _say(
                lambda f: (
                    f"Simplified within {f.nm('tolerance_nm')}, the outline is no longer one "
                    "closed shape."
                ),
                "Make the simplification smaller, and build again.",
            ),
            SIMPLIFY,
        ),
    ),
    (
        "ContourGateError",
        "validity and simplicity",
        _Check(
            "The outline crosses itself",
            _say(_crossing, "Change the isolevel a little, and build again."),
            ISOLEVEL,
        ),
    ),
    (
        "ContourGateError",
        "minimum vertex spacing",
        _Check(
            "Two vertices are too close together",
            _say(
                lambda f: (
                    f"At {f.at()} two vertices are {f.nm('length_nm')} apart. They must stand "
                    f"at least {f.nm('h_c_nm')} apart, the density's grid spacing."
                ),
                "Change the isolevel a little, and build again.",
            ),
            ISOLEVEL,
        ),
    ),
    (
        "ContourGateError",
        "minimum local feature size",
        _Check(
            "The outline pinches too thin",
            _say(
                lambda f: (
                    f"At {f.at()} the outline is {f.nm('size_nm')} across. It must be more than "
                    f"{f.nm('bound_nm')}, {f.plain('factor')} times the density's grid spacing."
                ),
                "Change the isolevel, so that the thin part fills out or drops away, and build "
                "again.",
            ),
            ISOLEVEL,
        ),
    ),
    (
        "ContourGateError",
        "radius profile",
        _Check(
            "The outline spans no plane of the map",
            _say(
                lambda f: (
                    f"The outline runs from z = {f.nm('loop_low_z_nm')} to "
                    f"{f.nm('loop_high_z_nm')}, and crosses none of the {f.count('planes')} "
                    "planes across the axis where the probe radius is measured."
                ),
                "Change the isolevel, so that the outline runs the length of the pore, and build "
                "again.",
            ),
            ISOLEVEL,
            "planes",
        ),
    ),
    (
        "ContourGateError",
        "radius profile",
        _Check(
            "The outline cuts into the atoms",
            _say(
                lambda f: (
                    f"At {f.at()} the outline lies {f.nm('inside_nm')} inside the probe radius "
                    f"of {f.nm('probe_nm')}. At most {f.nm('h_c_nm')} is allowed."
                ),
                "Make the isolevel larger, so that the outline stands back from the atoms, and "
                "build again.",
            ),
            ISOLEVEL,
            "inside_nm",
        ),
    ),
    (
        "ContourGateError",
        "radius profile",
        _Check(
            "The outline stands off the atoms",
            _say(
                lambda f: (
                    f"At {f.at()} the outline lies {f.nm('outside_nm')} outside the probe radius "
                    f"of {f.nm('probe_nm')}. At most {f.nm('bound_nm')} is allowed."
                ),
                "Make the isolevel smaller, so that the outline follows the atoms, and build "
                "again.",
            ),
            ISOLEVEL,
            "outside_nm",
        ),
    ),
    # Stage 5, the region (§5.2.1; FR-09).
    (
        "RegionGateError",
        "bilayer plane crossings",
        _Check(
            "The membrane misses the pore",
            _say(
                lambda f: (
                    f"The membrane's face at z = {f.nm('plane_z_nm')} crosses the pore's "
                    f"outline {f.times('crossings')}. It must cross it at least twice."
                ),
                "Move the membrane centre, or make the membrane thinner, so that both faces "
                "cross the pore.",
            ),
            CENTRE,
        ),
    ),
    (
        "RegionGateError",
        "profile inside the reservoir",
        _Check(
            lambda f: f"The {_reaching(f)} reaches outside the reservoir",
            _say(
                lambda f: (
                    f"A point of the {_reaching(f)} is {f.nm('distance_nm')} from the "
                    f"reservoir's centre. The reservoir radius is {f.nm('radius_nm')}."
                ),
                lambda f: f"Make the reservoir radius larger than {f.nm('distance_nm')}.",
            ),
            RESERVOIR,
        ),
    ),
    (
        "RegionGateError",
        "exclusion offset topology",
        _Check(
            "The ion-exclusion shell breaks into pieces",
            _say(
                lambda f: (
                    f"With an offset of {f.nm('offset_nm')}, the shell around the protein "
                    f"forms {f.count('parts')} pieces, not one."
                ),
                OFFSET_REMEDY,
            ),
            OFFSET,
        ),
    ),
    (
        "RegionGateError",
        "exclusion offset clears the axis",
        _Check(
            "The ion-exclusion shell closes the pore",
            _say(
                lambda f: (
                    f"The pore's narrowest radius is {f.nm('least_nm')}. An offset of "
                    f"{f.nm('offset_nm')} leaves less than {f.nm('h_c_nm')} of it open."
                ),
                _offset_limit,
            ),
            OFFSET,
        ),
    ),
    (
        "RegionGateError",
        "exclusion shell thickness",
        _Check(
            "The ion-exclusion shell is too thin",
            _say(
                lambda f: (
                    f"At one place the shell is {f.nm('thickness_nm')} thick. It must be at "
                    f"least {f.nm('bound_nm')}."
                ),
                OFFSET_REMEDY,
            ),
            OFFSET,
        ),
    ),
    ("RegionGateError", "exclusion (shell input|ring validity|ring spacing)", _SHELL),
    (
        "RegionGateError",
        "(?P<name>.+) domain topology",
        _Check(
            "A domain is in pieces",
            _say(
                lambda f: f"The {f.named['name']} domain forms {f.count('faces')} pieces, not one.",
                _domain,
            ),
            _domain_field,
        ),
    ),
    (
        "RegionGateError",
        "profile on the grid",
        _Check(
            "The pore's outline has points too close together",
            _say(
                "Rounded to the region's grid, the outline repeats a point or crosses itself.",
                "Change the outline so that its points stand further apart, and build again.",
            ),
        ),
    ),
    (
        "RegionGateError",
        "chord clearance",
        _Check(
            "The membrane cannot meet the pore with a straight edge",
            _say(
                lambda f: (
                    f"A straight inner edge passes {f.nm('clearance_nm')} from the pore. It must "
                    f"keep at least {f.nm('needed_nm')} away."
                ),
                "Move the membrane centre, or change its thickness, so that the membrane meets "
                "the pore where the wall is smoother.",
            ),
            CENTRE,
        ),
    ),
    (
        "RegionGateError",
        "edge naming|edge geometry|.+ boundary|graph edge counts|graph face area"
        "|membrane junction|pore shape .+",
        _REGION_ITSELF,
    ),
    # Stage 6, the mesh (§5.2.2, §5.3.1; FR-10, NUM-01).
    (
        "WallSizeGateError",
        "(?P<which>mean|longest) wall segment( length)?",
        _Check(
            "The mesh is too coarse along the pore wall",
            _say(
                lambda f: (
                    f"The {f.named['which']} side of its elements on the wall is "
                    f"{f.nm('length_nm')}, {f.plain('ratio')} times the {f.nm('target_nm')} "
                    f"asked for. At most {f.plain('bound')} times is allowed."
                ),
                "Make the global size smaller, so that the mesher can follow the wall's size, and "
                "build again.",
            ),
            GLOBAL,
        ),
    ),
    ("WallSizeGateError", "wall segments", _MESH_ITSELF),
    (
        "MeshQualityError",
        "minimum (?P<measure>SICN|gamma)",
        _Check(
            "Some mesh elements are badly shaped",
            _say(
                lambda f: (
                    f"An element at {f.at()} has a {f.named['measure']} of "
                    f"{f.under('value')}. Every element's {f.named['measure']} must be above "
                    f"{f['floor']:g}."
                ),
                "Make the size scale smaller, or the sizes near that place, and build again.",
            ),
            SCALE,
        ),
    ),
    (
        "MeshQualityError",
        "inverted element",
        _Check(
            "The mesh has elements turned inside out",
            _say(
                lambda f: (
                    f"{f.count('elements')} of its elements, the first at {f.at()}, have a "
                    "negative area."
                ),
                "Make the size scale smaller, or the sizes near that place, and build again.",
            ),
            SCALE,
        ),
    ),
    ("MeshQualityError", "element count|negative radius|tetrahedra", _MESH_ITSELF),
    # Stage 7, the charge map (§4.4; PHY-16, PHY-19, QR-03).
    (
        "ChargeFieldError",
        "charged atoms",
        _Check(
            "The structure carries no charge",
            _say(
                "Every atom of the molecular model's protonation has a charge of 0, so there is "
                "no charge to put on the map.",
                "No value of this form causes it. Build the molecular model's protonation again, "
                "or build over a molecular model that carries charge.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "net charge",
        _Check(
            "The structure carries no net charge",
            _say(
                lambda f: (
                    f"The charges add to {f.e('q_net_e')}. At least {f.e('limit_e')} is needed, "
                    "because each check of the charge map is measured against it."
                ),
                "No value of this form causes it. Build over a molecular model whose structure "
                "carries a net charge.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "kernel width",
        _Check(
            "A charged atom has no radius",
            _say(
                lambda f: (
                    f"A charged atom{_of_residue(f)} has a kernel width of {f.nm('width_nm')}. "
                    "Each charged atom needs a radius above 0."
                ),
                "No value of this form causes it. Build the molecular model's protonation again, "
                "so that each charged atom has its radius.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "solid share",
        _Check(
            "The structure's charge lies outside the pore's solid",
            _say(
                lambda f: (
                    f"{f.share('share')} of the structure's charge lies in the pore's solid. At "
                    f"least {f.share('minimum')} must. {_shifted(f)} to the region's frame."
                ),
                FRAMES,
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "mesh coverage",
        _Check(
            "Charge falls outside the mesh",
            _say(
                lambda f: (
                    f"{f.count('nodes')} points of the charge's lattice fall outside the mesh, "
                    f"the largest at {f.at()} with {f.plain('ratio')} of the largest point's "
                    f"charge. {_allowed(f)}"
                ),
                FRAMES,
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "lattice spacing",
        _Check(
            "The charge's lattice is too coarse",
            _say(
                lambda f: (
                    f"The lattice spacing is {f.nm('spacing_nm')}. The narrowest kernel"
                    f"{_of_residue(f)} is {f.nm('width_nm')} wide, so the spacing must be at most "
                    f"{f.nm('limit_nm')}."
                ),
                lambda f: (
                    f"No form holds this value. Set {LATTICE} in the model's file to "
                    f"{f.nm('limit_nm')} or less, and build again."
                ),
            ),
            carries="width_nm",
        ),
    ),
    (
        "ChargeFieldError",
        "lattice spacing",
        _Check(
            "The charge's lattice spacing is not positive",
            _say(
                _positive_spacing,
                f"No form holds this value. Set {LATTICE} in the model's file above 0, and build "
                "again.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "lattice extent",
        _not_made(
            lambda f: (
                f"The check of the lattice's extent failed: at its edge, near {f.at()}, the "
                f"charge is {f.plain('ratio')} of its largest value. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        "quadrature",
        _not_made(
            lambda f: (
                f"The check of the quadrature failed: the map's charge moves by "
                f"{f.plain('error')} of the net charge between the solve's order and "
                f"{f.count('orders')} orders above it. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        "producer leg",
        _not_made(
            lambda f: (
                f"The check of the lattice's charge failed: the lattice carries "
                f"{f.e('q_grid_e')} against the structure's {f.e('q_net_e')}, a relative error "
                f"of {f.plain('error')}. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        "consumer leg",
        _not_made(
            lambda f: (
                f"The check of the mesh's charge failed: the mesh carries {f.e('q_mesh_e')} "
                f"against the lattice's {f.e('q_grid_e')}, a relative error of "
                f"{f.plain('error')}. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        r"cumulative charge \((?P<side>lattice|mesh)\)",
        _not_made(
            lambda f: (
                f"The check of the charge below each plane failed: at z = {f.nm('z_nm')} the "
                f"{f.named['side']} carries {f.plain('error')} of the net charge more or less "
                f"than the atoms below it. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        "water-facing boundary",
        _Check(
            _MADE,
            _say(
                lambda f: (
                    f"The check of the water-facing boundary failed: it is {f.nm('length_nm')} "
                    f"long, and the region's edges between protein and water "
                    f"{f.nm('edges_nm')}."
                ),
                REPORT,
            ),
            carries="length_nm",
        ),
    ),
    (
        "ChargeFieldError",
        "water-facing boundary",
        _not_made(
            lambda f: (
                f"The check of the water-facing boundary failed: a piece of it at {f.at()} lies "
                f"{f.nm('off_nm')} off the protein's edges."
            )
        ),
    ),
)
"""Each check the workbench words, by the error's class and a pattern of its criterion: its title,
what is wrong and what to change, and the value to change."""


def said(refusal: Refusal, look: Look) -> Said | None:
    """Return a refusal in the workbench's words, or None where no check of :data:`CHECKS` is it."""
    held = dict(refusal.numbers)
    for kind, pattern, check in CHECKS:
        found = re.fullmatch(pattern, refusal.criterion) if refusal.kind == kind else None
        if found is None or (check.carries and check.carries not in held):
            continue
        facts = _Facts(refusal, look, found.groupdict())
        try:
            lines = tuple(line(facts) for line in check.lines)
        except KeyError:
            # A check raised without the numbers its words need: the library's words stand.
            return None
        field = check.field(facts.named) if callable(check.field) else check.field
        title = check.title(facts) if callable(check.title) else check.title
        return Said(title, lines, field)
    return None
