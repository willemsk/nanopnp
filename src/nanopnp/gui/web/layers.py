"""The structure's layers: each a part of it drawn in a style, a colour and an opacity."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.gui.workbench.forms import Action, Choice, FormField, FormSection, FormTable, TableRow
from nanopnp.io.project import MAX_LAYERS, Layer

__all__ = [
    "COLOURS",
    "DRAWS",
    "STYLES",
    "acted",
    "components",
    "named",
    "section",
    "selector_of",
    "written",
]

DRAWS = {
    "all": "Everything",
    "chain": "One chain",
    "charged": "Charged residues",
    "tool": "The tool's residues",
    "named": "Residues named",
}
"""What a layer draws, with the title each shows."""

STYLES = {
    "cartoon": "Cartoon",
    "backbone": "Backbone",
    "putty": "Putty",
    "ball_and_stick": "Ball and stick",
    "spacefill": "Spheres",
    "surface": "Surface",
}
"""The styles a layer is drawn in, by MolViewSpec name, with the title each shows."""

COLOURS = {
    "tool": "As the tool colours",
    "chain": "Chain",
    "charge": "Residue charge",
    "changed": "Changed residues",
    "variation": "Variation over the frames",
    "one": "One colour",
}
"""How a layer is coloured, with the title each shows."""

OPACITY_STEP = 0.05
NEUTRAL = "#b9bcc2"
# Styles that trace the backbone, which draw nothing of atoms with no alpha carbon.
TRACED = ("cartoon", "backbone", "putty")
COLUMNS = ["Layer", "Draws", "Residues or chain", "Style", "Colour", "One colour", "Opacity"]
PARTS = ("draws", "of", "style", "colour", "tint", "opacity")
ADDED = Layer(draws="tool", style="ball_and_stick")
"""The layer *Add layer* appends: the tool's residues, picked or edited, as balls and sticks."""
ONE_LEAST = "A structure is drawn in one layer at least."
NAMES_HINT = "Name residues as GLU 57, 57, 60-64 or A:57, with commas between."
_NUMBER = re.compile(r"^(-?\d+)([A-Za-z]?)$")
_RANGE = re.compile(r"^(-?\d+)\s*-\s*(-?\d+)$")


def selector_of(key: str) -> dict[str, object]:
    """Return a MolViewSpec residue selector of a residue's key, as ``A:57`` or ``A:57B``."""
    chain, _, rest = key.partition(":")
    found = _NUMBER.match(rest)
    if found is None:
        raise InvalidValueError(f"A residue's key is a chain and a number, as A:57, not {key}.")
    selector: dict[str, object] = {"auth_asym_id": chain, "auth_seq_id": int(found.group(1))}
    if found.group(2):
        selector["pdbx_PDB_ins_code"] = found.group(2)
    return selector


def components(
    layers: Sequence[Layer],
    *,
    backbone: bool,
    sets: Sequence[Sequence[str] | None],
    colours: Mapping[str, str | None],
) -> list[dict[str, Any]]:
    """Return one MolViewSpec ``component`` for each layer that draws something.

    Parameters
    ----------
    backbone
        Whether the atoms hold an alpha carbon: a style that traces the backbone draws the
        atoms as spheres where none is.
    sets
        For each layer, the keys of the residues it draws, as ``A:57``; None for a layer that
        draws everything or one chain. A layer whose set is empty draws nothing.
    colours
        For each colouring, ``tool`` among them, the address of its per-residue colours, or None
        where it colours none and the viewer's own colours stand.
    """
    found: list[dict[str, Any]] = []
    for layer, keys in zip(layers, sets, strict=True):
        selector: object
        if layer.draws == "all":
            selector = "all"
        elif layer.draws == "chain":
            chain = layer.of.strip()
            if not chain:
                continue
            selector = {"auth_asym_id": chain}
        else:
            if not keys:
                continue
            selector = [selector_of(key) for key in keys]
        style = "spacefill" if layer.style in TRACED and not backbone else layer.style
        painted: list[dict[str, Any]] = []
        if layer.colour == "one":
            painted.append({"kind": "color", "params": {"color": layer.tint.lower()}})
        elif (address := colours.get(layer.colour)) is not None:
            painted.append({"kind": "color", "params": {"color": NEUTRAL}})
            painted.append(
                {
                    "kind": "color_from_uri",
                    "params": {"uri": address, "format": "json", "schema": "auth_residue"},
                }
            )
        if layer.opacity < 1.0:
            painted.append({"kind": "opacity", "params": {"opacity": layer.opacity}})
        found.append(
            {
                "kind": "component",
                "params": {"selector": selector},
                "children": [
                    {"kind": "representation", "params": {"type": style}, "children": painted}
                ],
            }
        )
    return found


