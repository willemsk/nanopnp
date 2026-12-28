"""The comparison with the paper: its published and measured tables, its bands, cases and record."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import yaml

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.core.errors import InvalidValueError, MissingFileError, listed
from nanopnp.core.hashing import JSONValue, decode_floats
from nanopnp.core.paths import REFERENCE_DATA_VARIABLE, profile_file, reference_file
from nanopnp.core.stages import MissingExtraError
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.post.qoi import rectification_ratio
from nanopnp.validation.costs import environment_record

__all__ = [
    "BIASES_V",
    "FIGURE_PATH",
    "FRAMES",
    "FROZEN_POINTS",
    "MEASURED",
    "MEASURED_FILE",
    "PUBLISHED",
    "PUBLISHED_FILE",
    "RECORD_PATH",
    "RELATIVE_BANDS",
    "SALTS_M",
    "SCHEMA",
    "TRANSPORT_BANDS",
    "Column",
    "band",
    "compare",
    "figure",
    "main",
    "markdown",
    "read_measured",
    "read_published",
    "relabel_frame",
    "write_cases",
]

logger = logging.getLogger(__name__)

RELATIVE_BANDS = (0.01, 0.02, 0.05, 0.10, 0.20)
TRANSPORT_BANDS = (0.005, 0.01, 0.02, 0.05)
"""The bands, set before any run: relative, and absolute for the transport number. No band
passes or fails."""

SALTS_M = (0.05, 0.5, 3.0)
BIASES_V = (-0.2, -0.15, -0.1, -0.05, 0.01, 0.05, 0.1, 0.15, 0.2)
FROZEN_POINTS = ((0.05, -0.2), (0.05, 0.2), (0.5, 0.05), (3.0, -0.2), (3.0, 0.2))
"""The grid, and the five frozen points in the order of ``comsol-ladder.sweep.yaml``'s
``case`` axis."""

PUBLISHED_FILE = "fluxes_v8_NaCl_ePNP-NS_5mM_to_5M_-500mV_to+500mV.csv"
MEASURED_FILE = "fluxes_exp_25C.csv"
STRUCTURE_FILE = "prod5_clya_as.pdb"
TRAJECTORY_FILE = "prod5_clya_as.dcd"
FRAMES = tuple(f"prod5_protein_aligned_100ps_{number:02d}.pdb.pqr" for number in range(50, 100))
"""The reference folder's files: the paper's 50 charge frames are trajectory frames 50 to 99
(``knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md``)."""

RECORD_PATH = Path("docs/project/paper-comparison.json")
FIGURE_PATH = Path("docs/project/paper-comparison.svg")
SCHEMA = "nanopnp/paper-comparison/v0.8"

FROZEN_CASE = Path("docs/validation/cases/clya-0.5M-plus50mV.case.yaml")
CASE_FILE = "clya-as.case.yaml"
GENERATED_CASE_FILE = "clya-as-generated.case.yaml"
SWEEP_FILE = "clya-as-close.sweep.yaml"
GENERATED_SWEEP_FILE = "clya-as-generated.sweep.yaml"
BUNDLE_FILE = "clya-as-frames-50-99.pqr"
PROTOMERS = 12

_CASE_KEYS = ("electrolyte", "boundary_conditions", "physics", "numerics", "outputs")
_SALT_PATH = "electrolyte.concentration_M"
_BIAS_PATH = "boundary_conditions.bias_V"
_MODULE = "nanopnp.validation.paper"

_DIRECTORY = re.compile(r"(?:[A-Za-z]:)?[/\\](?:[^\s/\\'\"]+[/\\])+(?=[^\s/\\'\"]+)")
# The atom line of the paper's frames, read by whitespace as `charge/pqr.py:_fields` reads it:
# record, serial, atom, residue, chain, residue number. The chain is one character.
_ATOM = re.compile(r"^(?:ATOM|HETATM)\s*\d+\s+\S+\s+\S+\s+(\S)\s+(-?\d+)[A-Za-z]?\s")


@dataclass(frozen=True)
class Column:
    """A table's column: its name in the header, its factor to SI and its sign against ours."""

    name: str
    factor: float
    sign: int = 1


