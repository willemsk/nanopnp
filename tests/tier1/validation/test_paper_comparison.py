from __future__ import annotations

import json
from pathlib import Path

import pytest

from nanopnp.validation.paper import (
    MEASURED_HEADER,
    PUBLISHED_HEADER,
    compare,
    figure,
    markdown,
    read_measured,
    read_published,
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


def _paper(tmp_path: Path) -> Path:
    return _write(
        tmp_path / "paper.csv", ["% Model,npgrid_clya_v8_NaCl.mph"], PUBLISHED_HEADER, PAPER_ROWS
    )


def _measured(tmp_path: Path) -> Path:
    return _write(
        tmp_path / "measured.csv", ["% Experimental IV data"], MEASURED_HEADER, MEASURED_ROWS
    )


def test_the_papers_and_the_measured_columns_read_in_si_and_our_sign(tmp_path: Path) -> None:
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


def test_the_record_keeps_an_unsolved_points_status_and_differs_from_the_published_value(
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
    pytest.importorskip("matplotlib")
    assert figure(record, tmp_path / "comparison.svg").stat().st_size > 0


def test_each_point_names_the_version_that_solved_it_and_not_the_tables_commit(
    tmp_path: Path,
) -> None:
    # Written on a later commit, the table named that one alone, as if it had made the numbers.
    dataset = {"rows": [_row(0.5, 0.05), _row(0.5, -0.05)], "seconds": 1.0}
    for number, (row, version) in enumerate(zip(dataset["rows"], ("0.8.0", None), strict=True)):  # type: ignore[arg-type]
        run = tmp_path / f"run-{number}"
        run.mkdir()
        row["directory"] = str(run)
        if version is not None:
            manifest = {"environment": {"packages": {"nanopnp": version}}}
            (run / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    published = read_published(_paper(tmp_path))
    record = compare(dataset, None, published, {}, None, context={"commit": "abc123"})
    reverse, centre = record["rows"]  # type: ignore[misc]
    assert (centre["nanopnp"], reverse["nanopnp"]) == ("0.8.0", None)
    text = markdown(record)
    rows = [line for line in text.splitlines() if line.startswith("| 0.5 | +50 | ok")]
    assert rows[0].endswith("| 0.8.0 |")
    header, rule, *_ = text.splitlines()
    assert header.count("|") == rule.count("|") == rows[0].count("|")
    assert "written at the commit abc123" in text
