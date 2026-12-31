"""Renderers for the generated reference pages of the user documentation."""

from __future__ import annotations

import argparse
import types
from pathlib import Path
from typing import Literal, Union, get_args, get_origin

import yaml
from pydantic import BaseModel

from nanopnp.charge.fields import (
    FIELD_SCHEMA,
    DataSpec,
    FieldDocument,
    FieldProvenance,
    FormSpec,
    GridSpec,
)
from nanopnp.cli import build_parser
from nanopnp.core.errors import EXIT_MEANINGS, EXIT_UNEXPECTED, FOREIGN_EXIT_CODES
from nanopnp.core.public import PUBLIC
from nanopnp.io.case import (
    SCHEMA,
    FieldValue,
)
from nanopnp.io.case_paths import (
    SEQUENCE_INDEX,
    case_fields,
    field_description,
    schema_default,
)
from nanopnp.io.defaults import SWITCH_PATHS, VALIDATED_DEFAULT_CASE, value_at
from nanopnp.io.switches import MASS_BY_DEFAULT, PRIMITIVE_MODES, governing, switch_at
from nanopnp.io.unknowns import DENSITY_CONTINUITY
from nanopnp.physics.coupled import STABILISATION
from nanopnp.physics.registry import TERMS, Control, composes, controls
from nanopnp.pipeline.checks import options_at, registered_terms
from nanopnp_dev.errors import error_classes
from nanopnp_dev.ledger import (
    CORRECTION_CASES,
    STERIC_CASES,
    LedgerFile,
    Measurement,
)

__all__ = [
    "API_SECTIONS",
    "render_api_reference",
    "render_case_reference",
    "render_cli_reference",
    "render_exit_codes",
    "render_field_reference",
    "render_terms_reference",
]

USAGE_WIDTH = 88

API_SECTIONS: dict[str, str] = {
    "nanopnp.api.case": "Running a case",
    "nanopnp.api.session": "Running a case",
    "nanopnp.pipeline.run": "Running a case",
    "nanopnp.api.solver": "Running a case",
    "nanopnp.api.project": "Projects",
    "nanopnp.api.project.models": "Projects",
    "nanopnp.api.project.studies": "Projects",
    "nanopnp.api.project.runs": "Projects",
    "nanopnp.api.project.results": "Projects",
    "nanopnp.api.project.inputs": "Projects",
    "nanopnp.api.project.storage": "Projects",
    "nanopnp.api.project.window": "Projects",
    "nanopnp.api.project.library": "Projects",
    "nanopnp.io.models": "Projects",
    "nanopnp.api.results": "Stored runs",
    "nanopnp.api.trust": "Stored runs",
    "nanopnp.api.sweep": "Sweeps",
    "nanopnp.sweep.estimate": "Sweeps",
    "nanopnp.io.artefact": "The artefact store",
    "nanopnp.io.store": "The artefact store",
    "nanopnp.structure.orient": "Structures and meshes",
    "nanopnp.physics.interface": "Physics models",
    "nanopnp.pipeline.registrar": "Extensions",
    "nanopnp.core.stages": "Stages, progress and cancellation",
    "nanopnp.core.errors": "Refusals",
}


def _type_name(annotation: object) -> str:
    names: dict[object, str] = {
        str: "string",
        float: "number",
        int: "integer",
        bool: "boolean",
        Path: "path",
    }
    if annotation in names:
        return names[annotation]
    origin = get_origin(annotation)
    arguments = get_args(annotation)
    if origin is Literal:
        return "choice"
    if origin in (Union, types.UnionType):
        present = [argument for argument in arguments if argument is not type(None)]
        text = " or ".join(_type_name(argument) for argument in present)
        return f"{text}, optional" if len(present) < len(arguments) else text
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation.__name__
    if origin is tuple and len(arguments) == 2 and arguments[1] is Ellipsis:
        return f"tuple of {_type_name(arguments[0])}s"
    if origin is tuple and len(arguments) == 2 and arguments[0] == arguments[1]:
        return f"pair of {_type_name(arguments[0])}s"
    if origin is tuple and arguments:
        return "tuple"
    if origin is dict and len(arguments) == 2:
        return f"mapping of {_type_name(arguments[0])} to {_type_name(arguments[1])}"
    if origin is list and len(arguments) == 1:
        return f"list of {_type_name(arguments[0])}"
    return str(annotation).replace("typing.", "")


def _flow(value: FieldValue) -> str:
    if value is None:
        return "unset"
    if isinstance(value, Path):
        value = str(value)
    text: str = yaml.safe_dump(value, default_flow_style=True, sort_keys=False)
    return text.strip().removesuffix("...").strip()


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


