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
        "Each stage of a calculation, such as the mesh, saves its result as an artefact. An "
        "artefact is identified by the inputs and settings that made it, so an unchanged stage is "
        "not computed again.",
        "FR-27",
    ),
    Term(
        "Blocked",
        "A build that a check stopped, or a value that a field does not accept. The message gives "
        "the rule, the value, its place in the case file and what to change.",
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
        "A filled diamond marks a value that differs from its default. An outlined diamond marks "
        "a value that the study sets in place of the model's.",
        "WB-28",
    ),
    Term(
        "Changed setting",
        "A setting that differs from its validated default. The manifest of every result records "
        "it.",
        "FR-25",
    ),
    Term(
        "Cis and trans",
        "The two sides of the membrane. Cis is the side that the +z axis points to, and trans is "
        "the other. A prepared structure records which end of the pore faces cis.",
        "§5.2; WB-40",
    ),
    Term(
        "Comparison",
        "Two runs drawn on one colour scale, either mirrored, side by side or as their "
        "difference. A comparison is one Data node in the tree of results.",
        "WB-04, WB-54, WB-63",
    ),
    Term(
        "Concentration driver",
        "The corrections to the electrolyte depend on the local concentration. The concentration "
        "driver is the measure that they use: the average concentration of the ions or the ionic "
        "strength.",
        "PHY-01",
        _ELECTROLYTE,
    ),
    Term(
        "Continuation",
        "The full problem can be too difficult to solve in one step. Continuation starts from an "
        "easier problem and approaches the full one in continuation steps. Each step starts from "
        "the solution of the previous one.",
        "WB-23",
        "guide/running/#continuation-ladder",
    ),
    Term(
        "Continuation step",
        "One step of the continuation, from an easier problem to the one you asked for. The "
        'progress of a run is shown as "continuation step x of N".',
        "WB-23",
    ),
    Term(
        "Continuum model",
        "A library item made in the Meso and Continuum suites. It contains the region, the mesh, "
        "and the pore's outline and charge, which come from a molecular model.",
        "WB-11, WB-34, WB-41, WB-43",
    ),
    Term(
        "Correction",
        "The properties of an electrolyte change with the ion concentration, and some also change "
        "near a wall. A correction is the factor that describes this. Its Bulk part depends on "
        "the local concentration, and its Wall part on the distance to the wall.",
        "PHY-10, PHY-11",
        _ELECTROLYTE,
    ),
    Term(
        "Data node",
        "A node in the tree of results that names what a plot group draws. It can be a run, the "
        "runs of a sweep, two compared runs or a revolution around the axis.",
        "WB-54",
    ),
    Term(
        "Default mesh sizes",
        "The element sizes that a generated mesh uses where you enter none. Global "
        f"{SIZES.global_nm:g} nm, protein {SIZES.protein_nm:g} nm, electrolyte "
        f"{SIZES.electrolyte_nm:g} nm, outer boundary {SIZES.arc_nm:g} nm and axis in the pore "
        f"{SIZES.axis_in_pore_nm:g} nm. The wall size is a fifth of the Debye length, at most "
        "0.05 nm. The size scale multiplies each of them.",
        "WB-41",
    ),
    Term(
        "Deployed charge",
        "The charges of the protein belong to its atoms, but the solver needs them on the mesh. "
        "The deployed charge is the result of that transfer: one average value for each mesh "
        "element, weighted by the distance to the pore axis. The transfer conserves the charge of "
        "each atom.",
        "PHY-16, PHY-18",
    ),
    Term(
        "Dielectric transition width",
        "The protein and the water have different permittivities. The transition width is the "
        "distance over which the permittivity goes from one value to the other. At 0, it changes "
        "in one step at the protein's outline.",
        "PHY-20",
        _INTERFACE,
    ),
    Term(
        "Distance limit",
        "Some corrections depend on the distance to the nearest wall. This distance is computed "
        "up to the limit. Every point that is further away uses the limit itself.",
        "PHY-02",
        _ELECTROLYTE,
    ),
    Term(
        "Exposed value",
        "A model can expose some of its values, such as the concentration and the bias of a "
        "physics model. Each has a name, a unit, a range and a default. The Study suite lists "
        "these values first, so that you can change them there.",
        "WB-35",
    ),
    Term(
        "Force field",
        "The set of charges and radii for the atoms. Each atom takes its charge and radius by its "
        "residue and its name.",
        "§5.3.1",
        _PROTONATION,
    ),
    Term(
        "Gamma",
        "The equations are solved on small triangles, and their shape affects the accuracy of the "
        r"result. Gamma rates that shape: $\gamma = 2 r_{\mathrm{in}} / r_{\mathrm{circ}}$, the "
        "radii of the inscribed and circumscribed circles. It is 1 for an equilateral triangle "
        "and near 0 for a flat one, so higher is better.",
        "WB-41",
    ),
    Term(
        "Grid spacing",
        "The distance between the points at which the density is computed.",
        "§5.3.1",
        _DENSITY,
    ),
    Term(
        "Grounded side",
        "The reservoir that is kept at 0 V. The bias is the potential of the other reservoir.",
        "PHY-09",
        "guide/workbench/physics/#conditions-variable-names-and-exposed-values",
    ),
    Term(
        "Ion-exclusion offset",
        "The pore can have a shell on its surface that ions do not enter. The offset is the width "
        "of this shell. At 0, there is no shell.",
        "§5.2.1",
        _INTERFACE,
    ),
    Term(
        "Isolevel",
        "The outline of the pore is drawn where the density of the atoms has one chosen value, "
        "the isolevel. It is above 0 and below 1. A higher isolevel gives a thinner wall and a "
        "wider lumen.",
        "§5.2.1",
        _CONTOUR,
    ),
    Term(
        "Kernel sharpness",
        "Each atom is smeared into a Gaussian. The kernel sharpness sets the kernel width of that "
        "Gaussian: the sharpness times the radius of the atom. This holds for the density and for "
        "the charge.",
        "PHY-16",
        _DENSITY,
    ),
    Term(
        "Kernel width",
        "Each atom is smeared into a Gaussian, and the kernel width is the width of that "
        "Gaussian. A distance in kernel widths is the distance to an atom divided by the width of "
        "that atom.",
        "PHY-16",
    ),
    Term(
        "Later phase",
        "A tool that is planned but does not work yet. It shows a banner and has no working "
        "controls.",
        "S7",
    ),
    Term("Library", "The project's models and studies, each reused without being rebuilt."),
    Term("Live link", "Two linked views share their selection until you unlink them.", "S6; WB-06"),
    Term(
        "Log concentrations",
        "Solves for the logarithm of each concentration, which reduces the false flow that a "
        "solution shows in water at rest. By default, it is on where the flow is solved. The "
        "exceptions are the stabilisation of Willems 2020 and settings that do not support it, "
        "such as Dielectric forces.",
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
        "The suite between Molecular and Continuum. It derives the pore and the charge of a "
        "continuum model from its molecular model, and shows them beside the molecule. It adds no "
        "kind of model.",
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
        "Most points of a sweep start from the solution of a neighbouring point. The origin is "
        "the value of an axis where this begins, and its points run first. Every other point "
        "starts from its neighbour one step nearer the origin.",
        "NUM-18",
    ),
    Term(
        "Outline smoothing",
        "The outline is traced on a grid, so it has small steps. Taubin smoothing removes these "
        "steps and keeps the area that the outline encloses.",
        "§5.2.1",
        _CONTOUR,
    ),
    Term(
        "Outline spline",
        "The simplified outline is made of straight edges, which leave corners where they meet. "
        "With Spline on, short equal edges along a smooth curve replace them, so the corners are "
        "much gentler. Off is the default, and the mesh has more elements when it is on.",
        "§5.2.1; RUL-P12.1-9",
        _CONTOUR,
    ),
    Term(
        "Outline tolerance",
        "The smoothed outline is simplified to fewer vertices. The tolerance is the largest "
        "distance between the simplified outline and the smoothed one. A larger tolerance leaves "
        "fewer vertices.",
        "§5.2.1",
        _CONTOUR,
    ),
    Term(
        "Override",
        "A value that a study uses instead of the one in its model, for example in a sweep. Any "
        "value of the study's models can be overridden, and the manifest records both values. A "
        "value equal to the model's does not count as an override.",
        "WB-16, WB-35; FR-39; §8.2.31 AG12",
    ),
    Term(
        "Physics model",
        "A library item made in the Physics suite. It contains the equations, the electrolyte, "
        "the boundary conditions and the discretisation, and can be used for different pores.",
        "WB-34",
    ),
    Term(
        "pKa",
        "The pH at which a titratable group has its proton half of the time. Below it, the group "
        "mostly has its proton. Above it, the group mostly does not.",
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
        "The rotational symmetry of the pore. Cn means that n identical chains are arranged "
        "around one axis, so that a rotation puts each chain on the next.",
        "FR-01; WB-40",
        "guide/structures/#chains-and-symmetry-checks",
    ),
    Term(
        "Project",
        "The folder that contains the library, the runs, the storage folder and the project file.",
        "S11",
    ),
    Term(
        "Quality check",
        "A check that the mesh must pass before it is used. SICN and gamma measure the shape of "
        "its triangles, and each must be above a minimum.",
        "NUM-14",
    ),
    Term(
        "Queue",
        "The list of builds and runs that are waiting, running or finished. It is always on "
        "screen.",
        "WB-02, WB-03",
    ),
    Term(
        "Registration residues",
        "The registration residues set where the pore is in the membrane. You give the first and "
        "the last residue of a range. The centre of its C-alpha atoms is then placed on the axis, "
        "at the height of the membrane.",
        "WB-40",
        "guide/structures/#preparing-a-structure-beforehand",
    ),
    Term(
        "Resolved case file",
        "The complete case file of one run, with every value from the study and its models. It is "
        "saved with the run's manifest.",
        "FR-25",
    ),
    Term(
        "Sample",
        "Points of a sweep that are drawn at random from a range for each value, with a Latin "
        "hypercube or a Sobol sequence. Every point starts from scratch, so all of them can run "
        "at once.",
        "FR-24; RUL-8.29-1",
    ),
    Term("Schematic", "A drawing that shows where a field is, not its values."),
    Term(
        "Seed",
        "The whole number that a random sample is drawn from. The same seed, number of points and "
        "ranges give the same points again.",
        "FR-25",
    ),
    Term(
        "SICN",
        "The equations are solved on small triangles, and their shape affects the accuracy of the "
        "result. SICN, the signed inverse condition number, rates that shape as 4√3 times the "
        "area divided by the sum of the squared sides. It is 1 for an equilateral triangle, 0 for "
        "a flat one and negative for one that is turned over.",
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
        "The atoms that the density is made from. They are either the protonated atoms, with "
        "their hydrogens, or the atoms of the file as loaded.",
        "§5.3.1",
        _DENSITY,
    ),
    Term(
        "Stabilisation",
        "On a coarse mesh, a solution can have false oscillations. Stabilisation adds terms to "
        "the equations to reduce them. These terms can change a result, and the validated default "
        "has none.",
        "§6.4",
        "guide/stabilisation/",
    ),
    Term(
        "Step-by-step guide",
        "Takes you through each step of a calculation, from a structure to a conductance.",
        "WB-08",
    ),
    Term(
        "Steric flux",
        "Ions have a size, so there is a limit to how closely they can be packed. The steric flux "
        "is the part of each ion's flux that keeps them within that limit.",
        "PHY-05",
        _ELECTROLYTE,
    ),
    Term(
        "Store",
        "The storage folder, where the project keeps its stored results so that they can be used "
        "again.",
    ),
    Term(
        "Study",
        "A study combines one molecular, one continuum and one physics model, with its own "
        "overrides and sweep. You set it up and run it in the Study suite.",
        "WB-11, WB-29, WB-34",
    ),
    Term(
        "Suite",
        "One of the six parts of nanopnp: Molecular, Meso, Continuum and Physics, which "
        "build models, and Study and Analysis, which use them.",
        "WB-02, WB-29, WB-34, WB-43",
    ),
    Term(
        "Sweep",
        "A study that is run for lists of values. Each point sets one or more values of the study "
        "and is a separate run in the queue.",
        "WB-46",
    ),
    Term(
        "Titration",
        "Some groups of a protein gain or lose a proton depending on the pH. Titration gives each "
        "of them the charge state that follows from its pKa at the pH of the case. It is done when "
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
        "A name that a study gives to a value or an expression, with its unit. A value of the "
        "case can be set to it, and a sweep can vary it.",
        "WB-46",
    ),
    Term(
        "Variant",
        "A model derived from a parent model and shown as its differences from it, such as one "
        "residue with a changed charge.",
        "WB-04",
    ),
    Term(
        "Wave",
        "The points of a sweep that start together. After the first wave, each point starts from "
        "the solution of a point in the previous wave. A wave therefore starts only when the "
        "previous one has finished.",
        "WB-46",
    ),
)
"""Each term, in alphabetical order; a term's id is unique."""


def _drawn(formula: re.Match[str]) -> str:
    # The documentation's site draws no mathematics, so the few commands of a meaning's formulas
    # are written in its Markdown, as `web/src/frame/Term.tsx` writes them in a hover title.
    text = formula[1].replace(r"\gamma", "\u03b3")
    text = re.sub(r"\\mathrm\{([^{}]*)\}", r"\1", text)
    return re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", text)


def markdown_table() -> str:
    """Return the glossary as the design document's table, each meaning with its sources."""
    rows = ["| Term | Meaning |", "|---|---|"]
    for term in GLOSSARY:
        meaning = re.sub(r"\$([^$]+)\$", _drawn, term.meaning.removesuffix("."))
        sources = f" ({term.sources})" if term.sources else ""
        rows.append(f"| {term.name} | {meaning}{sources} |")
    return "\n".join(rows)
