"""VER-116 (b): each residue's spread over the aligned frames, which *Variation* colours by."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable

import numpy as np

from nanopnp.structure.ensemble import AlignedEnsemble

Fragment = Callable[..., AlignedEnsemble]


def _displaced(ensemble: AlignedEnsemble, seed: int) -> AlignedEnsemble:
    rng = np.random.default_rng(seed)
    moved = ensemble.positions_nm + rng.normal(0.0, 0.05, ensemble.positions_nm.shape)
    return dataclasses.replace(ensemble, positions_nm=moved.astype(np.float32))


def _by_hand(ensemble: AlignedEnsemble) -> dict[tuple[str, int, str], float]:
    # The definition atom by atom, from the float32 positions the ensemble holds.
    positions = ensemble.positions_nm.astype(np.float64)
    sums: dict[tuple[str, int, str], list[float]] = {}
    for atom in range(ensemble.atoms):
        if str(ensemble.element[atom]).upper() in ("H", "D"):
            continue
        key = (str(ensemble.chain[atom]), int(ensemble.resid[atom]), str(ensemble.icode[atom]))
        mean = positions[:, atom].mean(axis=0)
        for frame in range(ensemble.frames):
            sums.setdefault(key, []).append(float(np.sum((positions[frame, atom] - mean) ** 2)))
    return {key: float(np.sqrt(np.mean(values))) for key, values in sums.items()}


def test_ver116_b_residue_rmsf_is_the_spread_of_each_residues_heavy_atoms(
    fragment_2wcd: Fragment,
) -> None:
    # VER-116 (b): a mean taken over the wrong axis, or a residue's atoms split, would colour
    # the variation layer by numbers that look plausible and are not the spread.
    ensemble = _displaced(fragment_2wcd(100, 112, frames=3), seed=116)
    residues, rmsf = ensemble.residue_rmsf_nm()

    expected = _by_hand(ensemble)
    assert residues == list(expected)
    assert residues[0] == ("A", 100, "") and residues[-1] == ("A", 112, "")
    np.testing.assert_allclose(rmsf, list(expected.values()), rtol=1e-12, atol=0.0)
    assert rmsf.dtype == np.float64
    # A normal draw of 0.05 nm a coordinate spreads each atom by about sqrt(3 * 2/3) * 0.05.
    assert 0.02 < float(rmsf.mean()) < 0.1


def test_ver116_b_one_frame_has_no_spread(fragment_2wcd: Fragment) -> None:
    _, rmsf = fragment_2wcd(100, 112, frames=1).residue_rmsf_nm()
    assert np.all(rmsf == 0.0)


def test_ver116_b_a_hydrogen_moved_alone_moves_nothing(fragment_2wcd: Fragment) -> None:
    # A hydrogen counted would make a residue's colour follow its least placed atoms.
    still = fragment_2wcd(100, 104, frames=3)
    atom = len(still.element)
    positions = np.concatenate(
        [still.positions_nm, still.positions_nm[:, :1] + np.float32(0.1)], axis=1
    )
    positions[1, atom] += np.float32(0.5)
    with_hydrogen = AlignedEnsemble(
        positions_nm=positions,
        element=np.append(still.element, "H"),
        name=np.append(still.name, "H"),
        resname=np.append(still.resname, still.resname[0]),
        resid=np.append(still.resid, still.resid[0]),
        icode=np.append(still.icode, still.icode[0]),
        chain=np.append(still.chain, still.chain[0]),
        header=still.header,
    )
    residues, rmsf = with_hydrogen.residue_rmsf_nm()
    assert residues == still.residue_rmsf_nm()[0]
    assert np.all(rmsf == 0.0)
