"""Write the solved fields, meshes and renderings of the slides as pictures without a word on them.

Run as ``uv run --frozen --with brotli python tiles.py [name ...]``. The slides' modules set these
pictures at their place and draw the outlines and the labels over them. The fields, the meshes and
the atoms are those of the report's figures: ``paper/scripts`` reads and draws them, and a missing
field is made again by ``paper/scripts/solves``.
"""

from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
PICTURES = SCRIPTS.parent / "page" / "pictures"
sys.path.insert(0, str(SCRIPTS.parents[1] / "paper" / "scripts"))

import matplotlib.pyplot as plt  # noqa: E402
from base_figures import ORANGES, PURPLES, TEALS, mirrored  # noqa: E402
from boxes import (  # noqa: E402
    COMMIT,
    INK,
    LAYER_NM,
    PITCH_NM,
    SITES,
    SLIT_NM,
    SPIKE,
    Scene,
    _openness,
    bulk,
    charged,
    draw_box,
    over,
    put_ions,
    put_water,
    shells,
    show,
    shrink,
    slit,
    veiled,
    view,
)
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.colors import LogNorm, Normalize, TwoSlopeNorm  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from PIL import Image  # noqa: E402
from shapes import draw_mesh  # noqa: E402
from sphere_figures import arrows  # noqa: E402
from style import CACHE, CATION, SOLID, _few_colours, begin, committed  # noqa: E402

Window = tuple[float, float, float, float]
DOTS = 192
"""Two dots to a pixel of the slide of 1280 by 720."""


def tile(wide: float, tall: float, window: Window | None = None) -> tuple[Figure, Axes]:
    """Return a figure of a size in px of the slide that one set of axes fills."""
    figure = plt.figure(figsize=(wide / 96, tall / 96))
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set_axis_off()
    if window:
        axes.set_xlim(*window[:2])
        axes.set_ylim(*window[2:])
    return figure, axes


def keep(figure: Figure, name: str, coarse: int = 1) -> None:
    """Write the picture in 256 colours."""
    held = BytesIO()
    figure.savefig(held, dpi=DOTS, facecolor="white")
    plt.close(figure)
    path = PICTURES / f"{name}.png"
    _few_colours(Image.open(held).convert("RGB"), coarse).save(path, optimize=True)
    sys.stdout.write(f"{path.name}: {path.stat().st_size / 1024:.0f} kB\n")


def base_pore() -> None:
    """Draw the four fields of the base pore under +50 mV, at both salts."""
    reach, height, radius, half = 4.6, 5.2, 2.0, 3.0
    for salt in (0.1, 1.0):
        held = np.load(CACHE / f"base-pore-{salt:g}M.npz")
        r, z = held["r"], held["z"]
        cut = np.ix_(np.flatnonzero(np.abs(z) < 5.6)[::2], np.flatnonzero(r < 4.7)[::2])
        dry = ((r[None] > radius) & (np.abs(z)[:, None] < half))[cut]
        speed = held["velocity 50mV"][..., 1] * held["velocity_scale_m_s 50mV"]
        fields = {
            "potential": (held["potential_mV 50mV"], "RdBu_r", TwoSlopeNorm(0, -60, 60)),
            "na": (held["Na+ over bulk 50mV"], PURPLES, LogNorm(1, 10)),
            "cl": (held["Cl- over bulk 50mV"], ORANGES, Normalize(0, 1)),
            "flow": (speed, TEALS, Normalize(0, 0.08)),
        }
        r, z = r[r < 4.7][::2], z[np.abs(z) < 5.6][::2]
        both = np.concatenate([-r[::-1], r])
        for name, (field, colours, norm) in fields.items():
            figure, axes = tile(276, 312, (-reach, reach, -height, height))
            full = mirrored(field[cut], dry)
            span = (both[0], both[-1], z[0], z[-1])
            how = {"origin": "lower", "cmap": colours, "norm": norm, "aspect": "auto"}
            axes.imshow(full, extent=span, interpolation="bilinear", **how)
            axes.set_xlim(-reach, reach)
            axes.set_ylim(-height, height)
            keep(figure, f"base-{name}-{salt:g}M")


