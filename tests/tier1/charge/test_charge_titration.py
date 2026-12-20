"""VER-116 (c): the averaged net charge against pH, PHY-16 step 3's NOTE, on a table by hand."""

from __future__ import annotations

import dataclasses

import numpy as np

from nanopnp.charge.titration import averaged_net_charge, titrated_groups
from nanopnp.structure.protonated import ProtonationTable

CASE_PH = 7.0

# Residue, its group's type, its pKa in frames 0 and 1, and its atom's charge in each frame.
ROWS = [
    ("ASP", 1, "COO", (3.9, 4.1), (-1.0, -1.0)),
    ("GLU", 2, "COO", (4.4, 4.6), (0.0, 0.0)),  # pinned neutral by a state edit
    ("LYS", 3, "LYS", (10.4, 10.6), (1.0, 1.0)),
    ("HIS", 4, "HIS", (6.2, 6.4), (1.0, 1.0)),  # its charge set by a charge edit
    ("TYR", 5, "TYR", (CASE_PH, 9.8), (-1.0, -1.0)),  # unapplied in frame 1; pK = pH in frame 0
    ("ARG", 6, "ARG", (np.nan, CASE_PH), (1.0, 1.0)),  # no pKa in frame 0; pK = pH in frame 1
    ("ALA", 7, "", (np.nan, np.nan), (0.25, 0.25)),
]

# Which groups the NOTE titrates in each frame, by the rows' index, read off the comments above.
TITRATED = ({0, 2, 4}, {0, 2, 5})

HEADER = {
    "ph": CASE_PH,
    "titration": "propka",
    "edits": [
        {"residue": "GLU 2", "kind": "state", "value": "neutral"},
        {"residue": "HIS 4", "kind": "charge", "value": 1},
    ],
}

ACIDS = {"COO", "TYR"}


def _table(header: dict[str, object] | None = None) -> ProtonationTable:
    grouped = [row for row in ROWS if row[2]]
    count = len(ROWS)
    unapplied = np.zeros((2, count), dtype=bool)
    unapplied[1, 4] = True
    return ProtonationTable(
        frame_offsets=np.array([0, count, 2 * count]),
        positions_nm=np.zeros((2 * count, 3)),
        charge_e=np.array([row[4][frame] for frame in range(2) for row in ROWS]),
        radius_nm=np.full(2 * count, 0.15),
        name=np.array(["X"] * 2 * count),
        resname=np.array([row[0] for _ in range(2) for row in ROWS]),
        chain=np.array(["A"] * 2 * count),
        resid=np.array([row[1] for _ in range(2) for row in ROWS]),
        icode=np.array([""] * 2 * count),
        residue_chain=np.array(["A"] * count),
        residue_resid=np.array([row[1] for row in ROWS]),
        residue_icode=np.array([""] * count),
        residue_name=np.array([row[0] for row in ROWS]),
        residue_charge_e=np.array([[row[4][frame] for row in ROWS] for frame in range(2)]),
        tautomer=np.full((2, count), ""),
        expected_charge_e=np.zeros((2, count)),
        unapplied=unapplied,
        group_residue=np.array([ROWS.index(row) for row in grouped]),
        group_type=np.array([row[2] for row in grouped]),
        group_label=np.array([row[0] for row in grouped]),
        group_pka=np.array([[row[3][frame] for row in grouped] for frame in range(2)]),
        header=HEADER if header is None else header,
    )


def _by_hand(ph: float, frame: int) -> float:
    # The NOTE's sum written out: Q_fix from the frame's net charge and the held states at the
    # case's pH, then each titrated group's fraction at ``ph``.
    q_net = sum(row[4][frame] for row in ROWS)
    fixed, titrating = q_net, 0.0
    for index in TITRATED[frame]:
        _, _, kind, pkas, _ = ROWS[index]
        pk = pkas[frame]
        if kind in ACIDS:
            fixed += 1.0 if pk <= CASE_PH else 0.0
            titrating -= 1.0 / (1.0 + 10.0 ** (pk - ph))
        else:
            fixed -= 1.0 if pk > CASE_PH else 0.0
            titrating += 1.0 / (1.0 + 10.0 ** (ph - pk))
    return fixed + titrating


