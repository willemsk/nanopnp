"""Each case value a suite's tool sets, by path: its label, its kind, its unit and its hint."""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass, replace
from functools import cache
from typing import TYPE_CHECKING, Literal

from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.numbers import si_unit, typeset
from nanopnp.gui.web.screens import CORRECTED
from nanopnp.io.case_paths import SEQUENCE_INDEX, case_fields
from nanopnp.io.unknowns import CONCENTRATION_ORDER, POTENTIAL_ORDER

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look

__all__ = [
    "FIELDS",
    "NAMED",
    "OUTPUTS",
    "UNITS",
    "Field",
    "bare",
    "keeps_unit",
    "label_of",
    "labelled",
    "output_label",
    "plain",
    "term_of",
    "uncited",
    "value_in",
]

UNITS = {
    "molar": "M",
    "volt": "V",
    "kelvin": "K",
    "nanometre": "nm",
    "nanometer": "nm",
    "dimensionless": "",
    "elementary_charge": "e",
    "nanosecond": "ns",
    "coulomb / meter ** 2": "C m⁻²",
}
"""The symbol the panes write for each unit an exposed value names in words; none for a ratio."""


@dataclass(frozen=True)
class Field:
    """How a tool's pane shows one case value.

    Parameters
    ----------
    kind
        ``text``, ``number``, ``choice`` among the values the schema accepts at the path,
        ``chains``, a pick among the structure file's chains that also takes a typed group,
        ``list``, which the pane shows and a tool of its own edits, ``switch``, on or off,
        ``materials``, a number per material the pane's ``solids`` names, or ``several``, any
        of the values the schema accepts at the path.
    hint
        What the case value stands for where it is unset, in sight under its box.
    help
        What the field takes, behind its (i) symbol.
    """

    label: str
    kind: Literal[
        "text", "number", "choice", "chains", "list", "switch", "materials", "several"
    ] = "text"
    unit: str = ""
    hint: str = ""
    help: str = ""