# The paper's current is positive at a positive bias, as ours is (section 6.7's NOTE), and its
# water flow and conductance take the same signs as our record's.
PUBLISHED = {
    "current_A": Column("current (pA)", 1e-12),
    "conductance_S": Column("conductance (nS)", 1e-9),
    "eof_m3_s": Column("current_water (nm^3/ns)", 1e-18),
}
PUBLISHED_CATION = Column("current_cation (pA)", 1e-12)
PUBLISHED_HEADER = (
    "c_salt (mM)",
    "V_bias (mV)",
    "current (pA)",
    "current_cation (pA)",
    "current_anion (pA)",
    "conductance (nS)",
    "conductance_cation (nS)",
    "conductance_anion (nS)",
    "current_water (nm^3/ns)",
    "conductance_water (nm^3/(ns*V))",
)

MEASURED = {
    "measured_A": Column("Current (pA)", 1e-12),
    "sd_A": Column("Current SD (pA)", 1e-12),
}
MEASURED_HEADER = (
    "c_salt (mM)",
    "V_bias (mV)",
    "Current (pA)",
    "Current SD (pA)",
    "Conductance (nS)",
    "Conductance SD (nS)",
)

RELATIVE = ("current_A", "conductance_S", "eof_m3_s")
QUANTITIES = ("current_A", "conductance_S", "transport_number", "eof_m3_s")

Key = tuple[float, float]


def _key(concentration_M: float, bias_V: float) -> Key:
    # The paper's biases carry rounding (-175.00000000000003 mV): a point is read to a nanovolt.
    return (round(concentration_M, 9), round(bias_V, 9))


def band(difference: float, edges: Sequence[float]) -> float | None:
    """Return the first edge ``difference`` does not exceed, or None beyond the last."""
    if not math.isfinite(difference):
        return None
    for edge in edges:
        if difference <= edge:
            return edge
    return None


