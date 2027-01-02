"""VER-51: stage 4, contour extraction, conditioning and its gate (FR-07, FR-08)."""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml
from shapely.geometry import LinearRing, Point, Polygon, box

from nanopnp import Case, Session
from nanopnp.core.errors import InvalidValueError, refusal_of
from nanopnp.core.hashing import content_hash
from nanopnp.core.stages import create
from nanopnp.geometry import contour
from nanopnp.geometry.contour import (
    PAYLOAD_NAME,
    ContourGateError,
    assemble_region,
    canonical,
    close_and_open,
    condition,
    enforce_spacing,
    exterior,
    extract_loops,
    gate,
    isolines,
    measure,
    resample,
    simplify,
    smooth_vertices,
    snap_to_lines,
    splined,
    taubin,
)
from nanopnp.geometry.contour import stage as contour_stage
from nanopnp.geometry.probe import probe_radius_profile
from nanopnp.geometry.profile import (
    PIPELINE_SOURCE,
    check_loop,
    load_profile,
    min_feature_size,
    min_vertex_spacing,
    signed_area,
    vertices_from_text,
    write_profile,
)
from nanopnp.gui.web.checks import Said, said
from nanopnp.gui.workbench.interface import Look
from nanopnp.io.artefact import CASE_SCHEMA, Artefact, CaseArtefact, StageInputs
from nanopnp.io.case import CaseValidationError, Contour, Density
from nanopnp.io.store import Store
from nanopnp.pipeline.case import load_case, resolve
from nanopnp.pipeline.run import selected_stages
from tests import REPOSITORY

H = 0.05


def _axes(
    r_nodes: int = 121, z_nodes: int = 241, z_first_nm: float = -2.0
) -> tuple[np.ndarray, np.ndarray]:
    return np.arange(r_nodes) * H, z_first_nm + np.arange(z_nodes) * H


def test_ver51_pyramid_contour_is_exact() -> None:
    r_nm, z_nm = _axes()
    level, k = 0.25, 10
    half = (k + 0.5) * H
    a = half / (1.0 - level)
    r, z = np.meshgrid(r_nm, z_nm)
    field = 1.0 - np.maximum(np.abs(r - 3.0), np.abs(z - 5.0)) / a

    loops = extract_loops(field, r_nm, z_nm, level)
    assert len(loops) == 1
    loop = loops[0]
    on_square = np.maximum(np.abs(loop[:, 0] - 3.0), np.abs(loop[:, 1] - 5.0))
    assert np.max(np.abs(on_square - half)) <= 1e-12
    assert abs(abs(signed_area(loop)) - ((2 * half) ** 2 - H**2 / 2)) <= 1e-12
    assert signed_area(loop) < 0.0, "a loop around high values runs clockwise in (r, z)"


def test_ver51_gaussian_section_subpixel() -> None:
    r_nm, z_nm = _axes()
    s = 1.0
    r, z = np.meshgrid(r_nm, z_nm)
    field = np.exp(-((r - 3.0) ** 2 + (z - 5.0) ** 2) / s**2)
    loops = extract_loops(field, r_nm, z_nm, 0.25)
    assert len(loops) == 1
    distance = np.hypot(loops[0][:, 0] - 3.0, loops[0][:, 1] - 5.0) - s * math.sqrt(math.log(4))
    assert np.max(np.abs(distance)) <= 1e-3


def _ngon(n: int, radius: float, centre: tuple[float, float] = (3.0, 5.0)) -> np.ndarray:
    angles = -2.0 * np.pi * np.arange(n) / n
    return np.column_stack(
        (centre[0] + radius * np.cos(angles), centre[1] + radius * np.sin(angles))
    )


def test_ver51_taubin_keeps_area_laplace_shrinks() -> None:
    polygon = _ngon(64, 1.0)
    area = abs(signed_area(polygon))
    k1 = 1.0 - math.cos(2.0 * math.pi / 64)
    passes = contour.TAUBIN_PASSES
    lam, mu = contour.TAUBIN_LAMBDA, contour.TAUBIN_MU
    expected_taubin = ((1 - lam * k1) * (1 - mu * k1)) ** (2 * passes)
    expected_laplace = (1 - lam * k1) ** (2 * passes)
    assert expected_taubin == pytest.approx(1.002770, abs=5e-7)
    assert expected_laplace == pytest.approx(0.952933, abs=5e-7)

    taubin_ratio = abs(signed_area(taubin(polygon))) / area
    laplace_ratio = abs(signed_area(taubin(polygon, mu=0.0))) / area
    assert taubin_ratio == pytest.approx(expected_taubin, rel=1e-12)
    assert laplace_ratio == pytest.approx(expected_laplace, rel=1e-12)


def test_ver117_smoothing_every_vertex_is_stage_4s_taubin() -> None:
    polygon = _ngon(64, 1.0)
    smoothed = smooth_vertices(polygon, range(64))
    assert np.max(np.abs(smoothed - taubin(polygon))) <= 1e-12


def test_ver117_smoothing_a_run_moves_no_other_vertex() -> None:
    polygon = _ngon(32, 1.0) + np.column_stack((0.02 * np.sin(np.arange(32) * 1.7), np.zeros(32)))
    run = [5, 6, 7, 8, 9]
    smoothed = smooth_vertices(polygon, run)
    held = np.setdiff1d(np.arange(32), run)
    assert np.array_equal(smoothed[held], polygon[held])
    assert not np.array_equal(smoothed[run], polygon[run]), "the run itself must move"


@pytest.mark.parametrize("steps_nm", [(0.5, 0.5, 0.5), (0.1, 0.1, 1.0)])
def test_ver117_smoothing_leaves_a_straight_run_where_it_stands(
    steps_nm: tuple[float, float, float],
) -> None:
    z = np.concatenate(([0.0], np.cumsum(steps_nm)))
    side = np.column_stack((np.full(4, 1.0), z))
    loop = np.vstack((side, [[2.0, z[-1]], [2.0, 0.0]]))
    smoothed = smooth_vertices(loop, [1, 2])
    assert np.max(np.abs(smoothed - loop)) <= 1e-12


