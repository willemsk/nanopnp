"""What each slide shows beside its words: a figure's module, its size, its labels and its state.

A label that a *Setting* of the storyboard puts in place of a figure's own is typed here, and the
module takes it by its name.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Visual:
    """What a slide shows beside its words: a figure's module at a size in px of the slide."""

    module: str
    width: int
    height: int
    size: int = 17
    beside: bool = False
    labels: dict[str, Any] = field(default_factory=dict)
    state: dict[str, Any] = field(default_factory=dict)


CLOUD = {
    "map": "Na⁺ around the mouth, over its bulk value",
    "solved": "full 2D model, solved",
    "V3": "what Spike 2's model assumes: bulk electrolyte outside",
    "W2": "what W2 assumes: raised at the mouth",
    "curve": "Na⁺ over its bulk value, on the axis",
    "names": {"solved": "full 2D model", "V3": "Spike 2's model", "W2": "W2"},
    "axis": "position along the axis, nm; the mouth shown is at +3",
}
"""The labels of A2-1 as 2b-01 and 2b-04 set them."""

RANK = "rank agreement with the full model"
FLOOR = "below the floor of 0.50"
SALT = "NaCl concentration, M"
SCATTER = {
    "x": "full 2D model: conductance over its bulk value",
    "y": "1D model: conductance over its bulk value",
    "ringed": "strongest wall charge, {charge} C/m²",
}
"""The labels of S2-2 on 2-06, which I2b-1 takes on 2b-08."""

GAP = "largest gap between its energy landscape and the full solves', kT"

IONS = {"M": "scaled-charge ions", "O": "whole-charge ions"}
"""The two force fields of Spike 4, as its slides name them."""

BOTH = {"options": [["whole", "all pores"], ["above", "radius of 1 nm and above"]]}
"""The two ranges that are judged, as a control of a slide offers them."""

