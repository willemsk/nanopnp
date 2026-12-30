"""The workbench's glossary: each term's one meaning, which the workbench and its design show."""

from __future__ import annotations

import re
from dataclasses import dataclass

from nanopnp.mesh.sizing import SIZES

__all__ = ["GLOSSARY", "MARKER", "Term", "markdown_table", "slug"]

MARKER = "<!-- glossary: nanopnp.gui.web.glossary -->"
"""The line of ``docs/design/workbench.md`` that the documentation build replaces with the table."""


def slug(name: str) -> str:
    """Return a term's id: its name in lower case, each run of other characters a hyphen."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


@dataclass(frozen=True)
class Term:
    """One term: its id, which a marker on screen names, its name, its meaning and its sources."""

    name: str
    meaning: str
    sources: str = ""
    """The rulings and requirements behind the meaning, shown in the design document alone."""
    page: str = ""
    """The documentation's section on it, as ``guide/geometry/#stage-4-contour-extraction``, to
    which a form's label that names the term leads; empty where no label does."""

    @property
    def id(self) -> str:
        """The term's id, its name's slug."""
        return slug(self.name)


# The sections of the guide that more than one term leads to.
_DENSITY = "guide/geometry/#stage-2-3d-density-map"
_CONTOUR = "guide/geometry/#stage-4-contour-extraction"
_PROTONATION = "guide/charge/#protonation"
_INTERFACE = "guide/charge/#the-two-fr-15-switches"
_ELECTROLYTE = "guide/workbench/physics/#electrolyte"