FIELDS: dict[str, Field] = {
    "structure.source.path": Field("Structure file", help="A PDB or mmCIF file."),
    "structure.source.chains": Field("Chains", "chains", hint="all"),
    "structure.symmetry.point_group": Field("Point group"),
    "structure.symmetry.axis": Field("Axis", "choice"),
    "structure.ensemble.trajectory": Field("Trajectory", hint="None: the file's models"),
    "structure.ensemble.frames.count": Field("Frames kept", "number"),
    "structure.ensemble.frames.last_ns": Field("Time window", "number", unit="ns"),
    "charge.ph": Field("pH", "number"),
    "charge.forcefield": Field("Force field", "choice"),
    "charge.titration": Field("Titration", "choice"),
    "charge.edits": Field("Residue edits", "list"),
    "geometry.density.grid_spacing_nm": Field("Grid spacing", "number", unit="nm"),
    "geometry.density.sharpness": Field("Kernel sharpness", "number"),
    "geometry.density.atoms": Field("Atoms smeared", "choice"),
    "geometry.contour.isolevel": Field("Isolevel", "number"),
    "geometry.contour.smoothing": Field("Smoothing", "choice"),
    "geometry.contour.spline": Field("Spline", "switch"),
    "geometry.contour.simplify_tol_nm": Field("Tolerance", "number", unit="nm"),
    "geometry.membrane.thickness_nm": Field("Membrane thickness", "number", unit="nm"),
    "geometry.membrane.centre_z_nm": Field("Membrane centre, z", "number", unit="nm"),
    "geometry.reservoir.radius_nm": Field("Reservoir radius", "number", unit="nm"),
    "charge.exclusion_offset_nm": Field("Ion-exclusion offset", "number", unit="nm"),
    "charge.dielectric_transition_nm": Field("Dielectric transition width", "number", unit="nm"),
    "geometry.pore.radius_nm": Field("Pore radius", "number", unit="nm"),
    "numerics.mesh.backend": Field("Mesher", "choice"),
    "numerics.mesh.size_scale": Field("Size scale", "number"),
    "numerics.mesh.maxh_nm": Field("Global size", "number", unit="nm", hint="default size"),
    "numerics.mesh.sizes.protein_nm": Field("Protein", "number", unit="nm", hint="default size"),
    "numerics.mesh.sizes.electrolyte_nm": Field(
        "Electrolyte", "number", unit="nm", hint="default size"
    ),
    "numerics.mesh.sizes.arc_nm": Field("Outer boundary", "number", unit="nm", hint="default size"),
    "numerics.mesh.sizes.axis_in_pore_nm": Field(
        "Axis in the pore", "number", unit="nm", hint="default size"
    ),
    "numerics.mesh.wall_h_nm": Field("Wall", "number", unit="nm", hint="auto"),
    "physics.model": Field("Model", "choice"),
    "physics.terms": Field("Terms", "list"),
    "physics.flow": Field("Flow", "switch"),
    "physics.migration": Field("Migration", "switch"),
    "physics.variable_density": Field("Variable density", "switch"),
    "physics.inertia": Field("Inertia", "switch"),
    "physics.density_continuity": Field("Density continuity", "switch"),
    "physics.dielectric_gradient_forces": Field("Dielectric forces", "switch"),
    "numerics.log_variables": Field("Log concentrations", "switch"),
    "numerics.elements.phi": Field("Potential, φ", "choice"),
    "numerics.elements.c": Field("Concentrations, c", "choice"),
    "numerics.elements.u": Field("Velocity, u", "choice"),
    "numerics.elements.p": Field("Pressure, p", "choice"),
    "numerics.stabilisation": Field("Stabilisation", "choice"),
    "electrolyte.parameters": Field("Parameter set", "choice"),
    "electrolyte.species": Field("Ions", "list"),
    "electrolyte.concentration_M": Field("Concentration", "number", unit="M"),
    "electrolyte.trans_concentration_M": Field(
        "Trans concentration", "number", unit="M", hint="the cis value"
    ),
    "electrolyte.temperature_K": Field("Temperature", "number", unit="K"),
    "electrolyte.driver": Field("Driver", "choice"),
    **{
        f"electrolyte.corrections.{name}.{part}": Field(
            f"{name.capitalize()}{'' if part == 'model' else ', ' + part}",
            "choice" if part == "model" else "switch",
        )
        for name in CORRECTED
        for part in ("model", "concentration", "wall")
    },
    "electrolyte.corrections.steric.model": Field("Steric flux", "choice"),
    "electrolyte.corrections.steric.a_ion_nm": Field(
        "Ion diameter", "number", unit="nm", hint="default"
    ),
    "electrolyte.corrections.steric.a_water_nm": Field(
        "Water diameter", "number", unit="nm", hint="default"
    ),
    "numerics.wall_distance.sources": Field(
        "Wall boundaries", help="Enter the word wall, or boundary names separated by |."
    ),
    "numerics.wall_distance.max_distance_nm": Field("Distance limit", "number", unit="nm"),
    "boundary_conditions.bias_V": Field("Bias", "number", unit="V"),
    "boundary_conditions.ground": Field("Grounded side", "choice"),
    "boundary_conditions.walls.ion_flux": Field("Ion flux at walls", "choice"),
    "boundary_conditions.walls.slip": Field("Flow at walls", "choice"),
    "boundary_conditions.wall_charge_C_m2": Field("Wall charge", "number", unit="C m⁻²"),
    "physics.solid_permittivities": Field("Solid permittivities", "materials"),
    "physics.names": Field("Variable names", "list"),
    "models.molecular": Field("Molecular model", "choice"),
    "models.continuum": Field("Continuum model", "choice"),
    "models.physics": Field("Physics model", "choice"),
    "outputs": Field("Outputs", "several"),
    "numerics.continuation": Field("Continuation", "choice"),
}
"""Every value a suite's tool sets, by case path."""

