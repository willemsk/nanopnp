"""The pore's project, Molecular's fixture (WP8.08's D13): chains A to L of the 2WCD file.

    uv run python .claude/scripts/gui/pore.py <folder> [--residues 100:130]

``build(folder, residues=None)`` writes a project ``pore`` into ``folder``, a missing or empty
folder, and returns it. It cuts the ATOM records of chains A to L of
``tests/data/structures/2wcd.pdb.gz``, to the residues ``(first, last)`` where given, into the
project's inputs, and holds two molecular models and no study:

- ``pore`` reads the file as deposited, point group C12. Its first build is refused by the
  orientation check, since the deposited file lies tilted from the z axis.
- ``pore-prepared`` reads ``prepared_pore``'s file of it, the *cis* end the wider, and its store
  holds it built to its protonation.

VER-106's test serves the project of residues 100 to 130 (``tests/tier1/gui_molecular.py``); the
measures and the digest the whole chains.
"""

from __future__ import annotations

import argparse
import gzip
import sys
from pathlib import Path
from typing import Any

import yaml

from nanopnp.api.project import Project
from nanopnp.structure.orient import prepared_pore

ROOT = Path(__file__).resolve().parents[3]
DEPOSITED = ROOT / "tests" / "data" / "structures" / "2wcd.pdb.gz"
CHAINS = "ABCDEFGHIJKL"
POINT_GROUP = "C12"
MODEL = "pore"
PREPARED = "pore-prepared"


def cut(residues: tuple[int, int] | None = None) -> str:
    """Return the ATOM records of chains A to L, to ``residues`` where given, as a PDB file."""
    with gzip.open(DEPOSITED, "rt", encoding="ascii") as handle:
        kept = [
            line.rstrip("\n")
            for line in handle
            if line.startswith("ATOM")
            and line[21] in CHAINS
            and (residues is None or residues[0] <= int(line[22:26]) <= residues[1])
        ]
    return "\n".join([*kept, "END", ""])


def build(folder: str | Path, residues: tuple[int, int] | None = None) -> Path:
    """Write the pore's project into ``folder`` and return its root."""
    project = Project.create(folder, "pore")
    staged = project.root / f"{MODEL}.pdb"
    staged.write_text(cut(residues), encoding="ascii")
    deposited = project.inputs.add(staged)
    staged.unlink()
    prepared = prepared_pore(deposited, directory=deposited.parent, cis_end="wider")
    for name, source in ((MODEL, deposited), (PREPARED, prepared)):
        location = project.models.new("molecular", name)
        body: dict[str, Any] = yaml.safe_load(location.read_text(encoding="utf-8"))
        body["structure"] = {
            "source": {"path": project.inputs.path_for("molecular", source)},
            "symmetry": {"point_group": POINT_GROUP},
        }
        # The model is written whole: a value set alone is refused until the block forms a case.
        location.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    project = Project.open(project.root)
    case = project.models.build_case("molecular", PREPARED)
    session = project.session()
    session.write = False
    session.run(case, upto="protonation")
    return project.root


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("folder", type=Path, help="A missing or empty folder.")
    parser.add_argument("--residues", default=None, help="The first and last residue, as 100:130.")
    args = parser.parse_args(argv)
    residues = None
    if args.residues is not None:
        first, _, last = args.residues.partition(":")
        residues = (int(first), int(last))
    print(build(args.folder, residues))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