def _table(path: Path, header: Sequence[str]) -> list[dict[str, float]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    comments = [line for line in lines if line.startswith("%")]
    if not comments:
        raise InvalidValueError(f"{path} has no '%' header line naming its columns.")
    names = _fields_of(comments[-1].lstrip("% "))
    if tuple(names) != tuple(header):
        raise InvalidValueError(
            f"{path}'s columns are {listed(names)}, and the comparison declares {listed(header)}. "
            "A column "
            "read under another name gives another quantity's number."
        )
    rows = []
    for row in (_fields_of(line) for line in lines if line.strip() and not line.startswith("%")):
        if len(row) != len(names):
            raise InvalidValueError(
                f"{path} has a row of {len(row)} fields under a header of {len(names)}: {row}."
            )
        rows.append({name: float(value) for name, value in zip(names, row, strict=True)})
    return rows


def _fields_of(line: str) -> list[str]:
    return [field.strip() for field in line.split(",")]


def read_published(path: Path) -> dict[Key, dict[str, float]]:
    """Return the paper's table by (concentration_M, bias_V), each quantity in SI and our sign.

    The rows at zero bias are left out: their conductance is undefined and their transport
    number a ratio of two round-off currents.
    """
    published: dict[Key, dict[str, float]] = {}
    for row in _table(path, PUBLISHED_HEADER):
        if row["V_bias (mV)"] == 0.0:
            continue
        values = {
            key: column.sign * column.factor * row[column.name] for key, column in PUBLISHED.items()
        }
        cation = PUBLISHED_CATION.sign * PUBLISHED_CATION.factor * row[PUBLISHED_CATION.name]
        values["transport_number"] = cation / values["current_A"]
        published[_key(row["c_salt (mM)"] * 1e-3, row["V_bias (mV)"] * 1e-3)] = values
    return published


def read_measured(path: Path) -> dict[Key, dict[str, float]]:
    """Return the measured currents by (concentration_M, bias_V), in SI and our sign."""
    measured: dict[Key, dict[str, float]] = {}
    for row in _table(path, MEASURED_HEADER):
        values = {
            key: column.sign * column.factor * row[column.name] for key, column in MEASURED.items()
        }
        measured[_key(row["c_salt (mM)"] * 1e-3, row["V_bias (mV)"] * 1e-3)] = values
    return measured


def _rectifications(
    currents: Mapping[Key, float],
) -> dict[Key, float]:
    ratios = {}
    for (concentration, bias), current in currents.items():
        reverse = currents.get(_key(concentration, -bias))
        if bias > 0 and reverse is not None:
            ratios[(concentration, bias)] = rectification_ratio(current, reverse)
    return ratios


def relabel_frame(lines: Sequence[str]) -> list[str]:
    """Return a frame's atom lines, its protomers named A to L at each fall of the residue."""
    relabelled = []
    protomer = 0
    previous: int | None = None
    for line in lines:
        match = _ATOM.match(line)
        if match is None:
            raise InvalidValueError(
                f"The atom line {line.rstrip()!r} has no single-character chain before its "
                "residue number, which the relabelling reads."
            )
        residue = int(match.group(2))
        if previous is not None and residue < previous:
            protomer += 1
        previous = residue
        if protomer >= PROTOMERS:
            break
        start = match.start(1)
        relabelled.append(f"{line[:start]}{chr(ord('A') + protomer)}{line[start + 1 :]}")
    if protomer + 1 != PROTOMERS:
        raise InvalidValueError(
            f"The frame's residue number falls {protomer} times: {protomer + 1} protomers, where "
            f"ClyA-AS has {PROTOMERS}. Relabelled, its chains do not match the structure's."
        )
    return relabelled


def _bundle(frames: Sequence[Path], target: Path) -> Path:
    with target.open("w", encoding="utf-8") as handle:
        for model, path in enumerate(frames, start=1):
            atoms = [
                line
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.startswith(("ATOM", "HETATM"))
            ]
            handle.write(f"MODEL     {model:>4}\n")
            handle.writelines(f"{line}\n" for line in relabel_frame(atoms))
            handle.write("ENDMDL\n")
    return target


def _reference(name: str) -> Path:
    path = reference_file(name)
    if path is None:
        raise MissingFileError(
            f"The reference file {name} is not in ${REFERENCE_DATA_VARIABLE}. The comparison reads "
            "the paper's data and its charge frames from that folder."
        )
    return path


def write_cases(directory: Path, repository: Path | None = None) -> list[Path]:
    """Write the comparison's two cases, its two sweeps and the relabelled charge bundle."""
    root = repository or _repository()
    directory.mkdir(parents=True, exist_ok=True)
    frozen = yaml.safe_load((root / FROZEN_CASE).read_text(encoding="utf-8"))
    bundle = _bundle([_reference(name) for name in FRAMES], directory / BUNDLE_FILE)
    common = {key: frozen[key] for key in _CASE_KEYS}
    pqr = {"path": str(bundle.resolve()), "format": "pqr"}
    reference_case = {
        "schema": "nanopnp/case/v0.10",
        "name": "clya-as",
        "inputs": {"pqr": pqr, "profile": {"path": str(profile_file("clya_reference_profile"))}},
        **common,
    }
    generated_case = {
        "schema": "nanopnp/case/v0.10",
        "name": "clya-as-generated",
        "structure": {
            "source": {"path": str(_reference(STRUCTURE_FILE)), "variant": "ClyA-AS"},
            "ensemble": {"trajectory": str(_reference(TRAJECTORY_FILE)), "frames": {"count": 50}},
            "symmetry": {"point_group": "C12"},
        },
        "geometry": {"density": {"atoms": "as_loaded"}, "membrane": {"centre_z_nm": 0.0}},
        "inputs": {"pqr": pqr},
        **common,
    }
    close_sweep = {
        "schema": "nanopnp/sweep/v0.5",
        "name": "clya-as-close",
        "base": CASE_FILE,
        "workers": 1,
        "axes": [
            {"name": "bias", "path": _BIAS_PATH, "origin": 4, "values": list(BIASES_V)},
            {"name": "salt", "path": _SALT_PATH, "origin": 0, "values": list(SALTS_M)},
        ],
    }
    generated_sweep = {
        "schema": "nanopnp/sweep/v0.5",
        "name": "clya-as-generated",
        "base": GENERATED_CASE_FILE,
        "workers": 1,
        "axes": [
            {
                "name": "case",
                "origin": 2,
                "assignments": [
                    {_SALT_PATH: salt, _BIAS_PATH: bias} for salt, bias in FROZEN_POINTS
                ],
            }
        ],
    }
    written = [bundle]
    for name, document in (
        (CASE_FILE, reference_case),
        (GENERATED_CASE_FILE, generated_case),
        (SWEEP_FILE, close_sweep),
        (GENERATED_SWEEP_FILE, generated_sweep),
    ):
        path = directory / name
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        written.append(path)
    return written


def _point(row: Mapping[str, object]) -> Key:
    assignments = cast(Mapping[str, float], row["assignments"])
    return _key(float(assignments[_SALT_PATH]), float(assignments[_BIAS_PATH]))


def _difference(name: str, ours: float, published: float) -> float:
    if name == "transport_number":
        return abs(ours - published)
    return abs(ours - published) / abs(published)


def _edges(name: str) -> tuple[float, ...]:
    return TRANSPORT_BANDS if name == "transport_number" else RELATIVE_BANDS


def _solved(rows: Iterable[Mapping[str, object]]) -> dict[Key, Mapping[str, object]]:
    return {_point(row): row for row in rows}


def _error(member: Mapping[str, object]) -> object:
    # A refusal names the files of the machine that ran it; the committed record keeps their names.
    error = member.get("error")
    return _DIRECTORY.sub("", error) if isinstance(error, str) else error


def _quantities(row: Mapping[str, object]) -> Mapping[str, object]:
    return cast(Mapping[str, object], row.get("quantities") or {})


def compare(
    dataset: Mapping[str, object],
    generated: Mapping[str, object] | None,
    published: Mapping[Key, Mapping[str, float]],
    measured: Mapping[Key, Mapping[str, float]],
    bar: Mapping[str, object] | None,
    *,
    context: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Return the comparison's record: each point beside the paper's value and the measured one.

    Parameters
    ----------
    dataset, generated
        The collected datasets of the 27 points and of the five on the generated outline, their
        floats decoded.
    bar
        The mesh-error ladder's record at the centre point.
    context
        The commit the record is written at, the machine, stabilisation, element count and
        reference files' digests.
    """
    facts = dict(context or {})
    others = _solved(cast(Sequence[Mapping[str, object]], (generated or {}).get("rows") or []))
    rows = []
    currents: dict[Key, float] = {}
    for member in cast(Sequence[Mapping[str, object]], dataset["rows"]):
        key = _point(member)
        row: dict[str, object] = {
            "concentration_M": key[0],
            "bias_V": key[1],
            "status": member["status"],
            "nanopnp": _version_of(member),
        }
        rows.append(row)
        if member["status"] != "ok":
            row["error"] = _error(member)
            continue
        found = _quantities(member)
        if key not in published:
            raise InvalidValueError(
                f"The paper's table has no row at {key[0]:g} M and {1e3 * key[1]:+g} mV, a point "
                "of the sweep. Compare only the points the paper solved."
            )
        paper = published[key]
        row["clamp_activations"] = found.get("clamp_activations")
        row["quantities"] = {
            name: _entry(name, float(cast(float, found[name])), paper[name]) for name in QUANTITIES
        }
        ours_A = float(cast(float, found["current_A"]))
        currents[key] = ours_A
        if key in measured:
            row["measured"] = _measured(ours_A, paper["current_A"], measured[key])
        if key in others:
            row["generated"] = _generated(others[key], found, paper)
    rows.sort(key=lambda row: (cast(float, row["concentration_M"]), cast(float, row["bias_V"])))
    record: dict[str, object] = {
        "schema": SCHEMA,
        "commit": facts.get("commit"),
        "machine": facts.get("machine"),
        "stabilisation": facts.get("stabilisation"),
        "elements": facts.get("elements"),
        "references": facts.get("references", {}),
        "bands": {"relative": list(RELATIVE_BANDS), "transport_number": list(TRANSPORT_BANDS)},
        "rows": rows,
        "rectification": _rectification_rows(rows, currents, published),
        "mesh_error": None if bar is None else bar.get("mesh_error"),
        "mesh_error_notes": [] if bar is None else bar.get("notes", []),
        "machine_seconds": {
            "sweep": dataset.get("seconds"),
            "generated": None if generated is None else generated.get("seconds"),
            "bar": None if bar is None else bar.get("seconds"),
        },
    }
    return record


def _entry(name: str, ours: float, published: float) -> dict[str, float | None]:
    difference = _difference(name, ours, published)
    return {
        "ours": ours,
        "published": published,
        "difference": difference,
        "band": band(difference, _edges(name)),
    }


def _measured(
    ours_A: float, published_A: float, measured: Mapping[str, float]
) -> dict[str, float | None]:
    value = measured["measured_A"]
    ours = abs(ours_A - value) / abs(value)
    paper = abs(published_A - value) / abs(value)
    return {
        "measured_A": value,
        "sd_A": measured["sd_A"],
        "ours_difference": ours,
        "ours_band": band(ours, RELATIVE_BANDS),
        "published_difference": paper,
        "published_band": band(paper, RELATIVE_BANDS),
    }


def _generated(
    member: Mapping[str, object], ours: Mapping[str, object], paper: Mapping[str, float]
) -> dict[str, object]:
    entry: dict[str, object] = {"status": member["status"], "nanopnp": _version_of(member)}
    if member["status"] != "ok":
        entry["error"] = _error(member)
        return entry
    found = _quantities(member)
    quantities = {}
    for name in QUANTITIES:
        value = float(cast(float, found[name]))
        quantities[name] = {
            **_entry(name, value, paper[name]),
            "outline_difference": _difference(name, value, float(cast(float, ours[name]))),
        }
    entry["quantities"] = quantities
    return entry


def _rectification_rows(
    rows: Sequence[Mapping[str, object]],
    currents: Mapping[Key, float],
    published: Mapping[Key, Mapping[str, float]],
) -> list[dict[str, object]]:
    statuses = {
        _key(float(cast(float, row["concentration_M"])), float(cast(float, row["bias_V"]))): row[
            "status"
        ]
        for row in rows
    }
    ours = _rectifications(currents)
    paper = _rectifications({key: values["current_A"] for key, values in published.items()})
    entries: list[dict[str, object]] = []
    for concentration, bias in sorted(statuses):
        reverse = _key(concentration, -bias)
        if bias <= 0 or reverse not in statuses:
            continue
        entry: dict[str, object] = {"concentration_M": concentration, "bias_V": bias}
        if (concentration, bias) in ours:
            entry.update(
                _entry("rectification", ours[(concentration, bias)], paper[(concentration, bias)])
            )
        else:
            failed = [
                statuses[key] for key in ((concentration, bias), reverse) if statuses[key] != "ok"
            ]
            entry["status"] = failed[0]
        entries.append(entry)
    return entries


def _percent(value: object) -> str:
    return "" if value is None else f"{100 * float(cast(float, value)):.1f}"


def _banded(entry: Mapping[str, object], key: str = "difference", band_key: str = "band") -> str:
    difference = entry.get(key)
    if difference is None:
        return ""
    edge = entry.get(band_key)
    where = (
        f"over {100 * RELATIVE_BANDS[-1]:g} %"
        if edge is None
        else f"≤{100 * float(cast(float, edge)):g} %"
    )
    return f"{_percent(difference)} % ({where})"


def markdown(record: Mapping[str, object]) -> str:
    """Return the record's rows and rectification as Markdown tables, for the report."""
    lines = [
        "| c (M) | V (mV) | status | I ours (pA) | I paper (pA) | ΔI | G ours (nS) | ΔG "
        "| t₊ ours | t₊ paper | Δt₊ | Q ours (nm³/ns) | ΔQ | I measured (pA) | Δ ours, measured "
        "| Δ paper, measured | ΔI generated | nanopnp |",
        "|" + "---|" * 18,
    ]
    for row in cast(Sequence[Mapping[str, object]], record["rows"]):
        head = (
            f"| {float(cast(float, row['concentration_M'])):g} "
            f"| {1e3 * float(cast(float, row['bias_V'])):+.0f} | {row['status']} "
        )
        quantities = cast(Mapping[str, Mapping[str, object]], row.get("quantities") or {})
        version = str(row.get("nanopnp") or "not recorded")
        if not quantities:
            lines.append(head + "| " + " | ".join([*[""] * 14, version]) + " |")
            continue
        current, conductance = quantities["current_A"], quantities["conductance_S"]
        transport, flow = quantities["transport_number"], quantities["eof_m3_s"]
        measured = cast(Mapping[str, object], row.get("measured") or {})
        generated = cast(Mapping[str, object], row.get("generated") or {})
        other = cast(Mapping[str, Mapping[str, object]], generated.get("quantities") or {})
        cells = [
            f"{1e12 * float(cast(float, current['ours'])):.2f}",
            f"{1e12 * float(cast(float, current['published'])):.2f}",
            _banded(current),
            f"{1e9 * float(cast(float, conductance['ours'])):.3f}",
            _banded(conductance),
            f"{float(cast(float, transport['ours'])):.4f}",
            f"{float(cast(float, transport['published'])):.4f}",
            _absolute(transport),
            f"{1e18 * float(cast(float, flow['ours'])):.3f}",
            _banded(flow),
            ""
            if not measured
            else f"{1e12 * float(cast(float, measured['measured_A'])):.1f} ± "
            f"{1e12 * float(cast(float, measured['sd_A'])):.1f}",
            _banded(measured, "ours_difference", "ours_band") if measured else "",
            _banded(measured, "published_difference", "published_band") if measured else "",
            _banded(other["current_A"]) if other else str(generated.get("status", "")),
            version,
        ]
        lines.append(head + "| " + " | ".join(cells) + " |")
    lines += ["", "| c (M) | V (mV) | RR ours | RR paper | ΔRR |", "|---|---|---|---|---|"]
    for entry in cast(Sequence[Mapping[str, object]], record["rectification"]):
        head = (
            f"| {float(cast(float, entry['concentration_M'])):g} "
            f"| ±{1e3 * float(cast(float, entry['bias_V'])):.0f} "
        )
        if "ours" not in entry:
            lines.append(f"{head}| {entry.get('status')} | | |")
            continue
        lines.append(
            f"{head}| {float(cast(float, entry['ours'])):.3f} "
            f"| {float(cast(float, entry['published'])):.3f} | {_banded(entry)} |"
        )
    lines += [
        "",
        f"This table was written at the commit {record.get('commit') or 'unknown'}. The column "
        "*nanopnp* names the version that solved each point.",
    ]
    return "\n".join(lines) + "\n"


def _absolute(entry: Mapping[str, object]) -> str:
    edge = entry.get("band")
    where = f"over {TRANSPORT_BANDS[-1]:g}" if edge is None else f"≤{float(cast(float, edge)):g}"
    return f"{float(cast(float, entry['difference'])):.4f} ({where})"


def figure(record: Mapping[str, object], path: Path) -> Path:
    """Draw the current against the bias at each salt, and its difference from the paper's."""
    try:
        from matplotlib import rc_context
        from matplotlib.figure import Figure
    except ImportError as error:  # pragma: no cover - the plot extra is installed in development
        raise MissingExtraError(
            "The comparison's figure needs Matplotlib: install the 'plot' extra.",
            name="matplotlib",
        ) from error
    rows = cast(Sequence[Mapping[str, object]], record["rows"])
    with rc_context({"svg.hashsalt": SCHEMA, "font.size": 8}):
        drawn = Figure(figsize=(11, 6.5), layout="constrained")
        axes = drawn.subplots(2, len(SALTS_M), sharex=True)
        for column, salt in enumerate(SALTS_M):
            at = [
                row
                for row in rows
                if math.isclose(float(cast(float, row["concentration_M"])), salt)
            ]
            _panel(
                axes[0][column],
                axes[1][column],
                sorted(at, key=lambda row: float(cast(float, row["bias_V"]))),
            )
            axes[0][column].set_title(f"{salt:g} M NaCl")
            axes[1][column].set_xlabel("bias (mV)")
        axes[0][0].set_ylabel("current (pA)")
        axes[1][0].set_ylabel("current over the paper's, less one (%)")
        axes[0][0].legend(loc="upper left")
        stabilisation = record.get("stabilisation") or "unrecorded"
        drawn.suptitle(
            f"ClyA-AS beside Willems et al. 2020 (ePNP-NS, COMSOL) and the measured currents; "
            f"stabilisation {stabilisation}, {record.get('elements') or '?'} elements"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        drawn.savefig(path, metadata={"Date": None})
    return path


def _panel(upper: object, lower: object, rows: Sequence[Mapping[str, object]]) -> None:
    from matplotlib.axes import Axes

    top, bottom = cast(Axes, upper), cast(Axes, lower)
    solved = [row for row in rows if row.get("quantities")]

    def bias(row: Mapping[str, object]) -> float:
        return 1e3 * float(cast(float, row["bias_V"]))

    def current(row: Mapping[str, object], which: str) -> float:
        quantities = cast(Mapping[str, Mapping[str, float]], row["quantities"])
        return quantities["current_A"][which]

    paper = [current(row, "published") for row in solved]
    top.plot([bias(row) for row in solved], [1e12 * value for value in paper], "k--", label="paper")
    top.plot(
        [bias(row) for row in solved],
        [1e12 * current(row, "ours") for row in solved],
        "o-",
        color="C0",
        label="nanopnp",
    )
    bottom.plot(
        [bias(row) for row in solved],
        [
            100 * (current(row, "ours") - value) / value
            for row, value in zip(solved, paper, strict=True)
        ],
        "o-",
        color="C0",
    )
    measured = [row for row in solved if row.get("measured")]
    if measured:
        values = [cast(Mapping[str, float], row["measured"]) for row in measured]
        top.errorbar(
            [bias(row) for row in measured],
            [1e12 * value["measured_A"] for value in values],
            yerr=[1e12 * value["sd_A"] for value in values],
            fmt="s",
            color="C3",
            capsize=2,
            label="measured ± SD",
        )
        bottom.errorbar(
            [bias(row) for row in measured],
            [
                100 * (value["measured_A"] - current(row, "published")) / current(row, "published")
                for row, value in zip(measured, values, strict=True)
            ],
            yerr=[
                100 * value["sd_A"] / abs(current(row, "published"))
                for row, value in zip(measured, values, strict=True)
            ],
            fmt="s",
            color="C3",
            capsize=2,
        )
    generated = [
        row
        for row in solved
        if cast(Mapping[str, object], row.get("generated") or {}).get("quantities")
    ]
    if generated:
        others = [
            cast(
                Mapping[str, Mapping[str, float]],
                cast(Mapping[str, object], row["generated"])["quantities"],
            )
            for row in generated
        ]
        top.plot(
            [bias(row) for row in generated],
            [1e12 * other["current_A"]["ours"] for other in others],
            "D",
            mfc="none",
            color="C2",
            label="nanopnp, generated outline",
        )
        bottom.plot(
            [bias(row) for row in generated],
            [
                100
                * (other["current_A"]["ours"] - current(row, "published"))
                / current(row, "published")
                for row, other in zip(generated, others, strict=True)
            ],
            "D",
            mfc="none",
            color="C2",
        )
    failed = [row for row in rows if not row.get("quantities")]
    for row in failed:
        top.axvline(bias(row), color="0.6", lw=0.8, ls=":")
    top.axhline(0.0, color="0.8", lw=0.5)
    for edge in (0.05, 0.20):
        for sign in (1, -1):
            bottom.axhline(100 * sign * edge, color="0.75", lw=0.6, ls=":")
    bottom.axhline(0.0, color="0.5", lw=0.6)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _dataset(directory: Path) -> dict[str, object]:
    path = directory / "dataset.json"
    if not path.is_file():
        raise MissingFileError(f"{path} is absent: run `nanopnp sweep collect` on the sweep first.")
    raw = cast(JSONValue, json.loads(path.read_text(encoding="utf-8")))
    return cast(dict[str, object], decode_floats(raw))


def _manifest_of(row: Mapping[str, object]) -> Mapping[str, Mapping[str, object]] | None:
    directory = row.get("directory")
    if not isinstance(directory, str) or not (Path(directory) / MANIFEST_FILENAME).is_file():
        return None
    text = (Path(directory) / MANIFEST_FILENAME).read_text(encoding="utf-8")
    raw = cast(JSONValue, json.loads(text))
    return cast(Mapping[str, Mapping[str, object]], decode_floats(raw))


def _version_of(row: Mapping[str, object]) -> object:
    # The record is written after its runs, often on a later commit, so each names its own version.
    manifest = _manifest_of(row)
    if manifest is None:
        return None
    packages = manifest.get("environment", {}).get("packages")
    return packages.get("nanopnp") if isinstance(packages, Mapping) else None


def _run_facts(dataset: Mapping[str, object]) -> dict[str, object]:
    for row in cast(Sequence[Mapping[str, object]], dataset["rows"]):
        read = _manifest_of(row) if row["status"] == "ok" else None
        if read is not None:
            return {
                "stabilisation": read["stabilisation"].get("mode"),
                "elements": read["geometry_and_mesh"].get("elements"),
            }
    return {}


def _bar(case: Path, store: Path) -> dict[str, object]:  # pragma: no cover - solves the ladder
    result = Session(store=store).mesh_error(Case.load(case), meshes=3, ratio=1.25)
    summary = cast(dict[str, object], decode_floats(cast(JSONValue, dict(result.dataset.summary))))
    return {
        "meshes": 3,
        "ratio": 1.25,
        "mesh_error": summary.get("mesh_error"),
        "notes": summary.get("mesh_error_notes", []),
        "seconds": summary.get("seconds"),
        "rows": [
            {
                "status": row.get("status"),
                "quantities": row.get("quantities"),
                "elements": row.get("elements"),
            }
            for row in cast(Sequence[Mapping[str, object]], summary.get("rows") or [])
        ],
    }


def _repository() -> Path:
    return Path(__file__).resolve().parents[3]


def main(argv: Sequence[str] | None = None) -> int:
    """Write the comparison's cases, run its mesh-error bar, or write its record and figure."""
    parser = argparse.ArgumentParser(prog=f"python -m {_MODULE}")
    legs = parser.add_subparsers(dest="leg", required=True)
    cases = legs.add_parser("cases")
    cases.add_argument("--out", type=Path, required=True)
    cases.add_argument("--repository", type=Path, default=_repository())
    bar = legs.add_parser("bar")
    bar.add_argument("--case", type=Path, required=True)
    bar.add_argument("--store", type=Path, required=True)
    bar.add_argument("--out", type=Path, required=True)
    table = legs.add_parser("table")
    table.add_argument("--sweep", type=Path, required=True)
    table.add_argument("--generated", type=Path, default=None)
    table.add_argument("--bar", type=Path, default=None)
    table.add_argument("--repository", type=Path, default=_repository())
    table.add_argument("--markdown", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.leg == "cases":
        for path in write_cases(args.out, args.repository):
            logger.info("wrote %s", path)
        return 0
    if args.leg == "bar":  # pragma: no cover - solves the ladder
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps(_bar(args.case, args.store), indent=2) + "\n", encoding="utf-8"
        )
        logger.info("wrote %s", args.out)
        return 0
    dataset = _dataset(args.sweep)
    generated = None if args.generated is None else _dataset(args.generated)
    bar_record = (
        None
        if args.bar is None
        else cast(dict[str, object], json.loads(args.bar.read_text(encoding="utf-8")))
    )
    names = (PUBLISHED_FILE, MEASURED_FILE, STRUCTURE_FILE, TRAJECTORY_FILE, *FRAMES)
    context = {
        **_run_facts(dataset),
        "machine": environment_record(args.repository),
        "references": {name: _sha256(_reference(name)) for name in names},
    }
    context["commit"] = cast(Mapping[str, object], context["machine"]).get("commit")
    record = compare(
        dataset,
        generated,
        read_published(_reference(PUBLISHED_FILE)),
        read_measured(_reference(MEASURED_FILE)),
        bar_record,
        context=context,
    )
    out = args.repository / RECORD_PATH
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    logger.info("wrote %s", out)
    logger.info("wrote %s", figure(record, args.repository / FIGURE_PATH))
    if args.markdown is not None:
        args.markdown.write_text(markdown(record), encoding="utf-8")
        logger.info("wrote %s", args.markdown)
    return 0


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    raise SystemExit(main())
