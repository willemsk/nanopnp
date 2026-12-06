from __future__ import annotations

import math
from pathlib import Path

import pytest

from nanopnp.charge.pqr import read_pqr
from nanopnp.core.errors import InvalidValueError
from nanopnp.validation.paper import (
    MEASURED_HEADER,
    PUBLISHED_HEADER,
    RELATIVE_BANDS,
    TRANSPORT_BANDS,
    band,
    compare,
    figure,
    markdown,
    read_measured,
    read_published,
    relabel_frame,
)

# The paper's rows at 0.5 M and +-50 mV, and one at a bias the table writes with rounding, typed
# from will2018-data's fluxes_v8_NaCl_ePNP-NS_5mM_to_5M_-500mV_to+500mV.csv.
PAPER_ROWS = (
    "500,50,243.0860729931185,159.5861977447702,83.49987524834833,4.861721459862374,"
    "3.191723954895405,1.669997504966968,0.5729196200523053,11.458392401046112",
    "500,-50,-238.0,-157.0,-81.0,4.76,3.14,1.62,-0.56,11.2",
    "5,-175.00000000000003,-34.63562301240027,-34.563591343721704,-0.07203166867856789,"
    "0.19791784578514446,0.19750623624983843,4.116095353061057E-4,-0.3073679258971214,"
    "1.7563881479835568",
)
MEASURED_ROWS = (
    "500,50,249.97,3.62,4.9994,0.0724",
    "500,-50,-240.0,3.5,4.8,-0.07",
)
SALT, BIAS = "electrolyte.concentration_M", "boundary_conditions.bias_V"