def test_ver117_smoothing_one_vertex_decays_at_stage_4s_rate() -> None:
    d = 0.3
    loop = np.array([[1.0, 0.0], [1.0 + d, 0.5], [1.0, 1.0], [2.0, 1.0], [2.0, 0.0]])
    smoothed = smooth_vertices(loop, [1])
    rate = (1.0 - contour.TAUBIN_LAMBDA) * (1.0 - contour.TAUBIN_MU)
    assert smoothed[1, 0] - 1.0 == pytest.approx(d * rate**contour.TAUBIN_PASSES, abs=1e-12)
    assert smoothed[1, 1] == pytest.approx(0.5, abs=1e-12)


def test_ver117_smoothing_refuses_a_vertex_on_its_neighbour() -> None:
    loop = np.array([[1.0, 0.0], [1.0, 0.5], [1.0, 0.5], [2.0, 1.0], [2.0, 0.0]])
    with pytest.raises(InvalidValueError, match="Vertex 2"):
        smooth_vertices(loop, [1])


def _linear_in_r(slope: float = 0.4) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r_nm, z_nm = _axes()
    r, _ = np.meshgrid(r_nm, z_nm)
    return slope * r, r_nm, z_nm


def test_ver117_isolines_returns_an_open_line_rather_than_refusing() -> None:
    field, r_nm, z_nm = _linear_in_r()
    level = 0.83
    lines = isolines(field, r_nm, z_nm, level)
    assert len(lines) == 1
    line = lines[0]
    assert np.max(np.abs(line[:, 0] - level / 0.4)) <= 1e-12
    ends = sorted((float(line[0, 1]), float(line[-1, 1])))
    assert ends == pytest.approx([float(z_nm[0]), float(z_nm[-1])], abs=1e-12), "open at both ends"
    assert isolines(field, r_nm, z_nm, 10.0) == []


def test_ver117_isolines_closes_a_loop_on_extract_loops_points() -> None:
    r_nm, z_nm = _axes()
    r, z = np.meshgrid(r_nm, z_nm)
    field = 1.0 - np.maximum(np.abs(r - 3.0), np.abs(z - 5.0)) / 0.7
    (line,) = isolines(field, r_nm, z_nm, 0.25)
    (loop,) = extract_loops(field, r_nm, z_nm, 0.25)
    assert np.array_equal(line[0], line[-1])
    assert np.array_equal(line[:-1], loop)


def test_ver117_snap_puts_points_on_the_line_keeping_z() -> None:
    field, r_nm, z_nm = _linear_in_r()
    lines = isolines(field, r_nm, z_nm, 0.83)
    points = np.array([[1.0, 0.123], [3.7, 4.56], [2.07, -1.5], [5.9, 9.9]])
    snapped = snap_to_lines(points, lines)
    assert np.max(np.abs(snapped[:, 0] - 0.83 / 0.4)) <= 1e-12
    assert np.max(np.abs(snapped[:, 1] - points[:, 1])) <= 1e-12
    with pytest.raises(InvalidValueError):
        snap_to_lines(points, [])


@pytest.mark.parametrize("sorted_by_r", [False, True])
def test_ver117_vertices_read_back_from_the_tables_own_copy(sorted_by_r: bool) -> None:
    # The table copies its rows as shown: sorted by r, a copy read in its rows' order would
    # scramble the loop.
    loop = _ngon(17, 1.234567891)
    listed = [[str(k + 1), f"{r:.6f}", f"{z:.6f}"] for k, (r, z) in enumerate(loop)]
    if sorted_by_r:
        listed.sort(key=lambda row: float(row[1]))
    rows = [["Vertex", "r (nm)", "z (nm)"], *listed]
    copied = "".join(",".join(row) + "\r\n" for row in rows)
    read = np.asarray(vertices_from_text(copied))
    assert read.shape == loop.shape
    assert np.max(np.abs(read - loop)) <= 5e-7


def test_ver117_vertices_read_tab_and_space_separated_pairs_alike() -> None:
    tabbed = vertices_from_text("1.5\t2.5\n3.5\t4.5  # a comment\n")
    spaced = vertices_from_text("1.5 2.5\n\n3.5   4.5\n")
    assert tabbed == spaced == [(1.5, 2.5), (3.5, 4.5)]


def test_ver117_vertices_refuse_a_line_of_one_number_naming_it() -> None:
    with pytest.raises(InvalidValueError, match="Line 3 "):
        vertices_from_text("r,z\n1.0,2.0\n3.0\n4.0,5.0\n")


def test_ver51_resample_is_uniform() -> None:
    loop = np.array([[2.0, 0.0], [2.0, 2.0], [3.0, 2.0], [3.0, 0.0]])
    points = resample(loop, H / 2)
    assert len(points) == round(6.0 / (H / 2))
    spacing = np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)
    assert np.ptp(spacing) <= 1e-12
    assert spacing[0] == pytest.approx(H / 2, rel=0.01)


CORNER = (1.0 - math.pi / 4.0) * (2 * H) ** 2
"""A 90-degree corner's area change under a closing or opening of radius 2h."""