GLOSSARY: tuple[Term, ...] = (
    Term(
        "Artefact",
        "What a stage writes: typed, stored, keyed by the hash of its inputs and settings.",
        "FR-27",
    ),
    Term(
        "Blocked",
        "A build a check stops, or a value the library declines at its field. It is shown with "
        "the rule, the value, the case path and a remedy.",
        "WB-12, WB-40",
    ),
    Term(
        "Case file",
        "One complete description of a run. The command line runs it, and any run can be repeated "
        "from it.",
        "`nanopnp/case`",
    ),
    Term(
        "Changed mark",
        "A filled diamond on a value set away from its default, and an outlined one on a study's "
        "override.",
        "WB-28",
    ),
    Term(
        "Changed setting",
        "A setting away from its validated default, recorded in every result's manifest.",
        "FR-25",
    ),
    Term(
        "Cis and trans",
        "The two sides of the membrane: cis the side the +z axis points to, trans the other. A "
        "prepared structure names which end of the pore faces cis.",
        "§5.2; WB-40",
    ),
    Term(
        "Comparison",
        "Two runs as one Data node of the tree of results, on one colour scale. They are "
        "drawn mirrored, side by side or as their difference.",
        "WB-04, WB-54, WB-63",
    ),
    Term(
        "Concentration driver",
        "Which local concentration the corrections follow: the ions' average or the ionic "
        "strength.",
        "PHY-01",
        _ELECTROLYTE,
    ),
    Term(
        "Continuation",
        "How a solve reaches the problem asked for: rung by rung from an easy one, each rung "
        "starting from the solution of the one before.",
        "WB-23",
        "guide/running/#continuation-ladder",
    ),
    Term(
        "Continuum model",
        "A library item built in the Meso and Continuum suites: the pore's outline and charge "
        "drawn from a molecular model, the region and the mesh.",
        "WB-11, WB-34, WB-41, WB-43",
    ),
    Term(
        "Correction",
        "A factor on a property of the electrolyte that follows the local concentration "
        "(Bulk) and, for some, the distance to a wall (Wall).",
        "PHY-10, PHY-11",
        _ELECTROLYTE,
    ),
    Term(
        "Data node",
        "A node of the tree of results naming what a plot group draws. It is a run, a sweep's "
        "runs, two runs compared or a revolution about the axis.",
        "WB-54",
    ),
    Term(
        "Default mesh sizes",
        "The element size each part of a generated mesh takes when none is typed. Global "
        f"{SIZES.global_nm:g} nm, protein {SIZES.protein_nm:g} nm, electrolyte "
        f"{SIZES.electrolyte_nm:g} nm, the reservoir's arc {SIZES.arc_nm:g} nm and the pore's axis "
        f"{SIZES.axis_in_pore_nm:g} nm. The wall takes a fifth of the Debye length, at most "
        "0.05 nm. The size scale multiplies each.",
        "WB-41",
    ),
    Term(
        "Deployed charge",
        "The fixed charge as the solve reads it: deposited onto the mesh's elements, one "
        "r-weighted mean per element, each atom's charge kept.",
        "PHY-16, PHY-18",
    ),
    Term(
        "Dielectric transition width",
        "The distance over which the permittivity goes from the protein's to the water's. "
        "At 0 it steps at the outline.",
        "PHY-20",
        _INTERFACE,
    ),
    Term(
        "Distance cap",
        "The wall distance is computed up to this value and held at it beyond.",
        "PHY-02",
        _ELECTROLYTE,
    ),
    Term(
        "Exposed value",
        "A value a model declares for the other suites, with its name, unit, range and default, "
        "such as a physics model's concentration and bias. The Study suite lists it first.",
        "WB-35",
    ),
    Term(
        "Force field",
        "The set of charges and radii that each atom takes by its residue and its name.",
        "§5.3.1",
        _PROTONATION,
    ),
    Term(
        "Gamma",
        "A mesh triangle's quality: twice its inscribed circle's radius over its circumscribed "
        "circle's, 1 for an equilateral triangle and near 0 for a flat one.",
        "WB-41",
    ),
    Term(
        "Gate",
        "A check a stage passes before its artefact is used, such as the orientation gate or the "
        "mesh's quality gate.",
    ),
    Term(
        "Grid spacing",
        "The distance between the points at which the density is computed.",
        "§5.3.1",
        _DENSITY,
    ),
    Term(
        "Grounded side",
        "The reservoir held at 0 V. The bias is the potential of the other one.",
        "PHY-09",
        "guide/workbench/physics/#conditions-variable-names-and-exposed-values",
    ),
    Term(
        "Ion-exclusion offset",
        "The width of a shell on the pore's surface that ions do not enter. At 0 there is none.",
        "§5.2.1",
        _INTERFACE,
    ),
    Term(
        "Isolevel",
        "The density at which the pore's outline is drawn, above 0 and below 1. A higher "
        "level gives a thinner wall and a wider lumen.",
        "§5.2.1",
        _CONTOUR,
    ),
    Term(
        "Kernel sharpness",
        "The factor that sets each atom's kernel width from its radius. The width is the "
        "sharpness times the radius, for the density and for the charge alike.",
        "PHY-16",
        _DENSITY,
    ),
    Term(
        "Kernel width",
        "The width of the Gaussian an atom is smeared with. A distance in kernel widths is a "
        "distance over the width of the atom it is measured to.",
        "PHY-16",
    ),
    Term(
        "Later phase",
        "A tool drawn with its banner and no working control: designed, not built yet.",
        "S7",
    ),
    Term("Library", "The project's models and studies, each reused without being rebuilt."),
    Term("Live link", "Two views that select together until unlinked.", "S6; WB-06"),
    Term(
        "Log concentrations",
        "Solves for the logarithm of each concentration, which keeps the false flow of water at "
        "rest small. Left unset, it is on with the flow, except under the stabilisation of "
        "Willems 2020 and beside a setting that refuses it.",
        "NUM-02",
        "guide/case-files/#log-concentrations",
    ),
    Term(
        "Mesher",
        "The program that makes the mesh's triangles.",
        "CON-10, ADR-002",
        "guide/meshes/#choosing-the-mesher-of-a-generated-mesh",
    ),
    Term(
        "Meso",
        "The suite between Molecular and Continuum that draws a continuum model's pore and charge "
        "from the molecular model it is built over, beside the molecule. It adds no kind of model.",
        "WB-43",
    ),
    Term(
        "Molecular model",
        "A library item built in the Molecular suite: the prepared structure, its ensemble and "
        "protonation.",
        "WB-11",
    ),
    Term(
        "Origin",
        "The value of a sweep's axis where the warm starts begin. The points there run first. "
        "Each other point starts from the solution of its neighbour one step nearer the origin.",
        "NUM-18",
    ),
    Term(
        "Outline smoothing",
        "Taubin smoothing takes the grid's steps out of the outline and keeps the area it "
        "encloses.",
        "§5.2.1",
        _CONTOUR,
    ),
    Term(
        "Outline tolerance",
        "How far the simplified outline can lie from the smoothed one. A larger one leaves "
        "fewer vertices.",
        "§5.2.1",
        _CONTOUR,
    ),
    Term(
        "Override",
        "A value a study sets in place of a named model's, for a sweep or a ramp. It can be any "
        "value of the models it names, their exposed values first. It is recorded in the manifest "
        "beside the model's value, and a value equal to the model's is none.",
        "WB-16, WB-35; FR-39; §8.2.31 AG12",
    ),
    Term(
        "Physics model",
        "A library item built in the Physics suite: the equations chosen from the registry, the "
        "electrolyte, the boundary conditions and their discretisation, reused across pores.",
        "WB-34",
    ),
    Term(
        "pKa",
        "The pH at which a titratable group holds its proton half the time: below it the group "
        "mostly holds it, above it mostly not.",
        "WB-40",
    ),
    Term(
        "Plot group",
        "A node of the tree of results that draws one view of its data. The view is a 2D map "
        "with its layers, a 1D plot or a 3D revolution.",
        "WB-54, WB-56",
    ),
    Term(
        "Point group",
        "The pore's rotational symmetry: Cn for n identical chains turned into one another about "
        "one axis.",
        "FR-01; WB-40",
        "guide/structures/#chains-and-symmetry-checks",
    ),
    Term(
        "Project",
        "The folder that holds the library, the runs, the store and the project file.",
        "S11",
    ),
    Term(
        "Queue", "The builds and runs waiting, running and done, always on screen.", "WB-02, WB-03"
    ),
    Term(
        "Registration residues",
        "The first and last residue whose C-alpha atoms the prepared structure centres on the "
        "axis, at the membrane's height.",
        "WB-40",
        "guide/structures/#preparing-a-structure-beforehand",
    ),
    Term(
        "Resolved case file",
        "The one complete case file a study's run resolves to, written with its manifest.",
        "FR-25",
    ),
    Term("Route", "A guided path through the suites, a layer over them.", "WB-08"),
    Term(
        "Rung",
        "One step of the continuation ladder, from an easy problem to the one asked for. A run "
        'shows "rung x of N".',
        "WB-23",
    ),
    Term(
        "Sample",
        "Points of a sweep drawn at random over a range per value, by a Latin hypercube or a "
        "Sobol sequence. Each point starts from scratch, and all can run at once.",
        "FR-24; RUL-8.29-1",
    ),
    Term("Schematic", "A drawing that shows where a field lies, not its values."),
    Term(
        "Seed",
        "The whole number a random sample is drawn from: the same seed, count and ranges give the "
        "same points again.",
        "FR-25",
    ),
    Term(
        "SICN",
        "A mesh triangle's quality, its signed inverse condition number. It is 4√3 times the area "
        "over the sum of the sides squared. It is 1 for an equilateral triangle, 0 for a flat one "
        "and negative for one turned over.",
        "WB-41",
    ),
    Term(
        "Size scale",
        "A factor on every size of the mesh: 2 doubles them, and 0.5 halves them.",
        "WB-41",
        "guide/meshes/#customising-mesh-sizes-for-protein-pores",
    ),
    Term(
        "Smeared atoms",
        "The atoms that make the density: the protonated ones, hydrogens included, or those "
        "of the file as loaded.",
        "§5.3.1",
        _DENSITY,
    ),
    Term(
        "Stabilisation",
        "Terms added to the equations against the wiggles of a coarse mesh. They can change "
        "a result, and the validated default has none.",
        "§6.4",
        "guide/stabilisation/",
    ),
    Term(
        "Steric flux",
        "A part of each ion's flux that stops ions from crowding closer than their size allows.",
        "PHY-05",
        _ELECTROLYTE,
    ),
    Term("Store", "Where artefacts are kept, keyed by their hash."),
    Term(
        "Study",
        "A Study-suite item pairing one molecular, one continuum and one physics model with its "
        "overrides and sweep, and running it.",
        "WB-11, WB-29, WB-34",
    ),
    Term(
        "Suite",
        "One of the six parts of the workbench: Molecular, Meso, Continuum and Physics, which "
        "build models, and Study and Analysis, which use them.",
        "WB-02, WB-29, WB-34, WB-43",
    ),
    Term(
        "Sweep",
        "A study run over lists of values. Each point sets one value or more of the study and "
        "is a run of its own in the queue.",
        "WB-46",
    ),
    Term(
        "Titration",
        "The charge state each titratable group takes at the case's pH, set from its pKa when "
        "the molecular model is built.",
        "WB-40",
        _PROTONATION,
    ),
    Term("Tool", "One task in a suite, with its settings docked beside its live view.", "WB-07"),
    Term(
        "Tree of results",
        "The Analysis suite's one tool: Data, Definitions, Probes and cuts, Quantities and Plot "
        "groups, saved in results.yaml.",
        "WB-54, WB-60",
    ),
    Term(
        "Variable",
        "A name a study defines with a value or an expression and its unit. A value of the case "
        "can be set to it, and a sweep can vary it.",
        "WB-46",
    ),
    Term(
        "Variant",
        "A model derived from a parent and shown as its difference from it, such as a residue's "
        "charge changed.",
        "WB-04",
    ),
    Term(
        "Wave",
        "The points of a sweep that start together. A point starts from the solution of a point "
        "in the wave before it, so it waits for that wave.",
        "WB-46",
    ),
)
"""Each term, in alphabetical order; a term's id is unique."""


def markdown_table() -> str:
    """Return the glossary as the design document's table, each meaning with its sources."""
    rows = ["| Term | Meaning |", "|---|---|"]
    for term in GLOSSARY:
        meaning = term.meaning.removesuffix(".")
        sources = f" ({term.sources})" if term.sources else ""
        rows.append(f"| {term.name} | {meaning}{sources} |")
    return "\n".join(rows)