_TERMS = {
    "structure.symmetry.point_group": "point-group",
    "charge.forcefield": "force-field",
    "charge.titration": "titration",
    "charge.exclusion_offset_nm": "ion-exclusion-offset",
    "charge.dielectric_transition_nm": "dielectric-transition-width",
    "geometry.density.grid_spacing_nm": "grid-spacing",
    "geometry.density.sharpness": "kernel-sharpness",
    "geometry.density.atoms": "smeared-atoms",
    "geometry.contour.isolevel": "isolevel",
    "geometry.contour.smoothing": "outline-smoothing",
    "geometry.contour.spline": "outline-spline",
    "geometry.contour.simplify_tol_nm": "outline-tolerance",
    "numerics.mesh.backend": "mesher",
    "numerics.mesh.size_scale": "size-scale",
    "numerics.stabilisation": "stabilisation",
    "numerics.log_variables": "log-concentrations",
    "numerics.continuation": "continuation",
    "numerics.wall_distance.max_distance_nm": "distance-limit",
    "electrolyte.driver": "concentration-driver",
    **{f"electrolyte.corrections.{name}.model": "correction" for name in CORRECTED},
    "electrolyte.corrections.steric.model": "steric-flux",
    "boundary_conditions.ground": "grounded-side",
}
"""The glossary's term that a field's label names, by case path: only where the term's entry
explains what the label names, and not another word of its help."""

NAMED = {
    "geometry.analyte.shape": "Analyte shape",
    "geometry.analyte.a_nm": "Analyte semi-axis a",
    "geometry.analyte.b_nm": "Analyte semi-axis b",
    "geometry.analyte.z_nm": "Analyte centre, z",
    "geometry.analyte.charge_e": "Analyte charge",
    "geometry.pore.shape": "Pore shape",
    "charge.smearing.sharpness": "Smearing sharpness",
    "charge.smearing.grid_spacing_nm": "Smearing grid spacing",
    "charge.smearing.axis_cutoff_nm": "Smearing axis cut-off",
    "numerics.mesh.wall_for_concentration_M": "Wall size's concentration",
    "numerics.nonlinear.strategy": "Newton strategy",
    "numerics.nonlinear.damping": "Newton damping",
    "numerics.nonlinear.max_iter": "Newton steps at most",
    "numerics.nonlinear.rtol": "Newton relative tolerance",
    "numerics.linear.solver": "Linear solver",
}
"""The label of each case value no tool's field sets whose last part reads poorly as words."""

OUTPUTS = {"eof_rate": "Electro-osmotic flow rate", "pore_charge": "Ion charge in pore"}
"""The words of each output whose name reads poorly in words."""

ION_LEAVES = {"z": "charge number"}
"""An ion's values as words, by their leaf under ``electrolyte.species.<k>``."""

INPUT_BLOCKS = {
    "mesh": "Mesh",
    "charge": "Charge map",
    "charge.form": "Charge form",
    "eps_r": "Permittivity map",
    "profile": "Outline",
    "pqr": "PQR",
}
"""A supplied input's name, by its block under ``inputs``: the blocks share their leaves' names."""

INPUT_LEAVES = {
    "path": "file",
    "origin_nm": "origin",
    "spacing_nm": "spacing",
    "q_net_e": "net charge",
    "axis_cutoff_nm": "axis cut-off",
}
"""A supplied input's values as words, by their leaf."""

EDIT_LEAVES = {"charge_change_e": "charge change"}
"""A charge edit's values as words, by their leaf under ``charge.edits.<k>``; the unit's suffix
goes, as the field shows the unit beside its value."""


def label_of(path: str) -> str:
    """Return the label a case path is shown under: its field's, else its last part in words."""
    found = FIELDS.get(path)
    if found is not None:
        return found.label
    if path in NAMED:
        return NAMED[path]
    parent, _, last = path.rpartition(".")
    # A row of a table the forms set by key is labelled as its row's box is.
    if parent == "physics.names":
        return f"Name of {last}"
    held = FIELDS.get(parent)
    if held is not None and held.kind == "materials":
        return f"{held.label}, {last}"
    if path.startswith("inputs.") and path.removeprefix("inputs.") in INPUT_BLOCKS:
        return INPUT_BLOCKS[path.removeprefix("inputs.")]
    head, _, block = parent.partition(".")
    if head == "inputs" and block in INPUT_BLOCKS:
        return f"{INPUT_BLOCKS[block]} {INPUT_LEAVES.get(last, last.replace('_', ' '))}"
    group, _, index = parent.rpartition(".")
    if group == "electrolyte.species" and index.isdigit():
        words = ION_LEAVES.get(last, last.replace("_", " "))
        return f"{words[:1].upper()}{words[1:]} of ion {int(index) + 1}"
    if group == "charge.edits" and index.isdigit():
        words = EDIT_LEAVES.get(last, last.replace("_", " "))
        return f"{words[:1].upper()}{words[1:]} of edit {int(index) + 1}"
    leaf = last.replace("_", " ")
    return leaf[:1].upper() + leaf[1:]