_SECTION_INTRO: dict[str, list[str]] = {
    "charge": [
        "Of this section, `ph`, `forcefield` and `titration` drive the `protonation`",
        "stage, the first half of stage 7 (FR-12, PHY-16 step 3), which runs PDB2PQR",
        "and PROPKA on every frame of a `structure:` case, and which",
        "`nanopnp stage protonation` runs alone. `smearing` is read by stage 7's",
        "deposition, `exclusion_offset_nm` by stage 5 and `dielectric_transition_nm`",
        "by stage 7. Beside `inputs.pqr` the three protonation keys are refused set",
        "away from their defaults, naming both. `edits` pins a residue's protonation",
        "state, changes its charge by an integer on its titratable group, or scales its",
        "radii (FR-38); the result is a variant kept beside its parent and recorded as",
        "`charge.protonation.variant_of`, never as a deviation.",
        "",
    ],
    "models": [
        "A case that names at least one model, molecular, continuum or physics, is a",
        "study. Each model is a file of its own kind,",
        "`nanopnp/molecular-model/v0.6`, `nanopnp/continuum-model/v0.6` or",
        "`nanopnp/physics-model/v0.10`, holding `schema`, `name`, an optional `exposes:`",
        "list and only the keys that kind owns. The molecular model owns `structure`,",
        "`charge.ph`, `charge.forcefield`, `charge.titration`, `charge.edits` and",
        "`inputs.pqr`. The continuum model owns `geometry`,",
        "`charge.exclusion_offset_nm`, `numerics.mesh`, `inputs.mesh` and",
        "`inputs.profile`. The physics model owns `physics`, `electrolyte`,",
        "`boundary_conditions`, `numerics.elements`, `numerics.stabilisation` and",
        "`numerics.wall_distance`. Every other key is the study's. The study is merged",
        "over the molecular model, then the continuum model, then the physics model,",
        "and a value it sets in a model's keys is an override, recorded beside the",
        "model's value in the manifest. A model's `exposes:` lists the values a study",
        "shows first, each `{name, path, range}`; without it, its kind's list holds:",
        "`concentration` and `bias` for physics, `pH` for molecular and `size_scale`",
        "for continuum. A relative path is read beside the file that names it. The",
        "run writes the one complete case it resolved to, which has no `models:` and",
        "runs as it is; every reader of a case file resolves the block. A",
        "sweep axis may range over `models.molecular`, `models.continuum` and",
        "`models.physics`.",
        "",
    ],
    "inputs": [
        "`inputs.mesh.artefact` names a mesh already in the store by its 64-digit",
        "hash, the stage-6 artefact of an earlier run; the hash must be in the store,",
        "and `format` and `groups` beside it are refused. A stored mesh beside",
        "`structure:` is refused. `artefact:` on `inputs.charge` and `inputs.eps_r`",
        "is refused.",
        "",
    ],
    "structure": [
        "This section drives stage 1, structure ingestion and alignment (FR-01 to",
        "FR-03). A case carrying it walks every stage: stages 1 to 4 derive a pore",
        "profile, and stages 5 and 6 assemble and mesh it.",
        "",
    ],
    "geometry": [
        "Of this section, `geometry.density` drives stages 2 and 3, the density map",
        "and its reduction to (r, z) (FR-04 to FR-06); its `atoms` key smears the",
        "protonated atoms of stage 7 by default, or the atoms as loaded.",
        "`geometry.contour` drives stage 4, the pore wall's contour and its gate",
        "(FR-07, FR-08), on a case",
        "carrying `structure:`. The membrane and reservoir keys are read by stage 5,",
        "CAD assembly (FR-09); the analyte on a generated mesh is refused naming FR-21.",
        "Beside `inputs.mesh` the section is refused, naming both.",
        "",
    ],
}


def _validated(path: str) -> str:
    record = switch_at(path)
    if record is None or not record.by_rule:
        return _flow(value_at(VALIDATED_DEFAULT_CASE, path))
    if path == DENSITY_CONTINUITY:
        if not MASS_BY_DEFAULT:
            return "false"
        return "true with the flow and a density that a fit moves; else false"
    modes = " or ".join(f"`{mode}`" for mode in sorted(PRIMITIVE_MODES))
    return f"true with the flow, but not under {modes}; else false"