def test_ver51_closing_fills_subresolution_slot() -> None:
    body = box(2.0, 0.0, 3.0, 2.0)
    narrow = box(2.5, 0.5, 3.0, 0.6)
    wide = box(2.5, 1.2, 3.0, 1.5)
    fin = box(1.5, 1.0, 2.0, 1.1)
    region = body.difference(narrow).difference(wide).union(fin)

    closed, record = close_and_open(region, contour.CLOSING_SPACINGS * H)
    assert closed.contains(Point(2.75, 0.55)), "the 0.1 nm slot is filled"
    assert not closed.contains(Point(2.75, 1.35)), "the 0.3 nm slot is kept"
    assert not closed.intersects(Point(1.75, 1.05)), "the 0.1 nm fin is removed"
    expected = body.area - wide.area
    assert abs(closed.area - expected) <= 10 * CORNER
    assert record["holes_filled"] == {"count": 0, "area_nm2": 0.0, "centroids_nm": []}

    points = resample(exterior(closed), H / 2)
    points = simplify(taubin(points), 0.02)
    points, _ = enforce_spacing(points, H)
    assert min_feature_size(points) > 2 * H


def test_ver51_topology() -> None:
    body = box(2.0, 0.0, 3.0, 2.0)
    void = box(2.25, 0.75, 2.75, 1.25)
    filled, record = close_and_open(body.difference(void), contour.CLOSING_SPACINGS * H)
    holes = record["holes_filled"]
    assert holes["count"] == 1  # type: ignore[index]
    assert holes["area_nm2"] == pytest.approx(void.area - 4 * CORNER, abs=1e-3)  # type: ignore[index]
    assert holes["centroids_nm"] == [pytest.approx([2.5, 1.0])]  # type: ignore[index]
    assert filled.area == pytest.approx(body.area - 4 * CORNER, abs=1e-3)

    island = box(4.0, 0.5, 4.5, 1.0)
    with pytest.raises(ContourGateError, match=r"loop topology: 2 components remain") as caught:
        close_and_open(body.union(island), contour.CLOSING_SPACINGS * H)
    assert "centroid (r, z) = (4.2500, 0.7500) nm" in str(caught.value)
    assert "area 0.2" in str(caught.value)

    r_nm, z_nm = _axes()
    r, z = np.meshgrid(r_nm, z_nm)
    field = ((r >= 2.0) & (r <= 3.0) & (z >= 1.0) & (z <= 4.0)).astype(float)
    field[(z >= 2.0) & (z <= 2.5) & (r <= 2.0)] = 1.0
    with pytest.raises(ContourGateError, match=r"open at the axis") as caught:
        extract_loops(field, r_nm, z_nm, 0.25)
    assert "the lumen closed over z = 2.000 to 2.500 nm" in str(caught.value)

    field[:, -1] = 1.0
    field[(z >= 2.0) & (z <= 2.5)] = 0.0
    with pytest.raises(ContourGateError, match=r"open at the outer radial edge"):
        extract_loops(field, r_nm, z_nm, 0.25)

    loops = extract_loops(_hollow(), *_axes(15, 15), 0.25)
    region = assemble_region(loops)
    assert len(loops) == 2
    assert isinstance(region, Polygon)
    assert len(region.interiors) == 1, "a counter-clockwise loop is a hole, not a body"


def _hollow() -> np.ndarray:
    field = np.zeros((15, 15))
    field[3:12, 3:12] = 1.0
    field[6:9, 6:9] = 0.0
    return field


def _rectangle(spacing: float = 0.1) -> np.ndarray:
    bottom = [(2.0 + i * spacing, 0.0) for i in range(round(1.0 / spacing))]
    right = [(3.0, i * spacing) for i in range(round(2.0 / spacing))]
    top = [(3.0 - i * spacing, 2.0) for i in range(round(1.0 / spacing))]
    left = [(2.0, 2.0 - i * spacing) for i in range(round(2.0 / spacing))]
    return canonical(np.asarray(bottom + right + top + left))


def _planes() -> np.ndarray:
    return (np.arange(40) + 0.5) * H


def _gate(loop: np.ndarray, probe_nm: float = 1.9) -> dict[str, object]:
    planes = _planes()
    return gate(loop, spacing_nm=H, planes_nm=planes, probe_nm=np.full(planes.size, probe_nm))


def test_ver51_gate_criteria_fire() -> None:
    record = _gate(_rectangle())
    assert record["vertex_spacing"]["value_nm"] == pytest.approx(0.1)  # type: ignore[index]
    assert record["band"]["low"]["value_nm"] == pytest.approx(0.1)  # type: ignore[index]
    assert record["constriction"]["r_nm"] == pytest.approx(2.0)  # type: ignore[index]

    short = _rectangle()
    # Clockwise, the bottom edge runs towards smaller r: put a vertex 0.03 nm before (2.3, 0).
    before = int(np.flatnonzero(np.isclose(short[:, 0], 2.3) & (short[:, 1] == 0.0))[0])
    short = np.insert(short, before, [2.33, 0.0], axis=0)
    with pytest.raises(ContourGateError) as caught:
        _gate(short)
    assert caught.value.criterion == "minimum vertex spacing"
    assert "0.03 nm long" in caught.value.measured
    assert "h_c = 0.05 nm" in caught.value.threshold
    assert "(2.3150, 0.0000)" in caught.value.where

    slot = _rectangle()
    # A slot 0.08 nm wide and 0.4 nm deep in the outer wall at z = 1, which runs down.
    wall = int(np.flatnonzero((slot[:, 0] == 3.0) & np.isclose(slot[:, 1], 1.0))[0])
    notch = [(3.0, 1.04), (2.6, 1.04), (2.6, 0.96), (3.0, 0.96)]
    slot = np.vstack((slot[:wall], notch, slot[wall + 1 :]))
    with pytest.raises(ContourGateError) as caught:
        _gate(slot)
    assert caught.value.criterion == "minimum local feature size"
    assert "0.08 nm" in caught.value.measured
    assert "above 2 h_c = 0.1 nm" in caught.value.threshold
    assert caught.value.where in (
        "at (r, z) = (3.0000, 1.0400) nm",
        "at (r, z) = (3.0000, 0.9600) nm",
    )

    touching = _rectangle() - np.array([1.98, 0.0])
    with pytest.raises(ContourGateError) as caught:
        _gate(touching, probe_nm=-0.05)
    assert caught.value.criterion == "loop topology"
    assert "within 0.02 nm of the axis" in caught.value.measured
    assert "(0.0200, " in caught.value.where

    with pytest.raises(ContourGateError) as caught:
        _gate(_rectangle(), probe_nm=2.1)
    assert caught.value.criterion == "radius profile"
    assert "0.1 nm inside the probe radius 2.1000 nm" in caught.value.measured
    assert "r_c - R_p >= -h_c = -0.05 nm" in caught.value.threshold
    assert "(2.0000, 0.0250)" in caught.value.where

    with pytest.raises(ContourGateError) as caught:
        _gate(_rectangle(), probe_nm=0.0)
    assert caught.value.criterion == "radius profile"
    assert "2 nm outside the probe radius 0.0000 nm" in caught.value.measured
    assert "r_c - R_p <= 1.5 nm" in caught.value.threshold

    bowtie = np.array([[2.0, 0.0], [3.0, 1.0], [3.0, 0.0], [2.0, 1.0]])
    with pytest.raises(ContourGateError) as caught:
        _gate(bowtie)
    assert caught.value.criterion == "validity and simplicity"
    assert "(2.5000, 0.5000)" in caught.value.where

    with pytest.raises(ContourGateError) as caught:
        _gate(np.array([[2.0, 0.0], [3.0, 1.0]]))
    assert caught.value.criterion == "validity and simplicity"
    assert "fewer than three vertices" in caught.value.measured