def named(text: str, residues: Sequence[tuple[str, str]]) -> list[str]:
    """Return the keys of the residues ``text`` names, in the structure's order.

    ``text`` names residues as ``GLU 57``, ``57``, ``60-64`` or ``A:57``, comma-separated; a
    number or a range names the residue in every chain. ``residues`` are each residue's key and
    label, as ``molview.residues`` gives them.

    Raises
    ------
    InvalidValueError
        If a part matches no residue.
    """
    rows = []
    for key, label in residues:
        chain, _, number = key.partition(":")
        resname = label.partition(" ")[0].upper()
        whole = _NUMBER.match(number)
        rows.append((key, chain, number.upper(), resname, int(whole.group(1)) if whole else None))
    chosen: set[str] = set()
    for part in (each.strip() for each in text.split(",")):
        if not part:
            continue
        chain, colon, rest = part.rpartition(":")
        if not colon:
            chain, rest = "", part
        words = rest.upper().split()
        span = _RANGE.match(rest.strip())
        matched = set()
        for key, own, number, resname, value in rows:
            if chain and own != chain:
                continue
            if span is not None:
                low, high = sorted((int(span.group(1)), int(span.group(2))))
                hit = value is not None and low <= value <= high
            elif len(words) == 2:
                hit = resname == words[0] and number == words[1]
            else:
                hit = len(words) == 1 and number == words[0]
            if hit:
                matched.add(key)
        if not matched:
            raise InvalidValueError(f"No residue matches {part}. {NAMES_HINT}")
        chosen |= matched
    return [row[0] for row in rows if row[0] in chosen]


def section(layers: Sequence[Layer], held: str | None) -> FormSection:
    """Return the form's section *Layers*: a row a layer, and the list's own actions."""
    rows = []
    alone = len(layers) == 1
    for index, layer in enumerate(layers):
        base = f"layers.{index}"
        fields = [
            _choice(f"{base}.draws", "Draws", layer.draws, held, DRAWS),
            FormField(
                id=f"{base}.of",
                label="Residues or chain",
                kind="text",
                value=layer.of or None,
                help="A chain, as A, or residues, as GLU 57, 60-64.",
                held=held,
            ),
            _choice(f"{base}.style", "Style", layer.style, held, STYLES),
            _choice(f"{base}.colour", "Colour", layer.colour, held, COLOURS),
            FormField(
                id=f"{base}.tint",
                label="One colour",
                kind="colour",
                value=layer.tint.lower(),
                held=held,
            ),
            FormField(
                id=f"{base}.opacity",
                label="Opacity",
                kind="slider",
                value=layer.opacity,
                min=0.1,
                max=1.0,
                step=OPACITY_STEP,
                held=held,
            ),
        ]
        rows.append(
            TableRow(
                id=str(index),
                label=f"Layer {index + 1}",
                fields=fields,
                actions=[
                    Action(
                        id=f"remove-layer:{index}",
                        label=f"Remove layer {index + 1}",
                        icon="remove",
                        held=held or (ONE_LEAST if alone else None),
                    )
                ],
            )
        )
    full = f"A structure is drawn in {MAX_LAYERS} layers at most."
    return FormSection(
        title="Layers",
        tables=[FormTable(id="layers", columns=COLUMNS, rows=rows)],
        actions=[
            Action(
                id="add-layer",
                label="Add layer",
                held=held or (full if len(layers) >= MAX_LAYERS else None),
            ),
            Action(id="reset-layers", label="Reset layers", held=held),
        ],
    )


