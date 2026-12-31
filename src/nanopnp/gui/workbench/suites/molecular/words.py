"""What Molecular's reads and writes say and take: the fields' ids, the words, the values typed."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.molecular import (
    PQR_SUFFIX,
    STRUCTURE_SUFFIXES,
    TRAJECTORY_SUFFIXES,
    MolecularModel,
    draft,
    estimate,
    placed_in_membrane,
)
from nanopnp.gui.web.molview import residues
from nanopnp.gui.web.screens import SUITES

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool
    from nanopnp.structure.orient import Placement

NAME = "molecular"
"""The plugin Molecular's front end reads and writes through."""

SOURCE = "structure.source.path"
CHAINS = "structure.source.chains"
BAR_STOPS = 5
# A PQR file is another model's: it carries the charges and radii that this model's stages compute.
HAS_STRUCTURE = "This model uses a structure. Create a new model for a PQR file."
# A molecule that takes no file dropped, as Meso's, points to Prepare alone.
EMPTY_ELSEWHERE = "No structure yet. Choose its file in Prepare structure."
UNBUILT_RMSD = "Build the ensemble to see each frame's RMSD."
PQR_RMSD = "A PQR file has one frame, so there is no RMSD to show."


def label_of_field(field: str) -> str:
    """Return the words a field of Molecular's forms is named by."""
    words = field.rpartition(".")[2].replace("_", " ")
    return f"{words[:1].upper()}{words[1:]}"


def _found(model: MolecularModel, text: str) -> str:
    # A residue typed as A:57, GLU 57 or 57: the first chain's that matches.
    drawn = residues(model)
    wanted = text.upper().replace(",", " ").split()
    for key, _ in drawn:
        if key.upper() == text.upper():
            return key
    if wanted:
        number = wanted[-1]
        name = wanted[0] if len(wanted) > 1 else None
        for key, label in drawn:
            resname, _, rest = label.partition(" ")
            if rest.split(",")[0].upper() == number and (name is None or resname.upper() == name):
                return key
    raise InvalidValueError(
        f"The structure has no residue {text}. Enter one as GLU 57, 57 or A:57."
    )


def _bar(positive: str, text: Any) -> dict[str, Any]:  # noqa: ANN401 - the look's text
    colours = lookup_table("diverging")
    if positive == "blue":
        colours = colours[::-1]
    last = len(colours) - 1
    stops = [colours[round(k * last / (BAR_STOPS - 1))] for k in range(BAR_STOPS)]
    return {
        "title": "Residue charge",
        "low": f"\N{LESS-THAN OR EQUAL TO} {text(-1.0, 'e', exact=True)}",
        "high": f"\N{GREATER-THAN OR EQUAL TO} +{text(1.0, 'e', exact=True)}",
        "stops": [f"#{int(c[0]):02x}{int(c[1]):02x}{int(c[2]):02x}" for c in stops],
    }


def _transform(placed: Placement) -> dict[str, object]:
    # MolViewSpec's rotation is the matrix in column-major order; the shift is in Å.
    return {
        "rotation": [float(each) for each in placed.rotation.T.reshape(-1)],
        "translation": [float(each) for each in placed.shift_a],
    }


def _moved(model: MolecularModel, verb: str) -> None:
    # Prepare's draft turned: flipped end for end, or onto the estimated axis.
    if verb == "flip":
        draft(model).flip()
        return
    tilt, azimuth, _ = estimate(model, draft(model))
    draft(model).update(tilt=tilt, azimuth=azimuth, typed=True)


def _variation_bar(text: Any, most_nm: float) -> dict[str, Any]:  # noqa: ANN401 - the look's text
    colours = lookup_table("viridis")
    last = len(colours) - 1
    stops = [colours[round(k * last / (BAR_STOPS - 1))] for k in range(BAR_STOPS)]
    return {
        "title": "Variation over the frames",
        "low": text(0.0, "nm"),
        "high": text(most_nm, "nm"),
        "stops": [f"#{int(c[0]):02x}{int(c[1]):02x}{int(c[2]):02x}" for c in stops],
    }


@dataclass(frozen=True)
class _Frames:
    # The frames the structure's stage recorded: each one's RMSD, index in the file and time.
    rmsd_nm: tuple[float, ...]
    indices: tuple[int, ...]
    times_ns: tuple[float, ...]
    available: int


def _recorded_frames(model: MolecularModel) -> _Frames | None:
    stored = model.artefacts().get("structure")
    if stored is None:
        return None
    summary = stored.summary
    rmsd = (summary.get("superposition") or {}).get("rmsd_nm")
    frames = summary.get("frames") or {}
    indices = frames.get("indices")
    times = frames.get("times_ns")
    if not (isinstance(rmsd, list) and isinstance(indices, list) and isinstance(times, list)):
        return None
    if not rmsd or len(rmsd) != len(indices) or len(times) != len(indices):
        return None
    return _Frames(
        rmsd_nm=tuple(float(each) for each in rmsd),
        indices=tuple(int(each) for each in indices),
        times_ns=tuple(float(each) for each in times),
        available=int(frames.get("available", len(indices))),
    )