def term_of(path: str) -> str | None:
    """Return the id of the glossary's term that a case value's label names, None for none."""
    return _TERMS.get(path)


def output_label(word: str) -> str:
    """Return the words an output of a study is shown under."""
    if word in OUTPUTS:
        return OUTPUTS[word]
    words = word.replace("_", " ")
    return words[:1].upper() + words[1:]


# The prefixes of the specification's identifiers and its records' alone: a plugin's own words,
# such as (ISO-8601) or (UTF-8), keep their brackets.
_PREFIXES = "ADR|AUD|CON|FR|GU|IF|MOD|NUM|OPN|PHY|QR|REV|RSK|RUL|VAL|VER|WB"
# One identifier of the specification or its records, as PHY-23, NUM-18, RUL-8.06-1 or §5.3.1,
# with a step, as PHY-16 step 3.
_IDENTIFIER = rf"(?:(?:{_PREFIXES})-(?:[A-Za-z0-9.]+-)?\d+[a-z]?(?: step \d+)?|§\s?[\d.]*\d)"
# A bracket that holds identifiers alone, as " (PHY-23, NUM-02)", or a section's, as
# " (section 5.3.1 NOTE on numerics.mesh)".
_CITED = re.compile(
    rf"\s*\((?:{_IDENTIFIER}(?:\s*(?:,|;|and)\s*{_IDENTIFIER})*|section [\d.]+[^()]*)\)"
)


# What a check says of a number that must be finite and positive, with what the number is: the
# field's label says that, and a number that is written is finite.
_NUMBER = r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?"
_POSITIVE = re.compile(
    rf"(?P<path>[\w.]+) is (?P<value>{_NUMBER})\. (?:It is [^.]*\. )?"
    r"(?:It must be finite and positive"
    r"|It must be `auto`, or an element size in nm that is finite and positive)\."
)


def _bound(found: re.Match[str]) -> str:
    # A value no form shows, as the smearing's grid spacing, has its unit in its key.
    spec, named = FIELDS.get(found["path"]), unit_of(found["path"])
    symbol = spec.unit if spec is not None else "" if named is None else named.symbol
    unit = f" {symbol}" if symbol else ""
    either = "auto or " if "`auto`" in found[0] else ""
    # A whole number reaches the message as Python writes a float of it.
    value = re.sub(r"\.0(?=e|\Z)", "", found["value"])
    return f"{found['path']} is {value}{unit}. It must be {either}> 0{unit}."


def keeps_unit(path: str) -> bool:
    """Return whether a value's box shows its own unit under SI too, as a charge edit's shows e.

    A whole number of elementary charges cannot be typed exactly in coulombs.
    """
    return path.rpartition(".")[2] == "charge_change_e"


# A concentration's unit, with a prefix where a variable declares one, or a charge's.
_CHANGES = "(?:[mµnp]?M|e)"
# "<path> is <number>" with no unit after the number, a number with a unit that changes under SI,
# and that unit alone after *in*.
_VALUE_AT = re.compile(
    rf"(?P<path>\w+(?:\.\w+)*) is (?P<value>{_NUMBER})(?!\w|\.\d| {_CHANGES}(?!\w))"
)
_WITH_UNIT = re.compile(rf"(?<![\w.])(?P<value>{_NUMBER}) (?P<unit>{_CHANGES})(?!\w)")
_IN_UNIT = re.compile(rf"\bin (?P<unit>{_CHANGES})(?!\w)")


# A message's concentrations and charges in the units the user has shown.
def _in_units(text: str, look: Look) -> str:
    if look.units == "natural":
        return text

    def at(found: re.Match[str]) -> str:
        named = unit_of(found["path"])
        # A variable's unit is the one it declares, whatever its name ends in.
        own = keeps_unit(found["path"]) or found["path"].startswith("variables.")
        if named is None or si_unit(named.symbol) is None or own:
            return found[0]
        return f"{found['path']} is {look.text(float(found['value']), named.symbol, exact=True)}"

    text = _VALUE_AT.sub(at, text)
    text = _WITH_UNIT.sub(
        lambda found: look.text(float(found["value"]), found["unit"], exact=True), text
    )
    return _IN_UNIT.sub(lambda found: f"in {look.unit(found['unit'])[0]}", text)