def _failing_loops() -> dict[str, tuple[np.ndarray, float]]:
    short = _rectangle()
    before = int(np.flatnonzero(np.isclose(short[:, 0], 2.3) & (short[:, 1] == 0.0))[0])
    short = np.insert(short, before, [2.33, 0.0], axis=0)
    slot = _rectangle()
    wall = int(np.flatnonzero((slot[:, 0] == 3.0) & np.isclose(slot[:, 1], 1.0))[0])
    notch = [(3.0, 1.04), (2.6, 1.04), (2.6, 0.96), (3.0, 0.96)]
    slot = np.vstack((slot[:wall], notch, slot[wall + 1 :]))
    return {
        "spacing": (short, 1.9),
        "feature": (slot, 1.9),
        "axis": (_rectangle() - np.array([1.98, 0.0]), -0.05),
        "band low": (_rectangle(), 2.1),
        "band high": (_rectangle(), 0.0),
        "bowtie": (np.array([[2.0, 0.0], [3.0, 1.0], [3.0, 0.0], [2.0, 1.0]]), 1.9),
        "two vertices": (np.array([[2.0, 0.0], [3.0, 1.0]]), 1.9),
        "spacing and band": (short, 2.1),
    }


def test_ver55_measure_is_the_gate_without_the_raise() -> None:
    planes = _planes()

    def both(loop: np.ndarray, probe: float) -> tuple[object, object]:
        radii = np.full(planes.size, probe)
        measured = measure(loop, spacing_nm=H, planes_nm=planes, probe_nm=radii)
        try:
            return measured, gate(loop, spacing_nm=H, planes_nm=planes, probe_nm=radii)
        except ContourGateError as refusal:
            return measured, refusal

    measured, record = both(_rectangle(), 1.9)
    assert measured.passed  # type: ignore[attr-defined]
    assert measured.record == record  # type: ignore[attr-defined]

    for name, (loop, probe) in _failing_loops().items():
        measured, refusal = both(loop, probe)
        assert isinstance(refusal, ContourGateError), name
        failures = measured.failures  # type: ignore[attr-defined]
        assert not measured.passed, name  # type: ignore[attr-defined]
        first = failures[0]
        assert (first.criterion, first.measured, first.threshold, first.where) == (
            refusal.criterion,
            refusal.measured,
            refusal.threshold,
            refusal.where,
        ), name
        assert str(first) == str(refusal), name

    measured, _ = both(*_failing_loops()["spacing and band"])
    assert [failure.criterion for failure in measured.failures] == [  # type: ignore[attr-defined]
        "minimum vertex spacing",
        "radius profile",
    ]
    assert set(measured.record) >= {  # type: ignore[attr-defined]
        "axis_clearance",
        "vertex_spacing",
        "feature_size",
        "radius_profile",
        "band",
        "constriction",
    }


def _is_simple(loop: np.ndarray) -> bool:
    try:
        check_loop(loop)
    except ValueError as refusal:
        assert "the loop is not simple" in str(refusal)
        return False
    return True


def test_ver51_an_outline_is_simple_exactly_where_geos_finds_it_so() -> None:
    # A crossing missed between two edges far apart along the loop would reach the mesher.
    turns = np.linspace(0.0, 2.0 * np.pi, 2000, endpoint=False)
    radii = 1.0 + 0.2 * np.sin(9.0 * turns)
    fine = np.column_stack((5.0 + radii * np.cos(turns), radii * np.sin(turns)))
    late, far = fine.copy(), fine.copy()
    late[[-2, -1]] = late[[-1, -2]]
    far[[500, 1500]] = far[[1500, 500]]
    loops = {name: loop for name, (loop, _) in _failing_loops().items() if len(loop) > 2}
    loops |= {"fine": fine, "crossing at its last edges": late, "crossing far along": far}
    rng = np.random.default_rng(20261227)
    loops |= {f"drawn {k}": rng.random((3 + k % 6, 2)) for k in range(400)}
    verdicts = {name: _is_simple(loop) for name, loop in loops.items()}
    assert verdicts == {name: bool(LinearRing(loop).is_simple) for name, loop in loops.items()}
    assert verdicts["fine"] and not verdicts["bowtie"]
    assert 50 < sum(verdicts.values()) < 350, "the drawn loops are nearly all of one kind"