def render_case_reference() -> str:
    """Return the case-file reference: every editable field of the case schema."""
    lines = [
        "# Case-file reference",
        "",
        f"Generated from the `{SCHEMA}` schema by `nanopnp_dev.reference`; every",
        "editable field is listed, and nothing here is written by hand. A path written",
        f"`a.{SEQUENCE_INDEX}.b` names field `b` of each element of the list `a`.",
        "",
        "The same schema is published as [JSON Schema](case.schema.json), generated from the",
        "case document's own model, for tools that read or edit case files.",
        "",
        "**Default** is what a document omitting the field is validated with. **Validated",
        "default** is given for each switch of the model: the configuration of the published",
        "ePNP-NS model (PHY-21, PHY-22). A run whose switch differs from it lists that switch",
        "under the manifest's deviations (FR-25), so the schema default and the validated",
        "default are deliberately not the same thing: a document that names no correction",
        "solves classical PNP-NS and says so in its manifest.",
        "",
    ]
    sections: dict[str, list[str]] = {}
    notes: dict[str, list[str]] = {}
    for reference in case_fields():
        head = reference.path.split(".", 1)[0] if "." in reference.path else "document"
        has_default, default = schema_default(reference.path)
        options = options_at(reference.path)
        validated = _validated(reference.path) if reference.path in SWITCH_PATHS else ""
        row = (
            f"| `{reference.path}` | {_cell(_type_name(reference.annotation))} | "
            f"{_cell(_flow(default)) if has_default else '**required**'} | "
            f"{_cell(', '.join(f'`{option}`' for option in options)) if options else ''} | "
            f"{_cell(validated)} |"
        )
        sections.setdefault(head, []).append(row)
        description = field_description(reference.path)
        if description:
            notes.setdefault(head, []).append(
                f"- `{reference.path}`: {description.removesuffix('.')}."
            )

    for head, rows in sections.items():
        lines += [f"## `{head}`" if head != "document" else "## Top level", ""]
        lines += _SECTION_INTRO.get(head, [])
        lines += [
            "| Path | Type | Default | Accepts | Validated default |",
            "|---|---|---|---|---|",
            *rows,
            "",
        ]
        if head in notes:
            lines += [*notes[head], ""]
    return "\n".join(lines)


FIELD_MODELS: tuple[tuple[type[BaseModel], str], ...] = (
    (FieldDocument, "The header document: the top level of a supplied field's YAML file."),
    (DataSpec, "The `data` block: a data file the header refers to."),
    (FormSpec, "The `form` block: an analytic form standing in for a data file."),
    (GridSpec, "The `grid` block: the grid the data file is declared to have."),
    (FieldProvenance, "The `provenance` block: where the field came from."),
)
"""The field-document models in the order the reference lists them, each with its role."""


def render_field_reference() -> str:
    """Return the field-document reference: every key of a supplied field's header."""
    lines = [
        "# Field-document reference",
        "",
        f"Generated from the `{FIELD_SCHEMA}` models by `nanopnp_dev.reference`; every key of",
        "a supplied field's header document is listed, and nothing here is written by hand.",
        "A header names a data file or an analytic form, never both. A case file refers to it",
        "from `inputs.charge` or `inputs.eps_r` (see the [case-file reference](case-file.md)).",
        "",
        "**Default** is what a header omitting the key is validated with.",
        "",
    ]
    for model, role in FIELD_MODELS:
        lines += [f"## `{model.__name__}`", "", role, ""]
        rows = []
        for name, info in model.model_fields.items():
            key = info.alias or name
            default = (
                "**required**"
                if info.is_required()
                else _cell(_flow(info.get_default(call_default_factory=True)))
            )
            rows.append(
                f"| `{key}` | {_cell(_type_name(info.annotation))} | {default} | "
                f"{_cell(info.description or '')} |"
            )
        lines += ["| Key | Type | Default | Meaning |", "|---|---|---|---|", *rows, ""]
    return "\n".join(lines)


def _parsers(
    parser: argparse.ArgumentParser,
) -> list[tuple[argparse.ArgumentParser, str]]:
    found: list[tuple[argparse.ArgumentParser, str]] = [(parser, parser.description or "")]
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            helps = {choice.dest: choice.help or "" for choice in action._choices_actions}
            for name, child in action.choices.items():
                below = _parsers(child)
                found.append((child, helps.get(name, "")))
                found += below[1:]
    return found


def _usage(parser: argparse.ArgumentParser) -> str:
    formatter = argparse.HelpFormatter(prog=parser.prog, width=USAGE_WIDTH)
    formatter.add_usage(parser.usage, parser._actions, parser._mutually_exclusive_groups)
    return formatter.format_help().strip()