def _rmsd_range(rmsd_nm: tuple[float, ...] | list[float]) -> tuple[float, float]:
    # From just below zero, so the first frame's marker shows whole, in round steps: a fitted
    # range's six figures, as -0.00137225, outgrew its box.
    top = max(rmsd_nm, default=0.0)
    if top <= 0.0:
        return (-0.05, 1.0)
    least = top / 20.0
    power = 10.0 ** math.floor(math.log10(least))
    pad = next(step * power for step in (1.0, 2.0, 5.0, 10.0) if step * power >= least)
    return (-pad, (math.ceil(top / pad) + 1) * pad)


def _no_rmsd(model: MolecularModel) -> str:
    if model.pqr() is not None and not model.has_structure():
        return PQR_RMSD
    return UNBUILT_RMSD if model.has_structure() else EMPTY_ELSEWHERE


def _in_hand(edit: dict[str, Any]) -> dict[str, object] | None:
    # Charge edit's edit in hand as an entry of the model's edits; None until it is whole.
    residue, kind = edit["residue"], str(edit["kind"])
    value = edit["state"] if kind == "state" else edit["number"]
    if not residue or value is None or value == "":
        return None
    if kind == "charge_change_e":
        number = float(str(value))
        if not number.is_integer():
            return None
        value = int(number)
    return {"residue": str(residue), kind: value}


def _over_frames(values: tuple[float, ...], text: Any, *, signed: bool = False) -> str:  # noqa: ANN401 - the look's text
    # One value where every frame shares it, else the frames' lowest and highest.
    def said(value: float) -> str:
        shown = str(text(value, "e"))
        return f"+{shown}" if signed and value > 0 else shown

    if not values:
        return "unknown"
    low, high = min(values), max(values)
    return said(low) if low == high else f"{said(low)} to {said(high)} over the frames"


def _empty() -> dict[str, Any]:
    return {"metadata": {"version": "1.4"}, "root": {"kind": "root", "children": []}}


def _chains_as(model: MolecularModel, file: Path) -> dict[str, str]:
    # The model's chains as the file it comes to name calls them, where it names any.
    chains = model.chains_in(file)
    return {} if chains == "all" else {CHAINS: chains}


def _height_hint(model: MolecularModel, kept: bool) -> str | None:
    # What the box *Centre, z* holds, or an empty one would, where the file's height counts.
    opm = placed_in_membrane(model.raw_source())
    if kept:
        return (
            "Kept from the OPM file, whose membrane is centred at z = 0."
            if opm
            else "Kept from the source file."
        )
    return "Blank: position in the OPM file." if opm else None


def _name_file(model: MolecularModel, file: Path, path: str) -> None:
    # The model comes to name the file, and each linked variant that reads the file through it
    # with chains of its own names them as the file does.
    model.project.models.name_structure(
        model.name,
        {SOURCE: path, **_chains_as(model, file)},
        lambda chains: model.chains_in(file, model.source_chains(chains)),
    )


def _empty_model(model: MolecularModel) -> bool:
    # A model whose file loads and names neither a structure nor a PQR file.
    return model.case() is not None and not model.has_structure() and model.pqr() is None


def _source_suffixes(model: MolecularModel) -> tuple[str, ...]:
    # What the structure file's field takes: a PQR file too, while the model reads no file.
    return (*STRUCTURE_SUFFIXES, PQR_SUFFIX) if _empty_model(model) else STRUCTURE_SUFFIXES


def _is_pqr(name: str) -> bool:
    return name.lower().endswith(PQR_SUFFIX)


def _named(model: MolecularModel, field: str, name: str) -> None:
    # A file whose name is no structure, or no trajectory, is refused before it is copied.
    structure = field == SOURCE
    if structure and _is_pqr(name):
        if model.has_structure():
            raise InvalidValueError(HAS_STRUCTURE)
        # One that reads a PQR file already refuses every file, in words of its own.
        return
    suffixes = _source_suffixes(model) if structure else TRAJECTORY_SUFFIXES
    if not name.lower().endswith(suffixes):
        what = "structure file" if structure else "trajectory"
        raise InvalidValueError(f"A {what} is {listed(suffixes, 'or')}, not {name or 'unnamed'}.")


def _file_url(model: str, what: str, **query: str) -> str:
    return f"api/read/{NAME}/file?{urlencode({'model': model, 'what': what, **query})}"


def _choices(values: Any) -> str:  # noqa: ANN401 - any iterable of words
    return listed([str(value) for value in values], "or")


def _float(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float | str):
        raise InvalidValueError(f"{label} is a number, not {value}.")
    try:
        number = float(value)
    except ValueError:
        raise InvalidValueError(f"{label} is a number, not {value}.") from None
    if not math.isfinite(number):
        raise InvalidValueError(f"{label} is a finite number, not {value}.")
    return number


def _number(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Molecular has no tool {tool}.")
    return found