VISUALS = {
    "0-01": Visual("D0-01", 1184, 440),
    "0-02": Visual("D0-02", 1184, 330),
    "0-03": Visual("D0-03", 1184, 440),
    "1-01": Visual("D1-01", 780, 500, beside=True),
    "1-02": Visual("D1-02", 1184, 418),
    "1-03": Visual(
        "S1-1",
        1184,
        420,
        labels={
            "C1": "charge",
            "S1": "shape",
            "s4": "a bump at the right mouth",
            "over": "the 11 parameters, and all of a kind together",
            "axis": "relative error of the adjoint's slope",
            "limit": "limit,",
            "result": "result",
            "state": "state",
            "slope": "slope",
            "status": "registered",
        },
    ),
    "1-04": Visual(
        "S1-2",
        1184,
        410,
        labels={
            "s1": "radius",
            "s5": "membrane thickness",
            "up": "change of the current, pA",
            "fit": "fit through the nine pores",
            "tangent": "the adjoint's slope",
            "slope": "adjoint",
            "limit": "limit",
            "status": "all at 0.1 M and +100 mV; registered",
        },
    ),
    "1-05": Visual(
        "A1-1",
        780,
        478,
        beside=True,
        labels={
            "swept": "Voltage",
            "wall": "if the wall moves",
            "charge": "if the wall's charge changes",
            "perWall": "slope per nm of wall moved, pA/nm for each nm of wall",
            "perCharge": "slope per unit of wall charge, pA per C/m² for each nm of wall",
            "axis": "position along the wall, nm",
            "rim": "rim: where the wall meets the membrane's face",
            "zero": "no current at 0 mV, whatever the wall: both slopes are zero",
        },
    ),
    "1-06": None,
    "2-01": Visual("D2-01", 780, 500, beside=True),
    "2-02": Visual("D2-02", 780, 500, beside=True),
    "2-03": Visual("D2-03", 1184, 400),
    "2-04": Visual("D2-04", 1184, 390),
    "2-05": Visual(
        "I2-1",
        1184,
        330,
        labels={
            "controls": {
                "observable": {
                    "options": [
                        ["G/V0", "conductance over its bulk value"],
                        ["t+", "cation's share of the current"],
                        ["Q", "water flow"],
                    ]
                },
                "range": BOTH,
            },
            "salt": SALT,
            "head": RANK,
            "unscored": "not scored: pores differ by less than 5 reference errors",
            "under": FLOOR,
            "pooled": "all pores together",
            "median": "median group",
            "lowest": "lowest group",
        },
        state={"part": "grid"},
    ),
    "2-06": Visual("S2-2", 780, 500, beside=True, labels=SCATTER),
    "2-07": Visual("D2-07", 780, 505, beside=True),
    "2-08": Visual("D2-08", 1184, 352),
    "2-09": None,
    "2b-01": Visual("A2-1", 1184, 345, labels=CLOUD, state={"pictures": ["solved", "V3"]}),
    "2b-02": Visual("D2b-02", 780, 505, beside=True),
    "2b-03": Visual("D2b-03", 780, 420, beside=True),
    "2b-04": Visual("A2-1", 1184, 312, labels=CLOUD, state={"pictures": ["solved", "V3", "W2"]}),
    "2b-05": Visual("D2b-05", 1184, 410),
    "2b-06": Visual(
        "S2b-1",
        1184,
        390,
        labels={
            "V3": "Spike 2's model, as a control",
            "salt": SALT,
            "key": {
                "head": RANK,
                "under": FLOOR,
                "unscored": "not scored at the assumed reference error; value shown apart",
            },
            "status": "registered; the hatched groups are not scored and enter no class",
        },
    ),
    "2b-07": Visual("D2b-07", 1184, 270),
    "2b-08": Visual(
        "I2b-1",
        780,
        465,
        beside=True,
        labels={
            **SCATTER,
            "controls": {
                "model": {"options": [["W1", "W1"], ["W2", "W2"], ["V3", "Spike 2's model"]]},
                "range": BOTH,
            },
            "against": "full model corrected as if the reservoir were endless",
        },
        state={"part": "scatter"},
    ),
    "2b-09": Visual(
        "S2b-2",
        1184,
        400,
        labels={
            "whole": "all pores",
            "errors": "reference error allowed for: conductance, cation's share",
            "rows": [
                "assumed by the brief: 1 %, 0.005",
                "conductance as measured: 0.16 %, 0.005",
                "cation's share as measured: 1 %, 0.0002",
                "both as measured: 0.16 %, 0.0002",
            ],
            "M1": "ranking",
            "M4": "filtering",
        },
    ),
    "2b-10": Visual("D2b-10", 1184, 290),
    "2b-11": None,
    "3-01": Visual("D3-01", 780, 500, beside=True),
    "3-02": Visual("D3-02", 780, 500, beside=True),
    "3-03": Visual("D3-03", 1184, 372),
    "3-04": Visual(
        "S3-1",
        1184,
        425,
        labels={
            "O1": "first force route: " + GAP,
            "O2": "second force route: " + GAP,
            "mark": "the case's own limit",
            "axis": "analyte radius over pore radius",
            "sphere": "analyte",
            "status": "registered",
        },
    ),
    "3-05": Visual(
        "I3-1",
        1184,
        400,
        labels={
            "controls": {
                "ratio": {},
                "condition": {
                    "label": "analyte's charge, at +50 mV",
                    "options": [
                        ["50 0", "no charge"],
                        ["50 -4", "\u22124 e"],
                        ["50 -8", "\u22128 e"],
                    ],
                },
            },
            "reference": "full solves",
            "O1": "first force route",
            "O2": "second force route",
            "routes": "both force routes",
            "force": "force on the analyte, pN",
            "landscape": "energy landscape, kT",
            "axis": "position on the axis, nm",
            "none": "no charge, so no charge's part",
            "status": ("reported, outside the verdict; the registered test judges the whole force"),
        },
        state={"pair": True, "part": "flow"},
    ),
    "3-06": Visual(
        "S3-2",
        1184,
        410,
        labels={
            "all": "all at +50 mV",
            "reference": "full solves",
            "C1": "blocked volume",
            "C2": "blocked volume × 3/2",  # noqa: RUF001
            "open": "a position that the test does not judge",
            "sphere": "analyte",
            "inside": "inside the pore",
            "up": "drop in current, % of the empty pore's",
            "note": (
                "A negative drop is a current above the empty pore's. "
                "The routes count only the part of the analyte inside the pore."
            ),
            "status": (
                "registered inside the pore; "
                "the values at the mouths and outside are reported beside it"
            ),
        },
    ),
    "3-07": None,
    "3-08": None,
    "4-01": Visual("D4-01", 780, 490, beside=True),
    "4-02": Visual("D4-02", 1184, 425),
    "4-03": Visual("D4-03", 1184, 365),
    "4-04": Visual(
        "S4-2",
        1184,
        400,
        labels={
            "state point": "bulk properties",
            "friction": "friction between the ions",
            **IONS,
            "range": "95 % range, from the averaging blocks alone",
            "axis": "GPU hours, on a T4",
            "notes": ["viscosity: no class, because its set-up test failed"],
            "status": "registered",
        },
    ),
    "4-05": Visual(
        "S4-1",
        1184,
        425,
        labels={
            "D Na+": "cation's diffusivity",
            "D Cl-": "anion's diffusivity",
            "transport number": "cation's share of the current",
            **IONS,
            "allowed": "allowed",
            "bar": None,
            "axis": "difference from v1's value, in bands",
            "absent": "at 0.1 mol/kg alone",
            "notes": [
                "bars: two standard errors each way; undecided: the bar crosses the band's edge"
            ],
            "status": "registered; the verdict rests on the transport properties",
        },
    ),
    "4-06": Visual(
        "S4-3",
        1184,
        425,
        labels={
            "walls": [
                "18 whole charges",
                "24 scaled charges, same total",
                "18 scaled charges, smaller total",
            ],
            "shares": "share of the wall's charge that ions within 0.575 nm cancel",
            "distortion": "how much more at whole charges than at the same total in scaled ones",
            "share": None,
            "axis": "distance from the wall to which ions are counted, nm",
            "threshold": "threshold",
            "fixed": "0.575 nm, fixed beforehand",
            "status": "registered: the three shares and the distortion at 0.575 nm",
        },
    ),
    "4-07": Visual("D4-07", 1184, 330),
    "5a-01": Visual("D5a-01", 780, 480, beside=True),
    "5a-02": Visual("D5a-02", 1184, 400),
    "5a-03": Visual(
        "S5a-2",
        1184,
        420,
        labels={
            "E": "diffusion tied to mobility alone",
            "C": "prototype",
            "open": "a level that the test leaves out",
            "up": "spread of the Na⁺ potential at rest, RT",
            "axis": "mesh size at the wall, nm; finer to the right",
            "limit": "limit",
            "note": (
                "The test reads the working mesh and the two finest levels. "
                "The mesh is the grid of triangles on which the model is solved."
            ),
            "status": "registered",
        },
    ),
    "5a-04": Visual(
        "I5a-1",
        780,
        405,
        beside=True,
        labels={
            "K1": "sharp wall",
            "K2": "permittivity blended across the wall",
            "spread_Na": "spread of Na⁺",
            "spread_Cl": "spread of Cl⁻",
            "rest_norm": "flow at rest",
            "over_v1": "flow at rest over v1's",
            "E": "diffusion tied to mobility alone",
            "C": "prototype",
            "controls": {
                "salt": {},
                "measure": {},
                "models": {
                    "options": [
                        ["A", "v1"],
                        ["E", "diffusion tied to mobility alone"],
                        ["C", "prototype"],
                    ]
                },
            },
            "axis": "mesh size at the wall, nm; finer to the right",
            "limit": "limit",
            "ratio": [0, 3.5],
            "sharp": "registered; the fifth level is exploratory",
            "blended": "registered",
            "under": (
                "sharp wall, at the working mesh: this flow is at most 8 × 10⁻⁴ of the flow at "  # noqa: RUF001
                "+50 mV"
            ),
        },
        state={"pair": True, "models": ["C"]},
    ),
    "5a-05": Visual("D5a-05", 1184, 410),
    "5a-06": None,
    "5b-01": Visual("D5b-01", 780, 480, beside=True),
    "5b-02": Visual("D5b-02", 780, 480, beside=True),
    "5b-03": Visual("D5b-03", 1184, 420),
    "5b-04": Visual("D5b-04", 780, 480, beside=True),
    "5b-05": Visual(
        "A5b-1",
        1184,
        385,
        labels={"axis": "position along the pore, nm", "volts": "voltage"},
    ),
    "5b-06": Visual(
        "S5b-2",
        1184,
        407,
        labels={
            "C+": "diagonal law",
            "S": "coupled law",
            "sl": "streamline term alone",
            "slcw": "streamline and crosswind terms",
            "of": "mesh",
            "judged": "registered: the test judges both terms together",
            "axis": "solver steps along the whole path",
            "volts": "voltage",
            "status": (
                "the case in the frame is registered: the test judges both terms together, and "
                "the streamline term alone is reported beside it; the other two are exploratory, "
                "run after the independent check"
            ),
        },
    ),
    "5b-07": Visual(
        "I5b-1",
        780,
        385,
        beside=True,
        labels={
            "K1": "charged cylinder, 6 nm long",
            "P": "longer pore, 13 nm",
            "none": "no stabilisation",
            "slcw": "streamline and crosswind terms",
            "over_C+": "the diagonal law",
            "C+": "diagonal law",
            "S": "coupled law",
            "axis": "seconds for one solver step",
            "first": "registered",
            "checked": "A",
        },
        state={"over": "A"},
    ),
    "5b-08": None,
    "5c-01": Visual("D5c-01", 1184, 410),
    "5c-02": Visual("D5c-02", 1184, 385),
    "5c-03": Visual(
        "S5c-1",
        1184,
        420,
        labels={
            "species": "added species, on Spike 5a's cylinder",
            "working": "working mesh",
            "level4": "finest mesh",
            "umfpack": "direct solver",
            "split": "iterative solver",
            "label": 15,
            "bound": "limit",
            "key": {
                "umfpack": "median, direct solver",
                "split": "median, iterative solver",
                "bound": "limit",
            },
            "status": "registered; the iterative solver's ratios have no limit",
            "notes": [
                "mesh: the grid of triangles on which the model is solved",
                "the test judges the median; a quartile's line may cross a limit",
            ],
            "thin": None,
        },
        state={"part": "species"},
    ),
    "5c-04": None,
    "5c-05": Visual("D5c-05", 1184, 400),
    "5c-06": Visual("D5c-06", 1184, 370),
    "5c-07": Visual(
        "A5c-1",
        780,
        478,
        beside=True,
        labels={
            "Bf": "shortcut: two equations (the model judged)",
            "s=1": "four reacting species, published rate",
            "swept": "Voltage",
            "steps": "solver steps",
            "pH": "pH along the pore's axis",
            "gap": "pH less the shortcut's",
            "axis": "position along the axis, nm",
        },
    ),
    "5c-08": None,
    "5c-09": Visual("D5c-09", 1184, 400),
    "5c-10": Visual(
        "S5c-1",
        780,
        520,
        beside=True,
        labels={
            "consistent": "the consistent model's step",
            "A": "over v1",
            "B": "over v1 with its own dielectric forces switched on",
            "cylinder": {
                "working": "cylinder, working mesh",
                "level4": "cylinder, finest mesh",
                "clya": "ClyA, a protein pore",
            },
            "label": 12.4,
            "bound": "limit",
            "key": {"umfpack": "median", "bound": "limit"},
            "status": "registered",
            "notes": ["the test judges the median; a quartile's line may cross a limit"],
            "thin": (
                "The consistent model's step over v1's on the cylinder's working mesh is {here} "
                "here and {check} by the independent check, against the limit of {bound}: the "
                "margin is thin"
            ),
        },
        state={"part": "consistent"},
    ),
    "5c-11": None,
    "C-01": Visual("DC-01", 384, 470),
    "C-02": Visual("DC-02", 384, 470),
    "C-03": None,
    "C-04": None,
}
"""The slides that are built, in no order; the deck's order is the storyboard's."""
