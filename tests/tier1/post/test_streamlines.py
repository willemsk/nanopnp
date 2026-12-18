"""VER-114 (a) — streamlines traced by RK4 hold each closed-form flow's invariant, with no mesh."""

from __future__ import annotations

import numpy as np

from nanopnp.post.streamlines import trace

A_PER_S = 0.7
RADIUS_NM = 10.0


def _stagnation(r_nm: np.ndarray, z_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # Axisymmetric and divergence-free: (1/r) d(r u_r)/dr + du_z/dz = 2a - 2a = 0, so r² z holds.
    return A_PER_S * r_nm, -2.0 * A_PER_S * z_nm


def _poiseuille(r_nm: np.ndarray, z_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return np.zeros_like(r_nm), 1.0 - (r_nm / RADIUS_NM) ** 2


def _at_edge(point: np.ndarray, window: tuple[float, float, float, float], side: float) -> bool:
    # The last step is retaken to where its chord leaves the window, so it ends within the
    # chord's sag of the edge.
    r0, r1, z0, z1 = window
    return min(abs(point[0] - r0), abs(point[0] - r1), abs(point[1] - z0), abs(point[1] - z1)) < (
        1e-3 * side
    )


def test_ver114_a_streamlines_of_a_stagnation_flow_hold_r_squared_z_and_reach_the_window() -> None:
    # An Euler step needs a hundred times the steps at this tolerance and stops at max_steps
    # short of the window; a line read off its chord at the window loses r² z there.
    window = (0.5, 2.0, 0.5, 2.5)
    found = trace(_stagnation, window, tolerance=1e-10, max_steps=400)
    assert len(found.lines) >= 6
    for line in found.lines:
        held = line[:, 0] ** 2 * line[:, 1]
        assert np.max(np.abs(held / held[0] - 1.0)) < 1e-6
        assert _at_edge(line[0], window, 1.5) and _at_edge(line[-1], window, 1.5)


def test_ver114_a_streamlines_of_a_pipe_flow_keep_r_and_step_a_quarter_a_half_then_a_cell() -> None:
    # A direction left unnormalised spaces the vertices by 1 - (r/R)², off by 10⁻³ here.
    window = (0.5, 4.5, -3.0, 3.0)
    side = 4.0
    cell = side / 12
    found = trace(_poiseuille, window, tolerance=1e-10, max_steps=200)
    seeds_r = 0.5 + cell * (np.arange(12) + 0.5)
    assert len(found.lines) == 12
    for line, seed_r in zip(found.lines, seeds_r, strict=True):
        assert np.max(np.abs(line[:, 0] - seed_r)) < 1e-12
        seed = int(np.argmin(np.abs(line[:, 1] - (-3.0 + cell / 2))))
        outward = np.diff(line[seed:, 1])
        expected = np.minimum(cell * 2.0 ** np.arange(len(outward)) / 4, cell)
        # The last step ends at the window, wherever it falls.
        assert np.max(np.abs(outward[:-1] - expected[:-1])) < 1e-12 * side
        assert abs(line[-1, 1] - 3.0) < 1e-12 * side
        assert 0.0 < outward[-1] <= cell


def test_ver114_a_a_streamline_stops_where_the_field_reads_nan_and_is_not_carried_through() -> None:
    # A line stepped through a gap of NaN would run on into a region no field covers.
    def gapped(r_nm: np.ndarray, z_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        v_r, v_z = _poiseuille(r_nm, z_nm)
        return np.where(z_nm > 1.0, np.nan, v_r), np.where(z_nm > 1.0, np.nan, v_z)

    window = (0.5, 4.5, -3.0, 3.0)
    found = trace(gapped, window, tolerance=1e-10, max_steps=200)
    assert found.lines
    for line in found.lines:
        assert np.max(line[:, 1]) <= 1.0
        assert np.max(line[:, 1]) > 1.0 - 1e-5 * 4.0


def test_ver114_a_a_streamline_ends_where_the_flow_meets_itself_and_does_not_crawl() -> None:
    # Where the direction turns back within a step, as where flow from both sides meets at a
    # cell's edge, each step's two routes agree, so the step is accepted however short its chord:
    # a line not stopped there crawls on to max_steps, ten seconds of reads on a drawn map.
    def meeting(r_nm: np.ndarray, z_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return np.zeros_like(r_nm), -np.sign(z_nm - 0.1)

    window = (0.5, 4.5, -3.0, 3.0)
    found = trace(meeting, window, tolerance=1e-10, max_steps=2000)
    assert found.lines
    for line in found.lines:
        assert len(line) < 100
        assert np.min(np.abs(line[:, 1] - 0.1)) < 4.0 / 12