def test_ver116_c_the_averaged_net_charge_is_the_notes_sum_at_each_ph_and_frame() -> None:
    # VER-116 (c): a sign of an acid's fraction flipped, or a held state counted twice, would
    # draw a curve that crosses Q_net at the wrong pH without any error.
    ph = np.round(np.arange(0.0, 14.0 + 1e-9, 0.1), 10)
    curve = averaged_net_charge(_table(), ph)
    assert curve.shape == (2, len(ph))
    expected = np.array([[_by_hand(float(value), frame) for value in ph] for frame in range(2)])
    np.testing.assert_allclose(curve, expected, rtol=0.0, atol=1e-12)


def test_ver116_c_rounded_at_the_case_ph_is_each_frames_net_charge() -> None:
    table = _table()
    rounded = averaged_net_charge(table, [CASE_PH], rounded=True)[:, 0]
    np.testing.assert_allclose(rounded, table.q_net_e(), rtol=0.0, atol=1e-12)
    # At pH = pK the acid of frame 0 takes its charged state and the base of frame 1 its
    # neutral one; the curve's fractions there are each one half from them.
    smooth = averaged_net_charge(table, [CASE_PH])[:, 0]
    np.testing.assert_allclose(smooth - table.q_net_e(), [0.5, 0.5], rtol=0.0, atol=1e-2)
    rounded_curve = averaged_net_charge(table, [CASE_PH - 1e-9, CASE_PH], rounded=True)
    assert rounded_curve[0, 1] - rounded_curve[0, 0] == -1.0  # the acid charged at pH = pK
    assert rounded_curve[1, 1] - rounded_curve[1, 0] == -1.0  # the base neutral at pH = pK


def test_ver116_c_a_group_left_out_moves_the_curve_by_nothing() -> None:
    # Criterion 18: a pinned, edited, unapplied or pKa-less group drawn as titrating would show
    # a charge the build never gives it.
    ph = np.linspace(0.0, 14.0, 141)
    table = _table()
    moved = table.group_pka.copy()
    moved[:, 1] += 3.0  # GLU 2, pinned
    moved[:, 3] -= 2.0  # HIS 4, its charge edited
    moved[1, 4] -= 4.0  # TYR 5 in frame 1, unapplied
    other = dataclasses.replace(table, group_pka=moved)
    np.testing.assert_array_equal(averaged_net_charge(other, ph), averaged_net_charge(table, ph))
    assert [group for group, *_ in titrated_groups(table)] == [0, 2, 4, 5]


def test_titrated_groups_give_the_pka_over_the_frames_that_titrate_them() -> None:
    groups = {group: values for group, *values in titrated_groups(_table())}
    np.testing.assert_allclose(groups[0], [4.0, 3.9, 4.1], rtol=0.0, atol=1e-12)
    np.testing.assert_allclose(groups[4], [CASE_PH, CASE_PH, CASE_PH], rtol=0.0, atol=1e-12)
    np.testing.assert_allclose(groups[5], [CASE_PH, CASE_PH, CASE_PH], rtol=0.0, atol=1e-12)


def test_a_table_with_no_ph_or_no_group_keeps_its_net_charge_at_every_ph() -> None:
    # A PQR model's table records no pH: its charge does not vary, and the curve says so.
    supplied = _table({"ph": None, "titration": None})
    flat = averaged_net_charge(supplied, [2.0, 7.0, 12.0])
    np.testing.assert_array_equal(flat, np.repeat(supplied.q_net_e()[:, None], 3, axis=1))
    bare = dataclasses.replace(
        _table(),
        group_residue=np.zeros(0, dtype=int),
        group_type=np.zeros(0, dtype=str),
        group_label=np.zeros(0, dtype=str),
        group_pka=np.zeros((2, 0)),
    )
    np.testing.assert_array_equal(averaged_net_charge(bare, [3.0]), bare.q_net_e()[:, None])
