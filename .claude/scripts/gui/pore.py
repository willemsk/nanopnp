"""The pore's project, Molecular's fixture (WP8.08's D13): chains A to L of the 2WCD file.

    uv run python .claude/scripts/gui/pore.py <folder> [--residues 100:130]
    uv run python .claude/scripts/gui/pore.py --example data/structures/clya-2wcd.pdb.gz

``build(folder, residues=None)`` writes a project ``pore`` into ``folder``, a missing or empty
folder, and returns it. It cuts the ATOM records of chains A to L of
``tests/data/structures/2wcd.pdb.gz``, to the residues ``(first, last)`` where given, into the
project's inputs, and holds three molecular models, a continuum model and no study:

- ``pore`` reads the file as deposited, point group C12. Its first build is refused by the
  orientation check, since the deposited file lies tilted from the z axis.
- ``pore-prepared`` reads ``prepared_pore``'s file of it, the *cis* end the wider, and its store
  holds it built to its protonation.
- ``pore-frames`` reads the prepared file's atoms as three ``MODEL`` records, each chain of the
  second and the third moved whole away from the axis by the size of a seeded normal draw of
  0.02 nm, point group C12, and its store holds it built to its protonation: an ensemble of
  three frames (WP8.14's D13).
- the continuum model ``pore`` holds no value of its own and is built over ``pore-prepared``.
  Its store holds it walked to its charge, as Meso builds it, with the walk's run record, from
  which Charge map draws the deployed charge.

VER-106's and VER-107's tests serve the project of residues 100 to 130
(``tests/gui/gui_molecular.py``, ``tests/gui/gui_meso.py``); the measures and the digest the
whole chains.
"""

from __future__ import annotations

import argparse
import gzip
import sys
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from nanopnp.api.project import Project
from nanopnp.api.session import Session
from nanopnp.io.project import STORE_FOLDER
from nanopnp.io.store import Store
from nanopnp.structure.orient import prepared_pore

ROOT = Path(__file__).resolve().parents[3]
DEPOSITED = ROOT / "tests" / "data" / "structures" / "2wcd.pdb.gz"
CHAINS = "ABCDEFGHIJKL"
POINT_GROUP = "C12"
MODEL = "pore"
PREPARED = "pore-prepared"
FRAMES = "pore-frames"
FRAME_COUNT = 3
SPREAD_A = 0.2
"""The standard deviation of each displaced chain's outward move, in Å: 0.02 nm."""
SEED = 814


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


def example() -> str:
    """Return the structure that the install ships as ``data/structures/clya-2wcd.pdb.gz``."""
    return (
        "REMARK   1 PDB ENTRY 2WCD (CLYA, DOI 10.1038/NATURE08026), CHAINS A TO L.\n"
        "REMARK   1 FROM THE WWPDB ARCHIVE, CC0 1.0. THE ATOM RECORDS ARE AS DEPOSITED.\n" + cut()
    )


def frames(prepared: Path) -> str:
    """Return the prepared file's atoms as three models, the second and third displaced."""
    lines = prepared.read_text(encoding="ascii").splitlines()
    head = [line for line in lines if line.startswith(("HEADER", "TITLE", "CRYST1", "REMARK"))]
    atoms = [line for line in lines if line.startswith(("ATOM", "HETATM"))]
    xyz = np.array([[float(a[30:38]), float(a[38:46]), float(a[46:54])] for a in atoms])
    # Each chain moves whole and away from the axis: PDB2PQR rebuilds a side chain whose bonds a
    # draw bent, and turns one a draw pushed against its neighbour, in the same chain or the next.
    chains, chain = np.unique([atom[21] for atom in atoms], return_inverse=True)
    centre = xyz[:, :2].mean(axis=0)
    outward = np.zeros((len(chains), 3))
    for k in range(len(chains)):
        away = xyz[chain == k, :2].mean(axis=0) - centre
        outward[k, :2] = away / np.linalg.norm(away)
    draws = np.random.default_rng(SEED)
    written = list(head)
    for frame in range(FRAME_COUNT):
        amounts = np.abs(draws.normal(0.0, SPREAD_A, len(chains)))
        moved = xyz if frame == 0 else xyz + (amounts[:, None] * outward)[chain]
        written.append(f"MODEL     {frame + 1:>4}")
        written += [
            f"{atom[:30]}{x:8.3f}{y:8.3f}{z:8.3f}{atom[54:]}"
            for atom, (x, y, z) in zip(atoms, moved, strict=True)
        ]
        written.append("ENDMDL")
    return "\n".join([*written, "END", ""])


def build(folder: str | Path, residues: tuple[int, int] | None = None) -> Path:
    """Write the pore's project into ``folder`` and return its root."""
    project = Project.create(folder, "pore")
    staged = project.root / f"{MODEL}.pdb"
    staged.write_text(cut(residues), encoding="ascii")
    deposited = project.inputs.add(staged)
    staged.unlink()
    prepared = prepared_pore(deposited, directory=deposited.parent, cis_end="wider")
    staged = project.root / f"{FRAMES}.pdb"
    staged.write_text(frames(prepared), encoding="ascii")
    framed = project.inputs.add(staged)
    staged.unlink()
    for name, source in ((MODEL, deposited), (PREPARED, prepared), (FRAMES, framed)):
        location = project.models.new("molecular", name)
        body: dict[str, Any] = yaml.safe_load(location.read_text(encoding="utf-8"))
        body["structure"] = {
            "source": {"path": project.inputs.path_for("molecular", source)},
            "symmetry": {"point_group": POINT_GROUP},
        }
        # The model is written whole: a value set alone is refused until the block forms a case.
        location.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    project = Project.open(project.root)
    session = project.session()
    session.write = False
    for name in (PREPARED, FRAMES):
        session.run(project.models.build_case("molecular", name), upto="protonation")
    # The continuum model's charge walk writes its run record, which Meso's Charge map reads.
    project.models.new("continuum", MODEL)
    project.models.set_built_with(MODEL, PREPARED)
    project = Project.open(project.root)
    store = Store(project.root / STORE_FOLDER)
    Session(store).run(project.models.charge_case(MODEL), upto="charge")
    return project.root


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("folder", type=Path, nargs="?", help="A missing or empty folder.")
    parser.add_argument("--example", type=Path, help="Write the shipped example here instead.")
    parser.add_argument("--residues", default=None, help="The first and last residue, as 100:130.")
    args = parser.parse_args(argv)
    if args.example is not None:
        args.example.write_bytes(gzip.compress(example().encode("ascii"), mtime=0))
        return 0
    if args.folder is None:
        parser.error("name a folder")
    residues = None
    if args.residues is not None:
        first, _, last = args.residues.partition(":")
        residues = (int(first), int(last))
    print(build(args.folder, residues))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