def sphere() -> None:
    """Draw the axial velocity with the sphere in the pore, and in the open pore."""
    held = np.load(CACHE / "spike3-pore.npz")
    r, z, a = held["r"], held["z"], float(held["radius_nm"])
    reach, height = 7.0, 6.4
    for tag in ("blocked", "open"):
        velocity = held[f"velocity_m_s {tag}"]
        dry = (r[None] > 4.5) & (np.abs(z)[:, None] < 6.5)
        if tag == "blocked":
            dry |= r[None] ** 2 + z[:, None] ** 2 < a**2
        full = mirrored(1e3 * velocity[..., 1], dry)[::2, ::2]
        both = np.concatenate([-r[::-1], r])[::2]
        figure, axes = tile(420, 384, (-reach, reach, -height, height))
        span = (both[0], both[-1], z[0], z[-1])
        how = {"origin": "lower", "cmap": TEALS, "norm": Normalize(0, 25), "aspect": "auto"}
        axes.imshow(full, extent=span, interpolation="bilinear", **how)
        arrows(axes, r, z, velocity, a if tag == "blocked" else None)
        axes.set_xlim(-reach, reach)
        axes.set_ylim(-height, height)
        keep(figure, f"sphere-{tag}")


def moved_mesh() -> None:
    """Draw the mesh at the wall after the wall has moved."""
    held = dict(np.load(CACHE / "spike1-mesh.npz"))
    window = (0.7, 3.3, -1.55, 1.55)
    figure, axes = tile(400, 477)
    draw_mesh(axes, {**held, "points": held["moved"]}, window, 0.9)
    keep(figure, "mesh-after", 2)


def rim() -> None:
    """Map the force that no pressure balances around a rim, for both walls."""
    for case, name in (("k1", "sharp"), ("k2", "blended")):
        held = np.load(CACHE / f"spike5a-{case}.npz")
        dry = (held["r"][None] > 2.0) & (held["z"][:, None] < 3.0)
        size = np.ma.masked_array(np.maximum(held["force"], 1e-6), dry)
        figure, axes = tile(400, 400)
        axes.set_facecolor(SOLID)
        axes.imshow(
            size[::2, ::2],
            extent=(1.7, 2.3, 2.7, 3.3),
            origin="lower",
            cmap="YlGnBu",
            norm=LogNorm(1e-3, 1e2),
            interpolation="nearest",
        )
        keep(figure, f"rim-{name}")


def wall_mesh() -> None:
    """Draw the coarse mesh at the wall."""
    held = dict(np.load(CACHE / "spike5b-wall.npz"))
    at = float(held["z_nm"])
    mesh = {k.removesuffix(" coarse"): v for k, v in held.items() if k.endswith(" coarse")}
    figure, axes = tile(300, 330)
    draw_mesh(axes, mesh, (0.6, 2.4, at - 0.99, at + 0.99), 1.2)
    keep(figure, "wall-mesh-coarse", 2)


def boxes() -> None:
    """Render the two salt boxes at one scale, in px of the slide for each nm."""
    turn, scale = view(24, 16), 34.0
    for name in ("b1", "b01"):
        atoms = bulk(name)
        half = np.abs(atoms.box / 2 @ np.abs(turn.T))
        x, y = half[0] + 0.15, half[1] + 0.15
        window = (-x, x, -y, y)
        figure, axes = tile(2 * x * scale, 2 * y * scale)
        show(axes, veiled(atoms, turn, window, scale * 2, 2.2), window)
        draw_box(axes, atoms.box, turn, front=False)
        draw_box(axes, atoms.box, turn, front=True)
        keep(figure, f"box-{name}", 3)
        sys.stdout.write(f"  {2 * x * scale:.1f} x {2 * y * scale:.1f} px\n")


def ion() -> None:
    """Render one Na+ with the four waters of its first shell."""
    atoms, count = bulk("b1"), 4
    near, window = shells(atoms)["Na"], (-0.52, 0.52, -0.52, 0.52)
    ways = [view(a, b) for a in range(0, 360, 15) for b in range(-75, 76, 15)]
    best = max(
        (
            (_openness((near[k] - atoms.na[k])[:, 0] @ t.T), k, i)
            for k in range(len(atoms.na))
            if len(near[k]) == count
            for i, t in enumerate(ways)
        ),
    )
    scene = Scene(window, 270 * 2 * 2 / 1.04)
    put_ions(scene, np.zeros((1, 3)), np.zeros((0, 3)))
    put_water(scene, (near[best[1]] - atoms.na[best[1]]) @ ways[best[2]].T, 1.25)
    figure, axes = tile(270, 270)
    show(axes, shrink(scene.picture(outline=0.6, hollows=0.25), 2), window)
    keep(figure, "shell-na", 3)