def bare(text: str) -> str:
    """Return a message with no identifier and a positive number's bound short.

    The specification's identifiers in brackets are left out: they mean nothing to a user;
    comments, docstrings and the documentation keep them. *It must be finite and positive* reads
    ``It must be > 0 nm``, and the value before it takes the field's unit too.
    """
    return _POSITIVE.sub(_bound, _CITED.sub("", text))


def uncited(text: str, look: Look, paths: Collection[str] = ()) -> str:
    """Return a message as :func:`bare` does, its concentrations and charges in the look's units.

    A message whose ``paths`` are all of values whose box keeps its own unit keeps it too.
    """
    if paths and all(keeps_unit(path) for path in paths):
        look = replace(look, units="natural")
    return _in_units(bare(text), look)


# A dotted name that stands whole, with the backticks round it: no part of a file's name or of a
# longer one.
_DOTTED = re.compile(
    r"(?P<tick>`?)(?<![\w./\\-])(?P<path>[A-Za-z_]\w*(?:\.\w+)+)(?P=tick)(?![\w/\\-]|\.\w)"
)
# The two orders named together: their labels hold commas, so they would read as a longer list.
_BOTH_ORDERS = f"{POTENTIAL_ORDER} and {CONCENTRATION_ORDER} at "
# A name of one word that a line is about: it opens the line, before a colon or *is*.
_OPENS = re.compile(r"^(?P<lead>[ \t]*)(?P<path>\w+)(?=:| is\b)", re.MULTILINE)


@cache
def _case_paths() -> frozenset[str]:
    return frozenset(each.path for each in case_fields())


# Whether a dotted name is a value of the case: a field of the schema, an entry of a list by its
# index, or a row of a table the forms set by key.
def _is_case_path(name: str) -> bool:
    generic = ".".join(SEQUENCE_INDEX if part.isdigit() else part for part in name.split("."))
    if generic in _case_paths():
        return True
    held = FIELDS.get(name.rpartition(".")[0])
    return held is not None and (held.kind == "materials" or name.startswith("physics.names."))


def labelled(text: str, paths: Collection[str] = ()) -> str:
    """Return a message with the label of each value in place of its case path.

    Parameters
    ----------
    text
        The message, whose other dotted words and files' names stay as written.
    paths
        The case paths the message's refusal is about. A path of one word, as ``outputs``, is a
        word of the message unless it is one of these and opens a line.
    """

    def dotted(found: re.Match[str]) -> str:
        path = found["path"]
        return label_of(path) if path in paths or _is_case_path(path) else found[0]

    def opening(found: re.Match[str]) -> str:
        path = found["path"]
        return f"{found['lead']}{label_of(path)}" if path in paths else found[0]

    text = text.replace(_BOTH_ORDERS, "both element orders at ")
    return _OPENS.sub(opening, _DOTTED.sub(dotted, text))


# What a message quotes, as a name, an expression or a command that the user typed or may type: not
# an apostrophe, which a letter comes before.
_QUOTED = re.compile(r"""(?<!\w)(?P<mark>['"`])(?P<text>[^\n]+?)(?P=mark)(?!\w)""")


def _typeset_unquoted(text: str) -> str:
    # A true minus sign or a raised power in a quotation is not what was typed, and does not paste
    # back.
    parts, last = [], 0
    for found in _QUOTED.finditer(text):
        parts += [typeset(text[last : found.start()]), found[0]]
        last = found.end()
    return "".join([*parts, typeset(text[last:])])


def plain(text: str, look: Look, paths: Collection[str] = ()) -> str:
    """Return a library's message as a user reads it.

    It holds no identifier, names each value by its label, typesets each number outside quotation
    marks and says a concentration and a charge in the look's units. ``paths`` are the case paths
    of the message's refusal, as :func:`labelled` takes them.
    """
    return _typeset_unquoted(labelled(uncited(text, look, paths), paths))


def value_in(body: object, path: str) -> object:
    """Return the value that a file's mappings hold at a case path, None where they hold none."""
    cursor = body
    for part in path.split("."):
        if not isinstance(cursor, dict) or part not in cursor:
            return None
        cursor = cursor[part]
    return cursor