def _expanded(parser: argparse.ArgumentParser, action: argparse.Action) -> str:
    if not action.help:
        return ""
    formatter = argparse.HelpFormatter(prog=parser.prog, width=USAGE_WIDTH)
    return formatter._expand_help(action)


def command_parsers() -> list[tuple[str, argparse.ArgumentParser, str]]:
    """Return (command, parser, help) for nanopnp and every subcommand."""
    return [(parser.prog, parser, text) for parser, text in _parsers(build_parser())]


def render_cli_reference() -> str:
    """Return the command-line reference: every command, usage and option."""
    lines = [
        "# Command-line reference",
        "",
        "Generated from `nanopnp.cli.build_parser()`; every command and option is listed.",
        "No flag changes what is solved: every quantity that changes a number lives in the",
        "case file (the IF-02 configuration NOTE). The exit status of every command is the",
        "contract of the [exit-code reference](exit-codes.md).",
        "",
    ]
    for command, parser, text in command_parsers():
        lines += [f"## `{command}`", ""]
        if text:
            lines += [text[0].upper() + text[1:] + ("" if text.endswith(".") else "."), ""]
        if parser.description and parser.description != text:
            lines += [parser.description, ""]
        lines += ["```text", _usage(parser), "```", ""]
        rows = []
        for action in parser._actions:
            if isinstance(action, argparse._HelpAction | argparse._VersionAction):
                continue
            if isinstance(action, argparse._SubParsersAction):
                continue
            name = ", ".join(f"`{option}`" for option in action.option_strings) or (
                f"`{action.metavar or action.dest}`"
            )
            default = action.default
            # By identity, not ``in``: ``0 == False`` and ``0.0 == False``, so a
            # membership test would hide a numeric default of zero. A counting
            # flag's zero is the one "no default worth showing" besides these.
            hidden = (
                default is None
                or default is False
                or default is argparse.SUPPRESS
                or isinstance(action, argparse._CountAction)
                or not action.option_strings
            )
            shown = "" if hidden else f"`{default}`"
            rows.append(f"| {name} | {_cell(_expanded(parser, action))} | {shown} |")
        if rows:
            lines += ["| Argument | Meaning | Default |", "|---|---|---|", *rows, ""]
    return "\n".join(lines)


def render_exit_codes() -> str:
    """Return the exit-code reference: each code's meaning, its classes and the reasons for 1."""
    classes = error_classes()
    by_code: dict[int, list[str]] = {}
    for error in classes:
        if error.exit_code is not None:
            by_code.setdefault(error.exit_code, []).append(f"`{error.key}`")
    for key, code in FOREIGN_EXIT_CODES.items():
        by_code.setdefault(code, []).append(f"`{key}`")
    lines = [
        "# Exit codes",
        "",
        "The exit status of every `nanopnp` command is a contract (the IF-02 exit-code NOTE):",
        "a job array branches on it, and a member that *failed* must be distinguishable from",
        "one that was *refused*. Generated from the error classes of the package.",
        "",
        "| Code | Meaning |",
        "|---|---|",
        *(f"| `{code}` | {_cell(meaning)} |" for code, meaning in sorted(EXIT_MEANINGS.items())),
        "",
        "A single sweep member dispatched with `--index` exits with that member's own code. A",
        "local multi-worker sweep exits `0` once every member has reached a terminal state and",
        "the dataset is written; the per-member codes are in the dataset.",
        "",
        "## Exceptions by exit code",
        "",
        "Every error of the package descends from `NanopnpError`, and each class declares its",
        "code or takes its ancestor's. Any other error exits `1`.",
        "",
        "| Code | Exceptions |",
        "|---|---|",
        *(f"| `{code}` | {', '.join(sorted(names))} |" for code, names in sorted(by_code.items())),
        "",
        "## Classes that exit 1",
        "",
        "Each states its reason.",
        "",
        "| Exception | Why |",
        "|---|---|",
        *(
            f"| `{error.key}` | {_cell(error.reason or '')} |"
            for error in sorted(classes, key=lambda error: error.key)
            if error.exit_code == EXIT_UNEXPECTED
        ),
        "",
    ]
    return "\n".join(lines)


def render_api_reference() -> str:
    """Return the API reference over the public surface, as mkdocstrings directives."""
    lines = [
        "# Python API",
        "",
        "The stable API is exactly the names below, each importable from the top-level",
        "package (`from nanopnp import Session`); the IF-01 public-surface NOTE. Every other",
        "module is internal and may change before v1.0. `import nanopnp` is cheap: the names",
        "resolve on first use, so introspecting the package never imports the solver.",
        "",
    ]
    by_section: dict[str, list[str]] = {}
    for name, module in PUBLIC.items():
        by_section.setdefault(API_SECTIONS[module], []).append(f"::: {module}.{name}")
    for section, directives in by_section.items():
        lines += [f"## {section}", ""]
        for directive in directives:
            lines += [directive, ""]
    lines += ["## The case schema", "", "::: nanopnp.case", ""]
    return "\n".join(lines)


