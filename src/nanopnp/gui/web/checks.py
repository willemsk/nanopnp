"""A build a check stopped, in the workbench's own words: each check of the region and the mesh."""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal

__all__ = ["CHECKS", "Said", "said"]

Text = Callable[[float, str], str]
"""How the workbench shows a number, rounded, a unit's symbol after it."""

CENTRE = "geometry.membrane.centre_z_nm"
THICKNESS = "geometry.membrane.thickness_nm"
RESERVOIR = "geometry.reservoir.radius_nm"
OFFSET = "charge.exclusion_offset_nm"
GLOBAL = "numerics.mesh.maxh_nm"
SCALE = "numerics.mesh.size_scale"

AGAIN = "If it fails again, report it with the full message below."
OFFSET_REMEDY = "Try another ion-exclusion offset, or 0 for no shell."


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


class _Facts:
    """What a check measured, each number as the workbench shows it."""

    def __init__(self, refusal: Refusal, text: Text, named: dict[str, str]) -> None:
        self.numbers = dict(refusal.numbers)
        self.text = text
        self.named = named

    def __getitem__(self, name: str) -> float:
        return self.numbers[name]

    def nm(self, name: str) -> str:
        return self.text(self.numbers[name], "nm")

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


Words = Callable[[_Facts], str]


@dataclass(frozen=True)
class _Check:
    title: str | Words
    lines: tuple[Words, ...]
    field: str | Callable[[dict[str, str]], str | None] | None = None


def _say(*words: str | Words) -> tuple[Words, ...]:
    return tuple(word if callable(word) else (lambda _, said=word: said) for word in words)


_REGION_ITSELF = _Check(
    "The region could not be drawn",
    _say(
        "A check of the drawing itself failed, not of a value you typed.",
        f"Change a value of the region a little and build again. {AGAIN}",
    ),
)
_MESH_ITSELF = _Check(
    "The mesh could not be made",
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


CHECKS: tuple[tuple[str, str, _Check], ...] = (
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
                    f"Its inner edge would pass {f.nm('clearance_nm')} from the pore. It must "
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
                    f"{f.nm('length_nm')}, {f.text(f['ratio'], '')} times the {f.nm('target_nm')} "
                    f"asked for. At most {f.text(f['bound'], '')} times is allowed."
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
)
"""Each check the workbench words, by the error's class and a pattern of its criterion: its title,
what is wrong and what to change, and the value to change."""


def said(refusal: Refusal, text: Text) -> Said | None:
    """Return a refusal in the workbench's words, or None where no check of :data:`CHECKS` is it."""
    for kind, pattern, check in CHECKS:
        found = re.fullmatch(pattern, refusal.criterion) if refusal.kind == kind else None
        if found is None:
            continue
        facts = _Facts(refusal, text, found.groupdict())
        try:
            lines = tuple(line(facts) for line in check.lines)
        except KeyError:
            # A check raised without the numbers its words need: the library's words stand.
            return None
        field = check.field(facts.named) if callable(check.field) else check.field
        title = check.title(facts) if callable(check.title) else check.title
        return Said(title, lines, field)
    return None
