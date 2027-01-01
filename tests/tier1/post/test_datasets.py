"""A measured file reads in SI, and a simulated line's residuals against it are the hand values."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.io.results import Column, ErrorColumn
from nanopnp.post.datasets import Dataset, read_dataset, residuals

# The line through three points, given out of order with a point that is not finite: the read
# must sort it and leave the NaN out. Between them it is 2x on [0, 1] and 6x - 4 on [1, 2].
LINE_X = np.array([2.0, np.nan, 0.0, 1.0])
LINE_Y = np.array([8.0, 3.0, 0.0, 2.0])

# Measured: two points beyond the line's ends (x = -1 and 3), four within it. The line reads 0,
# 1, 5 and 8 at the four, so the residuals are -0.5, -0.5, 1 and 1.
MEASURED = Dataset(
    x_key="bias_V",
    y_key="current_A",
    x=np.array([-1.0, 0.0, 0.5, 1.5, 2.0, 3.0]),
    y=np.array([9.0, 0.5, 1.5, 4.0, 7.0, 9.0]),
    error=np.array([1.0, 0.5, 0.25, 2.0, 1.0, 1.0]),
)


def test_ver114_f_the_residuals_and_sums_are_the_hand_values_and_beyond_the_ends_left_out() -> None:
    # A point beyond the line's ends read by the line's end value (numpy's clamp) would add 9 - 0
    # and 9 - 8 to the sums; measured less simulated flips each sign; a line left unsorted or
    # carried through its NaN reads other values between the points.
    found = residuals(MEASURED, LINE_X, LINE_Y)
    np.testing.assert_array_equal(found.x, [0.0, 0.5, 1.5, 2.0])
    np.testing.assert_allclose(found.residual, [-0.5, -0.5, 1.0, 1.0], rtol=0.0, atol=1e-12)
    assert (found.count, found.left_out) == (4, 2)
    assert found.rmse == pytest.approx(math.sqrt(2.5 / 4), rel=0.0, abs=1e-12)
    assert found.mae == pytest.approx(0.75, rel=0.0, abs=1e-12)
    assert found.largest == pytest.approx(1.0, rel=0.0, abs=1e-12)
    # (-0.5/0.5)^2 + (-0.5/0.25)^2 + (1/2)^2 + (1/1)^2: each residual over its own error bar.
    assert found.chi_square == pytest.approx(6.25, rel=0.0, abs=1e-12)


def test_ver114_f_no_error_bars_give_no_chi_square_and_points_beyond_the_line_no_sum() -> None:
    # A chi-square read with unit error bars would pass for a measured one.
    bare = Dataset("bias_V", "current_A", MEASURED.x, MEASURED.y, None)
    assert residuals(bare, LINE_X, LINE_Y).chi_square is None
    beyond = Dataset("bias_V", "current_A", np.array([-1.0, 3.0]), np.array([0.0, 0.0]), None)
    found = residuals(beyond, LINE_X, LINE_Y)
    assert (found.count, found.left_out) == (0, 2)
    assert math.isnan(found.rmse) and math.isnan(found.mae) and math.isnan(found.largest)


def test_ver114_f_an_end_point_that_rounds_past_the_line_keeps_its_place() -> None:
    """350 mV is 0.35000000000000003 V, just past a line's end at 0.35, and was left out."""
    mV = np.array([-350.0, 0.0, 350.0])
    measured = Dataset("bias_V", "current_A", mV * 0.001, np.zeros(3), None)
    assert measured.x[-1] > 0.35
    found = residuals(measured, np.array([-0.35, 0.35]), np.array([-1.0, 1.0]))
    assert (found.count, found.left_out) == (3, 0)
    np.testing.assert_allclose(found.residual, [-1.0, 0.0, 1.0], rtol=0.0, atol=1e-12)


