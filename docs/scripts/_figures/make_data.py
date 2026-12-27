"""Derive the figures' data from a real run of nanopnp on ClyA (PDB 2WCD).

The figures show nanopnp's own artefacts, but the pipeline takes minutes, so its results are kept
in ``data/clya-2wcd.npz`` and the documentation build only draws them. Run this by hand after a
change that moves them::

    uv run --all-extras docs/scripts/_figures/make_data.py
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent / "data" / "clya-2wcd.npz"
EXAMPLE = REPO / "examples" / "07-pdb-to-charged-run" / "2wcd.case.yaml"
R_MAX_NM = 7.4
Z_RANGE_NM = (-4.0, 14.0)


def run(work: Path, *argv: str) -> None:
    subprocess.run([sys.executable, *argv], cwd=work, check=True)


def build(work: Path) -> None:
    """Prepare 2WCD and run the stages whose results the figures draw."""
    prepare = REPO / "examples" / "06-pdb-to-mesh" / "prepare.py"
    structure = REPO / "tests" / "data" / "structures" / "2wcd.pdb.gz"
    run(work, str(prepare), str(structure), "2wcd-prepared.pdb")
    # The example's coarse mesh shows its triangles; the default sizes show the grading.
    shutil.copy(EXAMPLE, work / "coarse.case.yaml")
    text = EXAMPLE.read_text(encoding="utf-8")
    fine = "\n".join(
        "  mesh: {}" if line.lstrip().startswith("mesh: {size_scale") else line
        for line in text.splitlines()
    )
    (work / "default.case.yaml").write_text(fine + "\n", encoding="utf-8")
    # The package has no __main__, so the command line is called as its console script calls it.
    cli = ("-c", "import sys; from nanopnp.cli import main; sys.exit(main())", "stage")
    exports = (
        ("mesh", "default.case.yaml", "default.msh"),
        ("mesh", "coarse.case.yaml", "coarse.msh"),
        ("density", "coarse.case.yaml", "density.npz"),
        ("symmetry", "coarse.case.yaml", "symmetry.npz"),
        ("contour", "coarse.case.yaml", "contour.yaml"),
        ("protonation", "coarse.case.yaml", "atoms.pqr"),
        ("charge", "coarse.case.yaml", "charge.dx"),
    )
    for stage, case, target in exports:
        run(work, *cli, stage, case, "--store", "store", "--export", target)


def mesh(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return points, triangles and each triangle's domain (1 fluid, 2 protein, 3 membrane)."""
    import meshio

    document = meshio.read(path)
    triangles, tags = [], []
    for block, tag in zip(document.cells, document.cell_data["gmsh:physical"], strict=True):
        if block.type == "triangle":
            triangles.append(block.data)
            tags.append(tag)
    return (
        document.points[:, :2].astype(np.float32),
        np.vstack(triangles).astype(np.int32),
        np.concatenate(tags).astype(np.int8),
    )


def collect(work: Path) -> dict[str, np.ndarray]:
    """Reduce the exports to the arrays the figures draw."""
    import yaml
    from gridData import Grid
    from scipy.spatial import cKDTree

    out: dict[str, np.ndarray] = {}

    xyz, chain = [], []
    for line in (work / "2wcd-prepared.pdb").read_text(encoding="utf-8").splitlines():
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            chain.append(line[21])
            xyz.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
    out["ca_nm"] = (np.array(xyz) / 10.0).astype(np.float32)
    out["ca_chain"] = np.unique(chain, return_inverse=True)[1].astype(np.int8)

    rows = [
        line.split()
        for line in (work / "atoms.pqr").read_text(encoding="utf-8").splitlines()
        if line.startswith(("ATOM", "HETATM"))
    ]
    atoms = np.array([[float(v) for v in row[-5:-1]] for row in rows])
    charged = atoms[np.abs(atoms[:, 3]) >= 0.3]
    out["atom_r_nm"] = (np.hypot(charged[:, 0], charged[:, 1]) / 10.0).astype(np.float32)
    out["atom_z_nm"] = (charged[:, 2] / 10.0).astype(np.float32)
    out["atom_q_e"] = charged[:, 3].astype(np.float32)
    out["q_net_e"] = np.float32(atoms[:, 3].sum())

    density = np.load(work / "density.npz")
    values = density["values"]
    grid = yaml.safe_load(str(density["grid"]))
    spacing, (x0, _, z0) = grid["spacing_nm"], grid["origin_nm"]
    section = values[:, values.shape[1] // 2, :]
    out["density"] = np.round(np.clip(section, 0, 1) * 255).astype(np.uint8)
    half = 0.5 * spacing
    out["density_extent"] = np.array(
        [
            x0 - half,
            x0 - half + spacing * section.shape[1],
            z0 - half,
            z0 - half + spacing * section.shape[0],
        ],
        dtype=np.float32,
    )

    symmetry = np.load(work / "symmetry.npz")
    out["symmetry"] = np.round(np.clip(symmetry["mean"], 0, 1) * 255).astype(np.uint8)
    out["symmetry_extent"] = np.array(
        [0.0, symmetry["r_nm"][-1], symmetry["z_nm"][0], symmetry["z_nm"][-1]], dtype=np.float32
    )

    contour = yaml.safe_load((work / "contour.yaml").read_text(encoding="utf-8"))
    out["contour_nm"] = np.array(contour["vertices"], dtype=np.float32)

    # The lattice holds charge per unit (r, z) area, so a block mean keeps its integral.
    lattice = Grid(str(work / "charge.dx"))
    areal = lattice.grid[:, :, 0]
    block = 5
    nr, nz = (n - n % block for n in areal.shape)
    coarse = areal[:nr, :nz].reshape(nr // block, block, nz // block, block).mean(axis=(1, 3))
    r_mid, z_mid = lattice.midpoints[0], lattice.midpoints[1]
    out["charge"] = coarse.T.astype(np.float16)
    out["charge_extent"] = np.array(
        [r_mid[0], r_mid[nr - 1], z_mid[0], z_mid[nz - 1]], dtype=np.float32
    )

    for name in ("default", "coarse"):
        points, triangles, tags = mesh(work / f"{name}.msh")
        out[f"{name}_points"], out[f"{name}_triangles"], out[f"{name}_tags"] = (
            points,
            triangles,
            tags,
        )

    # Each element's deposited charge, as the charge stage stores it, per unit (r, z) area.
    (deposit_path,) = (work / "store" / "artefacts").glob("nanopnp-fields-*/*/*/deposit.npz")
    deposit = np.load(deposit_path)
    points, triangles = out["coarse_points"].astype(float), out["coarse_triangles"]
    a, b, c = (points[triangles[:, i]] for i in range(3))
    area = 0.5 * np.abs(
        (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    )
    distance, index = cKDTree((a + b + c) / 3.0).query(deposit["centroids_nm"])
    if distance.max() > 1e-4:
        raise SystemExit("The deposit's elements are not the coarse mesh's triangles.")
    per_area = np.zeros(len(triangles))
    per_area[index] = deposit["element_charge_C"] / (area[index] * 1e-18)
    out["element_charge_C_m2"] = per_area.astype(np.float32)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--work", type=Path, help="reuse the exports of an earlier run")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as scratch:
        work = args.work or Path(scratch)
        if args.work is None:
            build(work)
        data = collect(work)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, allow_pickle=False, **data)
    print(f"{OUT.relative_to(REPO)}: {OUT.stat().st_size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
