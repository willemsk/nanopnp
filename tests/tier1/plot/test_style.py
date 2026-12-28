"""The house figure style: the SVG the documentation's ``--check`` compares, and its geometry."""

from __future__ import annotations

import math
from itertools import pairwise
from pathlib import Path

import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.plot import glyphs, style


def _draw(palette: style.Palette, path: Path) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    outline = [(1.0, -2.0), (3.0, -2.0), (3.0, 4.0), (1.0, 4.0)]
    with style.house_style(palette):
        figure = plt.figure(figsize=(3.0, 2.0))
        try:
            ax = figure.add_subplot()
            ax.imshow(np.arange(64.0).reshape(8, 8), extent=(0, 4, -3, 5), aspect="auto")
            glyphs.membrane(ax, outline, palette, half_thickness=1.4, r_max=4.0)
            glyphs.pore(ax, outline, palette)
            glyphs.axis_line(ax, -3.0, 5.0, palette)
            glyphs.ions(ax, [(0.5, 1.0)], 1, palette, halo=True)
            glyphs.arrow(ax, (0.2, -2.0), (0.2, 0.0), palette.ink)
            glyphs.node(ax, (2.0, 4.5), 1.0, 0.5, "stage", palette, note="note")
            style.range_axes(ax, [0.0, 4.0], [-2.0, 4.0])
            style.label(ax, (3.0, 2.0), "wall", palette.wall)
            style.leader(ax, (2.0, 0.0), (3.5, 1.0), "pore", palette.ink)
            style.dimension(ax, (3.5, -1.4), (3.5, 1.4), "2.8", palette.ink)
            style.panel_label(figure, 0.02, 0.95, "a", "Title")
            style.save_svg(figure, path)
        finally:
            plt.close(figure)


@pytest.mark.parametrize("palette", style.PALETTES, ids=lambda p: p.name)
def test_house_svg_is_byte_identical_and_leaves_rc_alone(
    palette: style.Palette, tmp_path: Path
) -> None:
    # A date, a random id or a leaked rcParam would make the docs' stale-figure check lie.
    mpl = pytest.importorskip("matplotlib")
    mpl.use("Agg")
    before = dict(mpl.rcParams)
    _draw(palette, tmp_path / "one.svg")
    _draw(palette, tmp_path / "two.svg")
    assert (tmp_path / "one.svg").read_bytes() == (tmp_path / "two.svg").read_bytes()
    assert dict(mpl.rcParams) == before


def test_outer_radius_is_where_the_outline_crosses_not_its_nearest_vertex() -> None:
    # A wedge whose outer face slopes from r = 2 at z = 0 to r = 4 at z = 2: halfway is r = 3.
    wedge = [(1.0, 0.0), (2.0, 0.0), (4.0, 2.0), (1.0, 2.0)]
    assert glyphs.outer_radius(wedge, 1.0) == pytest.approx(3.0, rel=1e-12)
    with pytest.raises(InvalidValueError, match="does not reach"):
        glyphs.outer_radius(wedge, 5.0)


def test_the_drawn_membrane_fills_every_fold_that_the_models_region_fills() -> None:
    # ClyA's outline folds inside the bilayer. The region that the solver meshes has membrane there,
    # and the oracle is the area of its membrane face, out to the reservoir's arc.
    from nanopnp.geometry.profile import load_profile
    from nanopnp.geometry.region import derive_region
    from nanopnp.io.case import Membrane, Reservoir

    membrane, reservoir = Membrane(), Reservoir()
    record = derive_region(load_profile("clya_reference_profile"), membrane, reservoir)
    half, radius = membrane.thickness_nm / 2, reservoir.radius_nm
    line = glyphs.seam(record.profile, half)
    assert line[0] == pytest.approx((record.junction_nm["cis"], half), rel=1e-12)
    assert line[-1] == pytest.approx((record.junction_nm["trans"], -half), rel=1e-12)
    inside = sum((r0 + r1) / 2 * (z0 - z1) for (r0, z0), (r1, z1) in pairwise(line))
    disc = half * math.sqrt(radius**2 - half**2) + radius**2 * math.asin(half / radius)
    assert disc - inside == pytest.approx(record.face_areas_nm2["membrane"], abs=1e-6)