@pytest.mark.parametrize(
    "loop",
    [
        [(0, 0), (4, 0), (4, 4), (2, 0), (0, 4)],
        [(0, 0), (4, 0), (4, 2), (3, 0), (1, 0), (0, 2)],
        [(1, 1), (3, 3), (3, 0), (2, 2), (0, 3)],
    ],
    ids=["a vertex on an edge", "an edge along an edge", "a vertex on a slanted edge"],
)
def test_ver51_an_outline_that_only_touches_itself_is_refused(loop: list[tuple[int, int]]) -> None:
    # A touch has a turn of exactly zero, which the test of a proper crossing passes over.
    assert not _is_simple(np.array(loop, dtype=np.float64))


def test_ver51_a_crossing_is_named_by_its_first_pair_of_edges() -> None:
    loop = np.array([(0, 0), (4, 4), (4, 0), (0, 4), (0, 3), (5, 3), (5, 5), (-1, 5)], dtype=float)
    with pytest.raises(ValueError, match=r"edge 0 from \(r, z\) = \(0, 0\) crosses edge 2 from"):
        check_loop(loop)


def _raised(build: object) -> ContourGateError:
    with pytest.raises(ContourGateError) as caught:
        build()  # type: ignore[operator]
    return caught.value


def _worded(error: ContourGateError) -> Said:
    worded = said(refusal_of(error), Look())
    assert worded is not None, error.criterion
    return worded


def _measured(loop: np.ndarray, probe: float) -> tuple[dict[str, object], ContourGateError]:
    planes = _planes()
    found = measure(loop, spacing_nm=H, planes_nm=planes, probe_nm=np.full(planes.size, probe))
    return found.record, found.failures[0]


def test_ver51_each_outline_check_carries_its_numbers_and_the_workbench_words_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Each of stage 4's thirteen places, raised as the gate tests above raise it.
    r_nm, z_nm = _axes()
    r, z = np.meshgrid(r_nm, z_nm)
    closed = ((r >= 2.0) & (r <= 3.0) & (z >= 1.0) & (z <= 4.0)).astype(float)
    closed[(z >= 2.0) & (z <= 2.5) & (r <= 2.0)] = 1.0
    edge = closed.copy()
    edge[:, -1] = 1.0
    edge[(z >= 2.0) & (z <= 2.5)] = 0.0
    body = box(2.0, 0.0, 3.0, 2.0)
    island = box(4.0, 0.5, 4.5, 1.0)
    delta = contour.CLOSING_SPACINGS * H
    stopped = {
        "on the axis": _raised(lambda: extract_loops(closed, r_nm, z_nm, 0.25)),
        "off the map": _raised(lambda: extract_loops(edge, r_nm, z_nm, 0.25)),
        "nothing above": _raised(
            lambda: condition(
                closed,
                r_nm,
                z_nm,
                spacing_nm=H,
                isolevel=1.5,
                smoothing="none",
                simplify_tol_nm=0.0,
            )
        ),
        "nothing kept": _raised(lambda: close_and_open(Polygon(), delta)),
        "in pieces": _raised(lambda: close_and_open(body.union(island), delta)),
    }
    with monkeypatch.context() as patched:
        # Douglas-Peucker with its topology kept leaves a polygon; a stand-in leaves none.
        patched.setattr(Polygon, "simplify", lambda *_, **__: Polygon())
        stopped["simplified"] = _raised(lambda: simplify(_rectangle(), 0.2))
    short = _failing_loops()["spacing"][0]
    slot = _failing_loops()["feature"][0]
    records: dict[str, dict[str, object]] = {}
    for name, (loop, probe) in {
        "crossing": (_failing_loops()["bowtie"][0], 1.9),
        "near the axis": _failing_loops()["axis"],
        "spacing": (short, 1.9),
        "pinch": (slot, 1.9),
        "no plane": (_rectangle() + np.array([0.0, 10.0]), 1.9),
        "inside": (_rectangle(), 2.1),
        "outside": (_rectangle(), 0.0),
    }.items():
        records[name], stopped[name] = _measured(loop, probe)
    numbers = {name: dict(error.numbers) for name, error in stopped.items()}
    worded = {name: _worded(error) for name, error in stopped.items()}
    titles = {name: each.title for name, each in worded.items()}

    assert numbers["on the axis"] == {
        "isolevel": 0.25,
        "closed_spans": 1.0,
        "z_low_nm": pytest.approx(2.0),
        "z_high_nm": pytest.approx(2.5),
        "r_nm": 0.0,
        "z_nm": pytest.approx(2.25),
    }
    assert numbers["off the map"]["edge_r_nm"] == pytest.approx(float(r_nm[-1]))
    assert (numbers["off the map"]["r_nm"], numbers["off the map"]["z_nm"]) == pytest.approx(
        stopped["off the map"].location_nm
    )
    assert numbers["nothing above"] == {"isolevel": 1.5, "largest": 1.0}
    assert numbers["nothing kept"] == {"closing_nm": delta}
    assert numbers["in pieces"]["parts"] == 2
    assert (numbers["in pieces"]["r_nm"], numbers["in pieces"]["z_nm"]) == pytest.approx(
        (4.25, 0.75)
    )
    assert numbers["simplified"] == {"tolerance_nm": 0.2}
    assert numbers["crossing"] == {"vertices": 4, "r_nm": 2.5, "z_nm": 0.5}
    assert (
        numbers["near the axis"]["clearance_nm"]
        == records["near the axis"]["axis_clearance"]["value_nm"]
    )  # type: ignore[index]
    assert numbers["spacing"]["length_nm"] == records["spacing"]["vertex_spacing"]["value_nm"]  # type: ignore[index]
    assert numbers["pinch"]["size_nm"] == records["pinch"]["feature_size"]["value_nm"]  # type: ignore[index]
    assert numbers["no plane"]["planes"] == _planes().size
    assert -numbers["inside"]["inside_nm"] == records["inside"]["band"]["low"]["value_nm"]  # type: ignore[index]
    assert numbers["outside"]["outside_nm"] == records["outside"]["band"]["high"]["value_nm"]  # type: ignore[index]
    assert titles == {
        "on the axis": "The outline closes on the axis",
        "off the map": "The outline runs off the map",
        "nothing above": "No part of the map reaches the isolevel",
        "nothing kept": "No part of the map reaches the isolevel",
        "in pieces": "The outline is in pieces",
        "simplified": "Simplifying broke the outline",
        "crossing": "The outline crosses itself",
        "near the axis": "The outline comes too close to the axis",
        "spacing": "Two vertices are too close together",
        "pinch": "The outline is too narrow in one place",
        "no plane": "The outline crosses no plane of the map",
        "inside": "The outline cuts into the atoms",
        "outside": "The outline is too far from the atoms",
    }
    assert all(len(each.lines) == 2 for each in worded.values())
    assert {name for name, each in worded.items() if each.field != "geometry.contour.isolevel"} == {
        "simplified"
    }
    assert worded["simplified"].field == "geometry.contour.simplify_tol_nm"
    assert Look().text(delta, "nm", exact=True) in worded["nothing kept"].lines[0]
    assert "z = 2.00\u202fnm to 2.50\u202fnm" in worded["on the axis"].lines[0]
    assert "0.100\u202fnm inside the probe radius of 2.10\u202fnm" in worded["inside"].lines[0]
    assert "(r, z) = (2.00\u202fnm, 0.0250\u202fnm)" in worded["inside"].lines[0]
    assert (
        "has 2 vertices" in _worded(_measured(np.array([[2.0, 0.0], [3.0, 1.0]]), 1.9)[1]).lines[0]
    )