def _write(path: Path, comments: list[str], header: tuple[str, ...], rows: tuple[str, ...]) -> Path:
    lines = [*comments, "% " + ",".join(header), *rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _paper(tmp_path: Path, header: tuple[str, ...] = PUBLISHED_HEADER) -> Path:
    return _write(tmp_path / "paper.csv", ["% Model,npgrid_clya_v8_NaCl.mph"], header, PAPER_ROWS)


def _measured(tmp_path: Path) -> Path:
    return _write(
        tmp_path / "measured.csv", ["% Experimental IV data"], MEASURED_HEADER, MEASURED_ROWS
    )


def test_bc8_the_papers_and_the_measured_columns_read_in_si_and_our_sign(tmp_path: Path) -> None:
    published = read_published(_paper(tmp_path))
    centre = published[(0.5, 0.05)]
    assert centre["current_A"] == 1e-12 * 243.0860729931185
    assert centre["conductance_S"] == 1e-9 * 4.861721459862374
    assert centre["eof_m3_s"] == 1e-18 * 0.5729196200523053
    assert centre["transport_number"] == (1e-12 * 159.5861977447702) / (1e-12 * 243.0860729931185)
    assert round(centre["current_A"] * 1e12, 2) == 243.09
    assert round(centre["conductance_S"] * 1e9, 3) == 4.862
    assert round(centre["transport_number"], 4) == 0.6565
    # The reverse bias keeps its sign: negative current and flow, positive conductance.
    reverse = published[(0.5, -0.05)]
    assert reverse["current_A"] < 0 and reverse["eof_m3_s"] < 0 and reverse["conductance_S"] > 0
    assert (0.005, -0.175) in published
    measured = read_measured(_measured(tmp_path))
    assert measured[(0.5, 0.05)] == {"measured_A": 1e-12 * 249.97, "sd_A": 1e-12 * 3.62}
    assert measured[(0.5, -0.05)]["measured_A"] == 1e-12 * -240.0


def test_bc8_a_column_under_another_name_is_refused(tmp_path: Path) -> None:
    swapped = list(PUBLISHED_HEADER)
    swapped[2], swapped[3] = swapped[3], swapped[2]
    with pytest.raises(InvalidValueError, match="columns"):
        read_published(_paper(tmp_path, tuple(swapped)))


def test_bc8_a_band_holds_its_edge_and_none_lies_beyond_the_last() -> None:
    for edge in RELATIVE_BANDS:
        assert band(edge, RELATIVE_BANDS) == edge
    assert band(0.0, RELATIVE_BANDS) == 0.01
    assert band(math.nextafter(0.01, 1.0), RELATIVE_BANDS) == 0.02
    assert band(math.nextafter(0.20, 1.0), RELATIVE_BANDS) is None
    assert band(math.nan, RELATIVE_BANDS) is None
    assert band(0.005, TRANSPORT_BANDS) == 0.005
    assert band(0.051, TRANSPORT_BANDS) is None


def _row(salt: float, bias: float, status: str = "ok", scale: float = 1.0) -> dict[str, object]:
    quantities = {
        "current_A": scale * 2000e-12 * bias,
        "conductance_S": scale * 4.8e-9,
        "transport_number": 0.66,
        "eof_m3_s": scale * 11e-18 * bias,
        "clamp_activations": 0,
    }
    return {
        "assignments": {SALT: salt, BIAS: bias},
        "status": status,
        "error": None if status == "ok" else "Newton stalled",
        "quantities": quantities if status == "ok" else None,
    }


def test_bc8_an_unsolved_point_keeps_its_status_and_a_measured_one_both_bands(
    tmp_path: Path,
) -> None:
    published = read_published(_paper(tmp_path))
    published[(3.0, 0.2)] = published[(0.5, 0.05)]
    measured = read_measured(_measured(tmp_path))
    dataset = {
        "rows": [_row(0.5, 0.05), _row(0.5, -0.05), _row(3.0, 0.2, "failed")],
        "seconds": 10.0,
    }
    generated = {"rows": [_row(0.5, 0.05, scale=0.96)], "seconds": 5.0}
    record = compare(dataset, generated, published, measured, None)
    centre_published = published[(0.5, 0.05)]
    reverse, centre, failed = record["rows"]  # type: ignore[misc]
    assert failed["status"] == "failed" and "quantities" not in failed
    assert "measured" not in failed and "generated" not in failed
    current = centre["quantities"]["current_A"]
    assert current["ours"] == pytest.approx(100e-12)
    assert current["difference"] == pytest.approx(abs(100 - 243.0860729931185) / 243.0860729931185)
    assert current["band"] is None
    transport = centre["quantities"]["transport_number"]
    assert transport["difference"] == abs(0.66 - centre_published["transport_number"])
    assert transport["band"] == 0.005
    both = centre["measured"]
    assert both["ours_difference"] == pytest.approx(abs(100 - 249.97) / 249.97)
    assert both["published_difference"] == pytest.approx(abs(243.0860729931185 - 249.97) / 249.97)
    assert both["published_band"] == 0.05 and both["ours_band"] is None
    other = centre["generated"]["quantities"]["current_A"]
    assert other["outline_difference"] == pytest.approx(0.04)
    assert "generated" not in reverse
    (ratio,) = record["rectification"]  # type: ignore[misc]
    assert ratio["ours"] == pytest.approx(1.0)
    assert ratio["published"] == pytest.approx(243.0860729931185 / 238.0)
    table = markdown(record)
    assert table.count("\n| 0.5 |") == 3 and "| failed |" in table
    pytest.importorskip("matplotlib")
    assert figure(record, tmp_path / "comparison.svg").stat().st_size > 0


def _frame(protomers: int) -> list[str]:
    lines = []
    serial = 1
    for protomer in range(protomers):
        for residue in (7, 8):
            x = 10.0 * protomer + residue
            lines.append(
                f"ATOM  {serial:>5}  CA   GLU P {residue:>3}    {x:8.3f}{1.0:8.3f}{2.0:8.3f}"
                f" {0.21:7.4f} {1.85:6.4f}"
            )
            serial += 1
    return lines


def test_bc8_the_relabelled_frame_names_twelve_protomers_and_eleven_are_refused(
    tmp_path: Path,
) -> None:
    relabelled = relabel_frame(_frame(12))
    path = tmp_path / "frame.pqr"
    path.write_text("\n".join(relabelled) + "\n", encoding="utf-8")
    (read,) = read_pqr(path)
    assert [chain for chain, _, _, _ in read.residues()] == [
        letter for letter in "ABCDEFGHIJKL" for _ in (7, 8)
    ]
    assert read.positions_A[2, 0] == 17.0
    with pytest.raises(InvalidValueError, match="11 protomers"):
        relabel_frame(_frame(11))