def written(
    layers: Sequence[Layer],
    field: str,
    value: object,
    residues: Sequence[tuple[str, str]] | None = None,
) -> list[Layer]:
    """Return the list with ``layers.<k>.<part>`` set to ``value``, or reset where it is None.

    A layer that names residues has them checked against ``residues`` where they are known.

    Raises
    ------
    InvalidValueError
        If the field names no layer or part, or the value is not one the part takes.
    """
    _, _, rest = field.partition(".")
    number, _, part = rest.partition(".")
    if not number.isdigit() or int(number) >= len(layers) or part not in PARTS:
        raise InvalidValueError(f"The layers have no value {field}.")
    index = int(number)
    held = layers[index].model_dump()
    held[part] = Layer.model_fields[part].default if value is None else _value(part, value)
    try:
        layer = Layer.model_validate(held)
    except ValidationError:
        raise InvalidValueError(_refused(part, value)) from None
    if layer.draws == "named" and layer.of.strip() and residues:
        named(layer.of, residues)
    return [*layers[:index], layer, *layers[index + 1 :]]


def acted(layers: Sequence[Layer], action: str) -> list[Layer] | None:
    """Return the list after ``add-layer`` or ``remove-layer:<k>``; None for ``reset-layers``.

    Raises
    ------
    InvalidValueError
        If the list would hold no layer or more than its most, or the action is not the list's.
    """
    verb, _, what = action.partition(":")
    if verb == "add-layer":
        if len(layers) >= MAX_LAYERS:
            raise InvalidValueError(f"A structure is drawn in {MAX_LAYERS} layers at most.")
        return [*layers, ADDED]
    if verb == "remove-layer" and what.isdigit():
        index = int(what)
        if index >= len(layers):
            raise InvalidValueError(f"The list holds no layer {index + 1}.")
        if len(layers) == 1:
            raise InvalidValueError(ONE_LEAST)
        return [*layers[:index], *layers[index + 1 :]]
    if verb == "reset-layers":
        return None
    raise InvalidValueError(f"The layers have no action {action}.")


def _choice(
    id: str, label: str, value: str, held: str | None, offered: Mapping[str, str]
) -> FormField:
    return FormField(
        id=id,
        label=label,
        kind="choice",
        value=value,
        choices=[Choice(value=key, label=title) for key, title in offered.items()],
        held=held,
    )


def _value(part: str, value: object) -> object:
    if part == "opacity":
        if isinstance(value, bool) or not isinstance(value, int | float | str):
            raise InvalidValueError(f"An opacity is a number, 0.1 ≤ opacity ≤ 1, not {value}.")
        try:
            return float(value)
        except ValueError:
            raise InvalidValueError(
                f"An opacity is a number, 0.1 ≤ opacity ≤ 1, not {value}."
            ) from None
    if part == "tint" and isinstance(value, str):
        return value.strip().lower()
    return value if isinstance(value, str) else str(value)


def _refused(part: str, value: object) -> str:
    if part == "draws":
        return (
            "A layer draws everything, one chain, the charged residues, the tool's residues "
            f"or residues named, not {value}."
        )
    offered = {"style": STYLES, "colour": COLOURS}.get(part)
    if offered is not None:
        return f"A layer's {part} is {listed(list(offered.values()), 'or')}, not {value}."
    if part == "opacity":
        return f"An opacity is a number, 0.1 ≤ opacity ≤ 1, not {value}."
    if part == "tint":
        return f"A colour is # and six hex digits, such as #5b3fd6, not {value}."
    return "A layer's residues or chain take 256 characters at most."
