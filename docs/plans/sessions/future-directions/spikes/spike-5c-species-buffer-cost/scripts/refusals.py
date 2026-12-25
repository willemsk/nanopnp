"""Ask the program for what Parts I and II need and a case cannot state, and record its word."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import yaml
from lab import CASES, RESULTS

from nanopnp import Case, Session, Store
from nanopnp.core.errors import NanopnpError
from nanopnp.core.paths import correction_file
from nanopnp.materials.corrections import parse_corrections

SODIUM = {"name": "Na+", "z": 1}
CHLORIDE = {"name": "Cl-", "z": -1}


def _case(**edits: Any) -> Callable[[], object]:  # noqa: ANN401
    def ask() -> object:
        case = Case.load(CASES / "k1.case.yaml").with_(
            {name.replace("__", "."): value for name, value in edits.items()}
        )
        # What a run hands the solve stage: the case checked, resolved and meshed.
        with TemporaryDirectory() as folder:
            return Session(Store(folder)).inputs(case, "solve").resolved.name

    return ask


def _corrections(change: Callable[[dict[str, Any]], None]) -> Callable[[], object]:
    def ask() -> object:
        path = correction_file("willems2020_nacl")
        document = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        change(document)
        return parse_corrections(yaml.safe_dump(document), "a changed willems2020_nacl")

    return ask


def _add_neutral(document: dict[str, Any]) -> None:
    document["species"]["Tris0"] = {"z": 0, "diffusivity": {"D0": 8.0e-10}}


def _add_reaction(document: dict[str, Any]) -> None:
    document["reactions"] = [{"acid": "HB", "base": "B-", "pK_a": 4.76}]


ASKED: dict[str, Callable[[], object]] = {
    "a third species in a case": _case(
        electrolyte__species=[SODIUM, CHLORIDE, {"name": "T+", "z": 1}]
    ),
    "a neutral species in a case": _case(
        electrolyte__species=[SODIUM, CHLORIDE, {"name": "N0", "z": 0}]
    ),
    "a concentration of its own for a species": _case(
        electrolyte__species=[{**SODIUM, "concentration_M": 0.15}, CHLORIDE]
    ),
    "a composition for each reservoir": _case(
        electrolyte__reservoirs={"cis": {"Na+": 0.15, "Cl-": 0.165}}
    ),
    "the iterative solver": _case(numerics__linear__solver="split-gmres"),
    "a species without fits in a corrections file": _corrections(_add_neutral),
    "an acid-base pair in a corrections file": _corrections(_add_reaction),
}


def main() -> None:
    """Write ``results/refusals.txt``."""
    lines = []
    for what, ask in ASKED.items():
        try:
            ask()
        except (NanopnpError, ValueError) as error:
            text = " ".join(str(error).split())
            lines.append(f"{what}: refused, {type(error).__name__}: {text[:600]}")
        except KeyError as error:
            # No refusal: the program looks the species up in the corrections file and fails.
            lines.append(f"{what}: accepted by the schema, then an uncaught KeyError: {error}")
        else:
            lines.append(f"{what}: accepted")
    (RESULTS / "refusals.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