def _written(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "measured.csv"
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("delimiter", [",", ";", "\t"])
def test_ver114_g_a_file_in_mv_and_pa_reads_as_si(tmp_path: Path, delimiter: str) -> None:
    # A unit read as written, or converted by the wrong power, is off by 10^3 or 10^12; the
    # comment line and the blank one are no points.
    rows = (("V (mV)", "I (pA)", "dI (pA)"), ("-100", "-12.5", "0.5"), ("250", "40", "2"))
    header, first, second = (delimiter.join(row) for row in rows)
    text = f"# measured on 1 Dec\n{header}\n{first}\n\n{second}\n"
    found = read_dataset(
        _written(tmp_path, text),
        Column(column="V (mV)", key="bias_V", unit="mV"),
        Column(column="I (pA)", key="current_A", unit="pA"),
        ErrorColumn(column="dI (pA)", unit="pA"),
    )
    assert (found.x_key, found.y_key) == ("bias_V", "current_A")
    np.testing.assert_allclose(found.x, [-0.1, 0.25], rtol=1e-12, atol=0.0)
    np.testing.assert_allclose(found.y, [-12.5e-12, 40e-12], rtol=1e-12, atol=0.0)
    assert found.error is not None
    np.testing.assert_allclose(found.error, [0.5e-12, 2e-12], rtol=1e-12, atol=0.0)


def test_ver114_g_a_line_break_inside_a_quoted_cell_keeps_the_rows_and_their_lines(
    tmp_path: Path,
) -> None:
    """Paired line by line, a cell of two lines put every later row beside another row's line."""
    text = 'V,I,note\n0.1,2,"first\nsecond"\n0.2,3,plain\n0.3,{},last\n'
    columns = (
        Column(column="V", key="bias_V", unit="V"),
        Column(column="I", key="current_A", unit="A"),
    )
    found = read_dataset(_written(tmp_path, text.format(4)), *columns)
    np.testing.assert_array_equal(found.x, [0.1, 0.2, 0.3])
    np.testing.assert_array_equal(found.y, [2.0, 3.0, 4.0])
    with pytest.raises(InvalidValueError, match=r"\b5\b"):
        read_dataset(_written(tmp_path, text.format("none")), *columns)


@pytest.mark.parametrize(
    ("text", "line"),
    [
        ('V,I,note\n0.1,2,"first\n0.2,3,plain\n0.3,4,last\n', 2),
        ('V,I,note\n0.1,2,"first\n0.2,3,"plain"\n0.3,4,last\n', 2),
        ('V,I,note\n0.1,2,first\n0.2,3,"last', 3),
    ],
    ids=["to-the-end", "to-the-next-quote", "on-the-last-line"],
)
def test_ver114_g_a_quote_left_open_drops_no_point_without_a_message(
    tmp_path: Path, text: str, line: int
) -> None:
    """The cell took the rows after it, and the residuals were of the points left."""
    with pytest.raises(InvalidValueError, match=rf"line {line} opens a quote"):
        read_dataset(
            _written(tmp_path, text),
            Column(column="V", key="bias_V", unit="V"),
            Column(column="I", key="current_A", unit="A"),
        )


@pytest.mark.parametrize(
    ("header", "repeated"),
    [("V,I,V,I", "V"), ("V,I,dI,I", "I"), ("V,I,dI,dI", "dI")],
    ids=["x", "y", "error"],
)
def test_ver114_g_a_column_named_twice_is_not_read_from_its_first(
    tmp_path: Path, header: str, repeated: str
) -> None:
    # The first of the two was read, so the residuals could be another recording's.
    with pytest.raises(InvalidValueError, match=f"names the column {repeated} more than once"):
        read_dataset(
            _written(tmp_path, f"{header}\n0.1,2,0.3,4\n"),
            Column(column="V", key="bias_V", unit="V"),
            Column(column="I", key="current_A", unit="A"),
            ErrorColumn(column="dI", unit="A") if "dI" in header else None,
        )


def test_ver114_g_a_repeated_name_that_is_not_read_refuses_no_file(tmp_path: Path) -> None:
    # A spreadsheet's trailing delimiters leave several columns with the same empty name.
    found = read_dataset(
        _written(tmp_path, "V,I,,\n0.1,2,,\n"),
        Column(column="V", key="bias_V", unit="V"),
        Column(column="I", key="current_A", unit="A"),
    )
    np.testing.assert_array_equal(found.y, [2.0])


@pytest.mark.parametrize(
    "text",
    ["V,I\n0.1,2\n0,1,2,5\n", "V,I,,\n0.1,2,,\n0,1,2,5\n"],
    ids=["past-the-header", "under-an-unnamed-column"],
)
def test_ver114_g_a_row_of_decimal_commas_is_not_read_from_shifted_cells(
    tmp_path: Path, text: str
) -> None:
    # 0.1 and 2.5 written with commas were read with no message as V = 0 and I = 1.
    with pytest.raises(InvalidValueError, match="line 3 holds a value past"):
        read_dataset(
            _written(tmp_path, text),
            Column(column="V", key="bias_V", unit="V"),
            Column(column="I", key="current_A", unit="A"),
        )


def test_ver114_g_a_short_row_and_empty_extra_cells_drop_no_file(tmp_path: Path) -> None:
    # A blank note left off a row's end, or a spreadsheet's trailing delimiters, shift no value.
    found = read_dataset(
        _written(tmp_path, "V,I,note\n0.1,2\n0.2,3,x,,\n"),
        Column(column="V", key="bias_V", unit="V"),
        Column(column="I", key="current_A", unit="A"),
    )
    np.testing.assert_array_equal(found.y, [2.0, 3.0])


def test_ver114_g_a_unit_of_another_dimension_is_refused_naming_the_column(
    tmp_path: Path,
) -> None:
    # A length taken for a current would draw the file at a scale of its own, and no residual
    # could show the mistake.
    path = _written(tmp_path, "V,I\n0.1,2\n")
    with pytest.raises(InvalidValueError, match="the column I is in nm") as refused:
        read_dataset(
            path,
            Column(column="V", key="bias_V", unit="V"),
            Column(column="I", key="current_A", unit="nm"),
        )
    assert refused.value.rule == ("§5.3.5",)
    with pytest.raises(UnknownNameError, match="no column J"):
        read_dataset(
            path,
            Column(column="V", key="bias_V", unit="V"),
            Column(column="J", key="current_A", unit="A"),
        )