def charged_wall() -> None:
    """Render the lower half of the slit from its side, with the wall of whole charges."""
    atoms, turn = slit("W1"), view(0, 0)
    width, scale = SITES * PITCH_NM, 100.0
    window = (0.0, 4.6, -0.78, 2.9)
    fine, dots = 3, scale * 2
    water, salt, wall = (Scene(window, dots * fine) for _ in range(3))
    move = np.array([4 * PITCH_NM, 0.0, 0.0])
    na, cl = (np.mod(each + move, atoms.box) for each in (atoms.na, atoms.cl))
    moved = atoms.water + move
    moved = moved - np.floor(moved[:, :1] / atoms.box) * atoms.box
    put_water(water, moved[moved[:, 0, 1] < 1.6] @ turn.T, 1.1)
    put_ions(salt, na @ turn.T, cl @ turn.T)
    grid, chosen = charged("W1")
    for level, marked in ((-2, False), (-1, False), (0, True)):
        for at, on in zip(grid, chosen, strict=True):
            if at[1] > 3 * PITCH_NM:
                continue
            place = np.array([(at[0] + move[0]) % width, at[1], level * LAYER_NM])
            wall.sphere(place @ turn.T, 0.15, INK if on and marked else SOLID)
    back = water.picture(fade=(0, -1.6, 0.6), outline=0.3, hollows=0.3)
    back[..., :3] = 1 - 0.62 * (1 - back[..., :3])
    under = np.where(np.isfinite(salt.depth), -salt.depth, 0.0)
    veil = np.maximum(np.exp(-under / 3.0), 0.33)
    picture = over(salt.picture(outline=0.65, hollows=0.2), back, veil)
    picture = over(wall.picture(outline=0.5, hollows=0.2), picture)
    figure, axes = tile((window[1] - window[0]) * scale, (window[3] - window[2]) * scale)
    show(axes, shrink(picture, fine), window)
    keep(figure, "charged-wall", 3)
    sys.stdout.write(f"  the slit is {SLIT_NM} nm wide\n")


def displacement() -> None:
    """Draw the mean-square displacement of Na+ at 1 mol/kg, with its fitted line."""
    blocks, lags = [], np.array([])
    for replica in range(5):
        for start in ("00", "20"):
            path = f"{SPIKE}/results/series/b1-M-r{replica}-{start}.npz"
            held = np.load(BytesIO(committed(COMMIT, path)))
            blocks.append(held["msd_ions"][:, 0])
            lags = held["lags"].astype(float)
    curves = np.concatenate(blocks)
    mean = curves.mean(0)
    inside = (lags >= 20) & (lags <= 200)
    slope, start = np.polyfit(lags[inside], mean[inside], 1)
    figure, axes = tile(440, 270, (0, 300, 0, 2.4))
    axes.axvspan(20, 200, color="#ece7ff", lw=0)
    for curve in curves[::10]:
        axes.plot(lags, curve, color="#b9b2d8", lw=1.0, zorder=2)
    axes.plot(lags, mean, color=CATION, lw=3.4, zorder=4)
    line = np.array([0.0, 300.0])
    axes.plot(line, start + slope * line, color=INK, lw=1.8, ls=(0, (5, 4)), zorder=5)
    axes.set_xlim(0, 300)
    axes.set_ylim(0, 2.4)
    keep(figure, "displacement")
    sys.stdout.write(f"  a sixth of the slope: {slope / 6 * 1e3:.4f}e-9 m2/s\n")


TILES = {
    "base": base_pore,
    "sphere": sphere,
    "mesh": moved_mesh,
    "rim": rim,
    "wall-mesh": wall_mesh,
    "boxes": boxes,
    "ion": ion,
    "wall": charged_wall,
    "displacement": displacement,
}

if __name__ == "__main__":
    begin()
    PICTURES.mkdir(parents=True, exist_ok=True)
    for wanted in sys.argv[1:] or TILES:
        TILES[wanted]()