def _switched_by(name: str, control: Control | None) -> str:
    if name == STABILISATION:
        return "`numerics.stabilisation`"
    if control is None:
        return "no case key"
    governed = [record.path for record in governing(name) if record.path != control.path]
    if control.path is None:
        if governed:
            return f"`{'`, `'.join(governed)}`, which takes out its whole equation"
        return _cell(f"no case key. {control.why}")
    needs = " and ".join(f"`{path}: true`" for path in (*governed, *control.needs))
    return f"`{control.path}`" + (f", with {needs}" if needs else "")


def render_terms_reference(ledger: LedgerFile | None) -> str:
    """Return the verification ledger's page: terms, corrections, cases and the record's origin."""
    lines = [
        "# Terms, their cases and the verification ledger",
        "",
        "Each term a model assembles, and each property a shipped correction file fits, names",
        "the test against a known answer that proves it: a closed form, a manufactured solution",
        "or a published value, in a test that fails if the term is left out. The cases section",
        "gives the error or order each case's test measured and the limit it asserts. A term or",
        "correction with no case is *unverified*: a run's manifest marks a term so under",
        "`solver.terms`, and the workbench marks it beside the equations. The mark refuses",
        "nothing. Generated from the registered models and the recorded ledger.",
        "",
        "## Terms of each model",
        "",
        "*Switched by* names the case path that leaves a term out and brings it back: a switch, a",
        "correction whose `none` leaves the term out, or `physics.terms`, the list of the model's",
        "terms. No case can change a term with no case key.",
        "",
    ]
    for model, terms in registered_terms().items():
        by = {each.term.name: each for each in controls(model)} if composes(model) else {}
        lines += [
            f"### `{model}`",
            "",
            "| Term | Clause | Switched by | Verified by |",
            "|---|---|---|---|",
        ]
        lines += [
            f"| {_cell(name)} | {clause} | {_switched_by(name, by.get(name))} | "
            f"{case or '*unverified*'} |"
            for name, clause, case in terms
        ]
        lines.append("")
    lines += [
        "## Terms registered alone",
        "",
        "An installed package can register a single term, which a case adds to its model by naming",
        "it in `physics.terms`.",
        "",
    ]
    single = TERMS.items()
    if single:
        lines += ["| Term | Clause | Verified by |", "|---|---|---|"]
        lines += [
            f"| {_cell(name)} | {term.clause} | {term.verified_by or '*unverified*'} |"
            for name, term in single
        ]
    else:
        lines.append("No package registered one where this page was generated.")
    lines.append("")
    lines += ["## Corrections", ""]
    for model, properties in CORRECTION_CASES.items():
        lines += [f"### `{model}`", "", "| Property | Verified by |", "|---|---|"]
        lines += [
            f"| {_cell(prop)} | {', '.join(cases) or '*unverified*'} |"
            for prop, cases in properties.items()
        ]
        lines.append("")
    lines += ["### Steric forms", "", "| Form | Verified by |", "|---|---|"]
    lines += [
        f"| `{form}` | {', '.join(cases) or '*unverified*'} |"
        for form, cases in STERIC_CASES.items()
    ]
    lines += ["", "## Cases", ""]
    if ledger is None:
        lines += ["No ledger was recorded, so no measured values are shown.", ""]
        return "\n".join(lines)
    by_case: dict[str, list[Measurement]] = {}
    for measurement in ledger.measurements:
        by_case.setdefault(measurement.case, []).append(measurement)
    for case in sorted(by_case):
        lines += [
            f"### {case}",
            "",
            "| Test | Quantity | Kind | Value | Must stay | Limit |",
            "|---|---|---|---|---|---|",
        ]
        for m in sorted(by_case[case], key=lambda m: (m.test, m.quantity)):
            name = m.test.rpartition("::")[2]
            side = "above" if m.kind == "order" else "below"
            lines.append(
                f"| `{name}` | {_cell(m.quantity)} | {m.kind} | {m.value:.3g} | {side} | "
                f"{m.limit:.3g} |"
            )
        lines.append("")
    lines += [
        "## The record",
        "",
        f"Recorded on {ledger.environment}, on a tree based on commit `{ledger.commit}`.",
        "",
    ]
    return "\n".join(lines)