def test_ver51_spacing_and_canonical_form() -> None:
    loop = np.array([[2.0, 0.0], [2.0, 1.0], [2.02, 1.0], [3.0, 1.0], [3.0, 0.0]])
    spaced, removed = enforce_spacing(loop, H)
    assert removed == 1
    assert [2.02, 1.0] not in spaced.tolist(), "the collinear endpoint costs no area"
    assert min_vertex_spacing(spaced) >= H

    shuffled = np.roll(_rectangle()[::-1], 7, axis=0)
    ordered = canonical(shuffled)
    assert signed_area(ordered) < 0.0
    assert ordered[0].tolist() == [2.0, 0.0]


def test_ver51_probe_ring_closed_form() -> None:
    from nanopnp.geometry.probe import CHUNK_ELEMENTS

    assert CHUNK_ELEMENTS * 8 == 32_000_000

    rho0, z0, radius, shift = 2.4, 1.0, 0.17, 0.3
    angles = 2.0 * np.pi * np.arange(12) / 12
    ring = np.column_stack((rho0 * np.cos(angles), rho0 * np.sin(angles), np.full(12, z0)))
    frames = np.stack((ring, ring + np.array([0.0, 0.0, shift])))
    z = np.linspace(-1.0, 3.0, 17)

    def exact(centre: float) -> np.ndarray:
        return np.sqrt(rho0**2 + (z - centre) ** 2) - radius

    radii = np.full(12, radius)
    assert np.max(np.abs(probe_radius_profile(frames[:1], radii, z) - exact(z0))) <= 1e-12
    mean = 0.5 * (exact(z0) + exact(z0 + shift))
    assert np.max(np.abs(probe_radius_profile(frames, radii, z) - mean)) <= 1e-12
    with pytest.raises(InvalidValueError, match="11 radii for 12 atoms"):
        probe_radius_profile(frames, radii[:11], z)


@pytest.fixture(scope="module")
def tube(tube_pdb: Path) -> Path:
    return tube_pdb


