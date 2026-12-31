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
    "This check tests the method itself, not a value that you entered. Report the problem with "
    "the full message below."
)
FRAMES = (
    "No value in this form is the cause. Build the density and the outline again with this "
    "molecular model, so that the structure and the region share one frame. Then build again."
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
        "This check tests the drawing itself, not a value that you entered.",
        f"Change a value of the region slightly and build again. {AGAIN}",
    ),
)
_MESH_ITSELF = _Check(
    "The mesh was not made",
    _say(
        "This check tests the mesh itself, not a value that you entered.",
        f"Change a size of the mesh slightly and build again. {AGAIN}",
    ),
)
_SHELL = _Check(
    "The ion-exclusion shell cannot be drawn",
    _say("At this offset, the shell around the protein has an invalid shape.", OFFSET_REMEDY),
    OFFSET,
)
_DOMAIN_REMEDY = {
    "membrane": ("Change the membrane's thickness or centre, so that it is one piece.", THICKNESS),
    "electrolyte": ("Increase the reservoir radius, so that the water is one piece.", RESERVOIR),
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
        f"Reduce the ion-exclusion offset to less than {facts.text(room, 'nm')}, or set it to 0 "
        "for no shell."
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


def _wall_length(facts: _Facts) -> str:
    measured = (
        f"The elements at the wall are {facts.nm('length_nm')} on average."
        if facts.named["which"] == "mean"
        else f"The longest element at the wall is {facts.nm('length_nm')}."
    )
    limit = facts.text(facts["target_nm"] * facts["bound"], "nm")
    return f"{measured} The limit is {limit}."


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
    return f"The limit is {facts.plain('tolerance')}."


CHECKS: tuple[tuple[str, str, _Check], ...] = (
    # Stage 1, the structure (§5.2's NOTE on stage 1; FR-01, FR-02).
    (
        "SymmetryGateError",
        "azimuthal spacing",
        _Check(
            "The chains are not evenly spaced round the axis",
            _say(
                lambda f: (
                    f"With C{f.count('n')} symmetry, the chains are {f.deg('nominal_deg')} apart. "
                    f"One gap is {f.deg('gap_deg')}, which is {f.deg('error_deg')} away from "
                    f"that. The limit is {f.deg('limit_deg')}."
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
            "The chains are not related by the expected rotation",
            _say(
                lambda f: (
                    f"The rotation from each chain to the next is {f.deg('angle_deg')}, which is "
                    f"{f.deg('error_deg')} away from the {f.deg('nominal_deg')} of "
                    f"C{f.count('n')}. The limit is {f.deg('limit_deg')}."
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
                    f"The pore's axis is tilted {f.deg('tilt_deg')} from the file's z axis. The "
                    f"limit is {f.deg('limit_deg')}."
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
                    f"Along the protein, the file's z axis is up to {f.nm('displacement_nm')} "
                    f"away from the pore's axis. The tilt is {f.deg('tilt_deg')} and the offset "
                    f"is {f.text(f['offset_nm'], 'nm')}. The limit is {f.nm('budget_nm')}."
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
                    f"The {f.count('atoms')} selected atoms are in a plane or a line, so they "
                    "enclose no space."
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
                    f"The channel is open in {f.count('planes_open')} of the {f.count('planes')} "
                    f"planes across the axis. At least {_planes_needed(f)} are needed."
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
                    f"After {f.count('iterations')} iterations, the estimated axis still rotated "
                    f"by {f.text(f['turn_rad'], 'rad')} and shifted by {f.nm('move_nm')}."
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
                "Increase the isolevel so that the pore stays open along the axis, and build "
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
                "Increase the isolevel so that the outline closes inside the map, and build again.",
            ),
            ISOLEVEL,
            "edge_r_nm",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "No part of the map reaches the isolevel",
            _say(
                lambda f: (
                    f"The isolevel is {f.plain('isolevel')}, and the map's largest value is "
                    f"{f.plain('largest')}."
                ),
                lambda f: f"Reduce the isolevel to less than {f.plain('largest')} and build again.",
            ),
            ISOLEVEL,
            "largest",
        ),
    ),
    (
        "ContourGateError",
        "loop topology",
        _Check(
            "No part of the map reaches the isolevel",
            _say(
                lambda f: (
                    f"After gaps and spurs of {f.nm('closing_nm')} are smoothed away, no part of "
                    "the map is above the isolevel."
                ),
                "Reduce the isolevel and build again.",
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
                "Reduce the isolevel so that the pieces join, and build again.",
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
                    f"At {f.at()}, the outline is {f.nm('clearance_nm')} from the axis. The "
                    f"minimum is {f.nm('h_c_nm')}, the grid spacing of the density."
                ),
                "Increase the isolevel so that the outline moves away from the axis, and build "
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
                    f"After simplification with a tolerance of {f.nm('tolerance_nm')}, the "
                    "outline is no longer one closed shape."
                ),
                "Reduce the outline's tolerance and build again.",
            ),
            SIMPLIFY,
        ),
    ),
    (
        "ContourGateError",
        "validity and simplicity",
        _Check(
            "The outline crosses itself",
            _say(_crossing, "Change the isolevel slightly and build again."),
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
                    f"At {f.at()}, two vertices are {f.nm('length_nm')} apart. The minimum is "
                    f"{f.nm('h_c_nm')}, the grid spacing of the density."
                ),
                "Change the isolevel slightly and build again.",
            ),
            ISOLEVEL,
        ),
    ),
    (
        "ContourGateError",
        "minimum local feature size",
        _Check(
            "The outline is too narrow in one place",
            _say(
                lambda f: (
                    f"At {f.at()}, the outline is {f.nm('size_nm')} wide. It must be wider than "
                    f"{f.nm('bound_nm')}, which is {f.plain('factor')} times the grid spacing of "
                    "the density."
                ),
                "Change the isolevel so that the narrow part becomes wider or disappears, and "
                "build again.",
            ),
            ISOLEVEL,
        ),
    ),
    (
        "ContourGateError",
        "radius profile",
        _Check(
            "The outline crosses no plane of the map",
            _say(
                lambda f: (
                    f"The outline runs from z = {f.nm('loop_low_z_nm')} to "
                    f"{f.nm('loop_high_z_nm')}. It crosses none of the {f.count('planes')} planes "
                    "across the axis where the probe radius is measured."
                ),
                "Change the isolevel so that the outline covers the length of the pore, and build "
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
                    f"At {f.at()}, the outline is {f.nm('inside_nm')} inside the probe radius of "
                    f"{f.nm('probe_nm')}. The limit is {f.nm('h_c_nm')}."
                ),
                "Increase the isolevel so that the outline moves away from the atoms, and build "
                "again.",
            ),
            ISOLEVEL,
            "inside_nm",
        ),
    ),
    (
        "ContourGateError",
        "radius profile",
        _Check(
            "The outline is too far from the atoms",
            _say(
                lambda f: (
                    f"At {f.at()}, the outline is {f.nm('outside_nm')} outside the probe radius "
                    f"of {f.nm('probe_nm')}. The limit is {f.nm('bound_nm')}."
                ),
                "Reduce the isolevel so that the outline follows the atoms, and build again.",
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
                "Move the membrane centre or reduce the membrane thickness, so that both faces "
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
                lambda f: f"Increase the reservoir radius to more than {f.nm('distance_nm')}.",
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
                "Change the outline so that its points are further apart, and build again.",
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
                    f"A straight inner edge passes {f.nm('clearance_nm')} from the pore. The "
                    f"minimum is {f.nm('needed_nm')}."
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
            "The mesh is too coarse at the pore wall",
            _say(
                _wall_length,
                "Reduce the global size and build again.",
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
                "Reduce the size scale, or the sizes near that place, and build again.",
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
                "Reduce the size scale, or the sizes near that place, and build again.",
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
            "The structure has no charge",
            _say(
                "Every atom of the molecular model's protonation has a charge of 0, so there is "
                "no charge to map.",
                "No value in this form is the cause. Build the molecular model's protonation "
                "again, or use a molecular model that has charge.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "net charge",
        _Check(
            "The structure has no net charge",
            _say(
                lambda f: (
                    f"The charges add up to {f.e('q_net_e')}. At least {f.e('limit_e')} is "
                    "needed, because the checks of the charge map are relative to the net charge."
                ),
                "No value in this form is the cause. Use a molecular model whose structure has a "
                "net charge.",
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
                "No value in this form is the cause. Build the molecular model's protonation "
                "again, so that each charged atom has its radius.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "solid share",
        _Check(
            "The structure's charge is outside the pore's solid",
            _say(
                lambda f: (
                    f"{f.share('share')} of the structure's charge is in the pore's solid. The "
                    f"minimum is {f.share('minimum')}. {_shifted(f)} to the region's frame."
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
                    f"{f.count('nodes')} points of the charge's lattice are outside the mesh. The "
                    f"largest of them, at {f.at()}, has {f.plain('ratio')} of the largest point's "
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
                    f"This value is not in any form. Set {LATTICE} in the model's file to "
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
                f"This value is not in any form. Set {LATTICE} in the model's file above 0, and "
                "build again.",
            ),
        ),
    ),
    (
        "ChargeFieldError",
        "lattice extent",
        _not_made(
            lambda f: (
                f"The check of the lattice's extent failed. At its edge, near {f.at()}, the "
                f"charge is {f.plain('ratio')} of its largest value. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        "quadrature",
        _not_made(
            lambda f: (
                "The check of the quadrature failed. The map's charge changes by "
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
                "The check of the lattice's charge failed. The lattice has a charge of "
                f"{f.e('q_grid_e')} and the structure has {f.e('q_net_e')}, a relative error of "
                f"{f.plain('error')}. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        "consumer leg",
        _not_made(
            lambda f: (
                "The check of the mesh's charge failed. The mesh has a charge of "
                f"{f.e('q_mesh_e')} and the lattice has {f.e('q_grid_e')}, a relative error of "
                f"{f.plain('error')}. {_allowed(f)}"
            )
        ),
    ),
    (
        "ChargeFieldError",
        r"cumulative charge \((?P<side>lattice|mesh)\)",
        _not_made(
            lambda f: (
                f"The check of the charge below each plane failed. Below z = {f.nm('z_nm')}, the "
                f"charge on the {f.named['side']} differs from the charge of the atoms by "
                f"{f.plain('error')} of the net charge. {_allowed(f)}"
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
                    f"The check of the water-facing boundary failed. It is {f.nm('length_nm')} "
                    "long, but the region's edges between protein and water are "
                    f"{f.nm('edges_nm')} long."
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
                f"The check of the water-facing boundary failed. A piece of it at {f.at()} is "
                f"{f.nm('off_nm')} away from the protein's edges."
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