def _case(directory: Path, pdb: Path, *, geometry: str = "", name: str = "tube") -> Path:
    block = yaml.safe_load(geometry) if geometry else {"geometry": {}}
    block["geometry"].setdefault("density", {}).setdefault("atoms", "as_loaded")
    geometry = yaml.safe_dump(block, default_flow_style=None)
    path = directory / f"{name}.case.yaml"
    path.write_text(
        f"schema: {CASE_SCHEMA}\n"
        f"name: {name}\n"
        "structure:\n"
        f"  source: {{path: {pdb}}}\n"
        "  symmetry: {point_group: C12}\n"
        f"{geometry}"
        "electrolyte:\n"
        "  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
        "  concentration_M: 0.1\n"
        "  parameters: willems2020_nacl\n"
        "boundary_conditions: {bias_V: 0.1}\n"
        "physics: {model: epnp-ns, solid_permittivities: {membrane: 3.2}}\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture(scope="module")
def tube_store(tmp_path_factory: pytest.TempPathFactory) -> Store:
    return Store(tmp_path_factory.mktemp("tube-store"))


_KEY_SCRIPT = """
import sys
from nanopnp.core.stages import create
from nanopnp.io.artefact import StageInputs
from nanopnp.pipeline.case import load_case, resolve
case = load_case(sys.argv[1])
resolved = resolve(case)
structure = create("structure").key(StageInputs(resolved=resolved))
density = create("density").key(StageInputs(resolved=resolved, upstream={"structure": structure}))
symmetry = create("symmetry").key(StageInputs(resolved=resolved, upstream={"density": density}))
inputs = StageInputs(resolved=resolved, upstream={"structure": structure, "symmetry": symmetry})
print(create("contour").key(inputs).hash)
"""


def _key_artefact(case_path: Path) -> Artefact:
    case = load_case(case_path)
    structure = create("structure").key(StageInputs(resolved=resolve(case)))  # type: ignore[attr-defined]
    density = create("density").key(  # type: ignore[attr-defined]
        StageInputs(resolved=resolve(case), upstream={"structure": structure})
    )
    symmetry = create("symmetry").key(  # type: ignore[attr-defined]
        StageInputs(resolved=resolve(case), upstream={"density": density})
    )
    inputs = StageInputs(
        resolved=resolve(case), upstream={"structure": structure, "symmetry": symmetry}
    )
    key: Artefact = create("contour").key(inputs)  # type: ignore[attr-defined]
    return key


def _key(case_path: Path) -> str:
    return _key_artefact(case_path).hash


# FR-27, VER-23
def test_ver51_artefact_and_key(
    tube: Path, tube_store: Store, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = _case(tmp_path, tube)
    result = Session(tube_store, write=False).run(Case.load(case), upto="contour")
    artefact = result.artefacts["contour"]
    assert artefact.hash == _key(case)
    profile = load_profile(artefact.payload[PAYLOAD_NAME])
    assert profile.provenance.source == PIPELINE_SOURCE
    assert not profile.is_reference
    assert profile.name == f"contour-{artefact.hash[:12]}"
    assert profile.provenance.sha256 == result.artefacts["symmetry"].summary["payload_digest"]
    assert profile.is_clockwise
    loop = profile.as_array()
    assert loop[0, 1] == loop[:, 1].min()
    assert artefact.summary["vertex_count"] == len(loop)
    again = load_profile(write_profile(profile, tmp_path / "copy.yaml"))
    assert again == profile

    completed = subprocess.run(
        [sys.executable, "-c", _KEY_SCRIPT, str(case)], capture_output=True, text=True, check=True
    )
    assert completed.stdout.strip() == artefact.hash

    base = _key(case)
    for geometry in (
        "geometry: {contour: {isolevel: 0.3}}\n",
        "geometry: {contour: {smoothing: none}}\n",
        "geometry: {contour: {simplify_tol_nm: 0.03}}\n",
        "geometry: {density: {grid_spacing_nm: 0.04}}\n",
    ):
        assert _key(_case(tmp_path, tube, geometry=geometry, name="moved")) != base, geometry
    assert _key(_case(tmp_path, tube, name="renamed")) == base
    parameters = artefact.parameters
    for name, value in contour.KEY_CONSTANTS.items():
        assert parameters[name] == value
    assert parameters["radius_set"]["name"] == "pdb2pqr_charmm"  # type: ignore[index]
    closing, taubin_key = parameters["closing"], parameters["taubin"]
    assert closing["radius"] == f"{contour.CLOSING_SPACINGS:g}h" == "2h"  # type: ignore[index]
    assert closing["quad_segs"] == contour.QUAD_SEGS  # type: ignore[index]
    assert taubin_key["resample"] == f"h/{1 / contour.RESAMPLE_SPACINGS:g}" == "h/2"  # type: ignore[index]
    assert taubin_key["lambda"] == contour.TAUBIN_LAMBDA  # type: ignore[index]
    assert taubin_key["mu"] == contour.TAUBIN_MU  # type: ignore[index]
    assert taubin_key["passes"] == contour.TAUBIN_PASSES  # type: ignore[index]
    assert parameters["band"]["high_nm"] == contour.BAND_HIGH_NM  # type: ignore[index]
    assert parameters["feature"]["factor"] == contour.FEATURE_FACTOR  # type: ignore[index]
    for name in contour.KEY_CONSTANTS:
        changed = {**contour.KEY_CONSTANTS, name: "changed"}
        monkeypatch.setattr(contour_stage, "KEY_CONSTANTS", changed)
        assert _key(case) != base, name
    monkeypatch.undo()

    stored = tube_store.get(artefact.schema, artefact.hash)
    assert stored is not None
    assert not stored.hand_substituted
    path = stored.payload[PAYLOAD_NAME]
    path.write_text(path.read_text(encoding="utf-8").replace("name: contour-", "name: edited-"))
    assert tube_store.get(artefact.schema, artefact.hash).hand_substituted  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("contour_block", "message"),
    [
        ("{isolevel: 0.0}", r"isolevel is 0\.0\. .* lie in \(0, 1\)"),
        ("{isolevel: 1.0}", r"isolevel is 1\.0\. .* lie in \(0, 1\)"),
        ("{isolevel: .nan}", r"isolevel is nan"),
        (
            "{simplify_tol_nm: 0.0}",
            r"simplify_tol_nm is 0\.0 nm\. .* below the density grid "
            r"spacing h = 0\.05 nm",
        ),
        ("{simplify_tol_nm: 0.05}", r"simplify_tol_nm is 0\.05 nm\. .* h = 0\.05 nm"),
        ("{simplify_tol_nm: .inf}", r"simplify_tol_nm is inf nm"),
        ("{spline: true, smoothing: none}", r"contour\.spline is true beside .*smoothing: none"),
        (
            "{spline: true, simplify_tol_nm: 0.01}",
            r"simplify_tol_nm is 0\.01 nm beside geometry\.contour\.spline: true",
        ),
    ],
)
def test_ver51_case_value_refusals(
    tube: Path, tmp_path: Path, contour_block: str, message: str
) -> None:
    case = _case(tmp_path, tube, geometry=f"geometry: {{contour: {contour_block}}}\n")
    with pytest.raises(CaseValidationError, match=message):
        resolve(load_case(case))


def test_ver51_case_values_and_walk(tube: Path, tube_store: Store, tmp_path: Path) -> None:
    from nanopnp.geometry.region import RegionGateError
    from nanopnp.sweep.plan import plan_from_document

    case = _case(tmp_path, tube)
    ran = Session(tube_store, write=False).run(Case.load(case), upto="contour")
    assert [record.name for record in ran.stages] == [
        "case",
        "structure",
        "density",
        "symmetry",
        "contour",
    ]
    group = ran.manifest.geometry_and_mesh
    recorded = group["contour"]
    for key in (
        "isolevel",
        "smoothing",
        "simplify_tol_nm",
        "h_c_nm",
        "vertex_count",
        "min_vertex_spacing_nm",
        "min_feature_size_nm",
        "holes_filled",
        "band",
        "constriction",
    ):
        assert key in recorded, key  # type: ignore[operator]
    assert recorded["band"]["low"]["value_nm"] >= -H  # type: ignore[index]

    assert selected_stages(resolve(load_case(case)), None) == (
        "case",
        "structure",
        "protonation",
        "density",
        "symmetry",
        "contour",
        "region",
        "mesh",
        "charge",
        "materials",
        "solve",
        "qoi",
        "report",
    )
    with pytest.raises(RegionGateError, match=r"centre_z_nm = 0 nm"):
        Session(tube_store, write=False).run(Case.load(case), upto="region")
    sweep = tmp_path / "sweep.yaml"
    sweep.write_text(
        "schema: nanopnp/sweep/v0.5\n"
        "name: contour-sweep\n"
        f"base: {case}\n"
        "axes:\n"
        "  - {name: bias, path: boundary_conditions.bias_V, values: [0.05, 0.1]}\n",
        encoding="utf-8",
    )
    assert len(plan_from_document(sweep).points) == 2

    fine = "geometry: {density: {grid_spacing_nm: 0.03}, contour: {simplify_tol_nm: 0.035}}\n"
    with pytest.raises(CaseValidationError, match=r"h = 0\.03 nm"):
        resolve(load_case(_case(tmp_path, tube, geometry=fine, name="fine")))
    coarse = "geometry: {contour: {simplify_tol_nm: 0.035}}\n"
    assert resolve(load_case(_case(tmp_path, tube, geometry=coarse, name="coarse"))).contour


def test_ver51_gate_failure_aborts_the_walk(tube: Path, tube_store: Store, tmp_path: Path) -> None:
    case = _case(tmp_path, tube, geometry="geometry: {contour: {isolevel: 0.999}}\n", name="high")
    with pytest.raises(ContourGateError, match=r"loop topology: the map has no closed contour"):
        Session(tube_store, write=False).run(Case.load(case), upto="contour")
    assert not tube_store.contains(_key_artefact(case))


# -- the spline ---------------------------------------------------------------


def test_ver161_the_spline_follows_a_circle_and_samples_it_evenly() -> None:
    # A smoothing spline, or one fitted to fewer points, would draw the pore narrower.
    angle = 2.0 * math.pi * np.arange(40) / 40.0
    circle = np.column_stack((2.0 + 0.3 * np.cos(angle), 0.3 * np.sin(angle)))
    drawn = splined(circle, contour.SPLINE_SPACINGS * H)
    radius = np.hypot(drawn[:, 0] - 2.0, drawn[:, 1])
    assert np.abs(radius - 0.3).max() < 1e-6
    assert len(drawn) == round(2.0 * math.pi * 0.3 / (contour.SPLINE_SPACINGS * H))
    chords = np.linalg.norm(np.roll(drawn, -1, axis=0) - drawn, axis=1)
    assert np.ptp(chords) < 1e-6
    assert min_vertex_spacing(drawn) >= H


PINNED = {
    "stage 4": "83f3a84f8cef32160493c1909098e1ecd531864a3155ef12c8dc8f7eaac852b5",
    "case": "0486e1c2d9a245235687fde4f38ecfb4735c5ef92a467e985d75c9844f06bf85",
}
"""Example 06's default stage-4 parameters and its case, hashed before the spline's key existed."""


def test_ver161_the_spline_off_moves_no_key_and_on_it_moves_each(
    tube: Path, tube_store: Store, tmp_path: Path
) -> None:
    # A new key that entered the hashes while off would orphan every stored run and sweep.
    from nanopnp.sweep.plan import plan_from_document

    def parameters(block: Contour) -> str:
        return content_hash(
            "nanopnp/profile/v0.5", contour_stage.contour_parameters(block, Density())
        )

    assert parameters(Contour()) == PINNED["stage 4"]
    assert parameters(Contour(spline=True)) != PINNED["stage 4"]

    example = REPOSITORY / "examples" / "06-pdb-to-mesh" / "2wcd.case.yaml"
    text = example.read_text(encoding="utf-8")
    (tmp_path / "2wcd-prepared.pdb").write_text("END\n", encoding="utf-8")
    sweep = tmp_path / "bias.sweep.yaml"
    sweep.write_text(
        "schema: nanopnp/sweep/v0.5\nname: bias\nbase: base.case.yaml\naxes:\n"
        "  - {name: bias, path: boundary_conditions.bias_V, values: [0.05, 0.1]}\n",
        encoding="utf-8",
    )
    for block, moved in (("", False), (", spline: false", False), (", spline: true", True)):
        path = tmp_path / "base.case.yaml"
        path.write_text(text.replace("simplify_tol_nm: 0.02", f"simplify_tol_nm: 0.02{block}"))
        assert block in path.read_text(encoding="utf-8")
        found = {
            CaseArtefact(load_case(path)).hash,
            plan_from_document(sweep, check_meshes=False).base_hash,
        }
        assert (found != {PINNED["case"]}) is moved and len(found) == 1, block

    plain, drawn = (
        Session(tube_store, write=False).run(
            Case.load(_case(tmp_path, tube, geometry=geometry, name=name)), upto="contour"
        )
        for geometry, name in (("", "plain"), ("geometry: {contour: {spline: true}}\n", "drawn"))
    )
    recorded = [run.manifest.geometry_and_mesh["contour"] for run in (plain, drawn)]
    assert "spline" not in recorded[0] and "simplify_tol_nm" in recorded[0]  # type: ignore[operator]
    assert recorded[1]["spline"] is True and "simplify_tol_nm" not in recorded[1]  # type: ignore[index, operator]
    deviations = [{each.path for each in run.manifest.deviations} for run in (plain, drawn)]
    assert deviations[1] - deviations[0] == {"geometry.contour.spline"}
