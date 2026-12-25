# ruff: noqa: RUF001
"""Figures 4-a, 4-b and 4-c: the simulated boxes of Spike 4, drawn from their equilibrated ends.

The coordinates are ``results/equil/equil-*.npz``. Their order is that of ``topology()`` in the
spike's ``runtime/md.py``: waters as O, H, H and M, then Na+, then Cl-, then the wall's sites. The
constants of the wall are those of the same script.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from io import BytesIO

import numpy as np
from atoms import Scene, over, shrink, view
from matplotlib.axes import Axes
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from scipy.ndimage import maximum_filter
from style import (
    ANION,
    CATION,
    EDGE,
    INK,
    MUTED,
    PAPER,
    SMALL,
    SOLID,
    SOLID_EDGE,
    begin,
    blank,
    canvas,
    committed,
    panel,
    save,
    scale_bar,
    write,
)

COMMIT = "9d404b2"
SPIKE = "spikes/spike-4-md-calibration"
PAIRS = {"water": 0, "b1": 20, "b01": 8, "large": 30}  # ion pairs, from BULK in md.py

OXYGEN, HYDROGEN = "#8fc4d4", "#ffffff"
NA_RADIUS, CL_RADIUS = 0.115, 0.180
"""The drawn radii of the ions in nm, near their crystal radii."""

SITES, PITCH_NM, LAYER_NM, SLIT_NM = 24, 0.3165, 0.3, 4.33
WALLS = {
    "W1": {"grid": (3, 6), "charge": -1.0, "excess": 24},
    "W2p": {"grid": (4, 6), "charge": -0.75, "excess": 24},
    "W2": {"grid": (3, 6), "charge": -0.75, "excess": 18},
}
SALT_PAIRS = 20


@dataclass
class Atoms:
    """One box with whole molecules inside it, in nm."""

    box: np.ndarray
    water: np.ndarray  # (molecules, 4, 3): O, H, H, M
    na: np.ndarray
    cl: np.ndarray


def load(name: str) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Return an equilibrated end's positions and its other arrays."""
    held = np.load(BytesIO(committed(COMMIT, f"{SPIKE}/results/equil/equil-{name}.npz")))
    return held["positions"].astype(float), dict(held)


def bulk(name: str, model: str = "M") -> Atoms:
    """Return a bulk box, each molecule wrapped as a whole by its first site."""
    where, rest = load(f"{model}-{name}")
    pairs = PAIRS[name]
    n_water = (len(where) - 2 * pairs) // 4
    box = np.full(3, float(rest["edge"]))
    water = where[: 4 * n_water].reshape(-1, 4, 3)
    water = water - np.floor(water[:, :1] / box) * box
    ions = np.mod(where[4 * n_water :], box)
    return Atoms(box, water, ions[:pairs], ions[pairs:])


def slit(variant: str) -> Atoms:
    """Return the slit with the lower charged layer at z = 0 and the upper one at ``SLIT_NM``."""
    where, rest = load(f"wall-{variant}")
    n_water = int(rest["waters"])
    n_na, top = 2 * WALLS[variant]["excess"] + SALT_PAIRS, 2 * LAYER_NM
    width = SITES * PITCH_NM
    box = np.array([width, width, top + SLIT_NM])
    shift = np.array([0.0, 0.0, top])
    water = where[: 4 * n_water].reshape(-1, 4, 3) - shift
    water = water - np.floor(water[:, :1] / box) * box
    ions = np.mod(where[4 * n_water : 4 * n_water + n_na + SALT_PAIRS] - shift, box)
    return Atoms(box, water, ions[:n_na], ions[n_na:])


def charged(variant: str) -> tuple[np.ndarray, np.ndarray]:
    """Return a face's lattice in nm and which of its sites are charged, as ``slab()`` has it."""
    grid = np.stack(np.meshgrid(range(SITES), range(SITES), indexing="ij"), -1).reshape(-1, 2)
    across, along = WALLS[variant]["grid"]
    chosen = (grid[:, 0] % (SITES // across) == 0) & (grid[:, 1] % (SITES // along) == 0)
    return (grid + 0.5) * PITCH_NM, chosen


def put_water(scene: Scene, molecules: np.ndarray, thick: float = 1.0) -> None:
    """Add waters as balls and sticks; ``molecules`` is already turned to the viewer."""
    for o, h1, h2 in molecules[:, :3]:
        scene.sphere(o, 0.062 * thick, OXYGEN)
        for h in (h1, h2):
            scene.stick(o, h, 0.026 * thick, OXYGEN)
            scene.sphere(h, 0.038 * thick, HYDROGEN)


def put_ions(scene: Scene, na: np.ndarray, cl: np.ndarray, share: float = 1.0) -> None:
    """Add the ions as spheres."""
    for at in na:
        scene.sphere(at, NA_RADIUS * share, CATION)
    for at in cl:
        scene.sphere(at, CL_RADIUS * share, ANION)


CORNERS = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], dtype=float)
EDGES = [
    (a, b) for a in range(8) for b in range(a + 1, 8) if np.abs(CORNERS[a] - CORNERS[b]).sum() == 1
]


def draw_box(axes: Axes, box: np.ndarray, turn: np.ndarray, *, front: bool) -> None:
    """Draw the box's edges: those that meet at the farthest corner, or all the others."""
    corners = (CORNERS - 0.5) * box @ turn.T
    far = int(np.argmin(corners[:, 2]))
    for a, b in EDGES:
        if (far in (a, b)) == front:
            continue
        axes.plot(
            *corners[[a, b], :2].T,
            color=INK if front else EDGE,
            lw=1.1 if front else 0.7,
            ls="-" if front else (0, (3, 2)),
            zorder=5 if front else 1,
            solid_capstyle="round",
        )


def under_surface(where: np.ndarray, box: np.ndarray, turn: np.ndarray) -> np.ndarray:
    """Return how far each point lies behind the box's surface along the line of sight."""
    eye = turn[2]
    ways = np.where(eye > 0, box - where, where) / np.maximum(np.abs(eye), 1e-9)
    return ways.min(1)


def veiled(
    atoms: Atoms,
    turn: np.ndarray,
    window: tuple[float, float, float, float],
    dots: float,
    clear: float,
) -> np.ndarray:
    """Return the picture of a box whose ions show through the water in front of them.

    An ion keeps ``exp(-d/clear)`` of its colour under ``d`` nm of water, and never under a third.
    """
    fine = 3
    middle = atoms.box / 2
    water, ions = Scene(window, dots * fine), Scene(window, dots * fine)
    seen = under_surface(atoms.water[:, 0], atoms.box, turn) < 1.6
    put_water(water, (atoms.water[seen] - middle) @ turn.T, 1.25)
    put_ions(ions, (atoms.na - middle) @ turn.T, (atoms.cl - middle) @ turn.T)
    half = float(np.abs(atoms.box / 2 @ np.abs(turn.T))[2])
    # The front of the box over each pixel, from its nearest atoms in a small neighbourhood.
    reach = round(0.5 * dots * fine)
    front = maximum_filter(
        np.where(np.isfinite(water.depth), water.depth, -half)[::fine, ::fine], reach // fine
    )
    front = np.repeat(np.repeat(front, fine, 0), fine, 1)[
        : water.depth.shape[0], : water.depth.shape[1]
    ]
    under = np.maximum(front - np.where(np.isfinite(ions.depth), ions.depth, 0.0), 0.0)
    back = water.picture(fade=(half, -half, 0.75), outline=0.30, hollows=0.35)
    back[..., :3] = 1 - 0.62 * (1 - back[..., :3])
    top = ions.picture(outline=0.65, hollows=0.2)
    return shrink(over(top, back, np.maximum(np.exp(-under / clear), 0.33)), fine)


def show(axes: Axes, picture: np.ndarray, window: tuple[float, float, float, float]) -> None:
    """Put a picture on axes in nm."""
    axes.imshow(np.clip(picture, 0, 1), extent=window, zorder=3, interpolation="antialiased")
    axes.set_xlim(window[0], window[1])
    axes.set_ylim(window[2], window[3])


def ion_key(axes: Axes, *, water: bool = True, **where: object) -> None:
    """Add the key of the ions and the water."""
    dot = {"marker": "o", "ls": "none", "mec": INK, "mew": 0.8}
    entries = [
        Line2D([], [], mfc=CATION, ms=8.5, label="Na⁺", **dot),
        Line2D([], [], mfc=ANION, ms=12, label="Cl⁻", **dot),
    ]
    if water:
        entries.append(Line2D([], [], mfc=OXYGEN, ms=6.5, label="water", **dot))
    axes.legend(handles=entries, **{"ncol": 3, "handletextpad": 0.3, "columnspacing": 1.3, **where})


def figure_4a() -> None:
    """Draw the three salt boxes at one scale."""
    turn = view(24, 16)
    names = {
        "b1": ("1 mol/kg", "20 Na⁺, 20 Cl⁻\nand 1,110 waters"),
        "b01": ("0.1 mol/kg", "8 Na⁺, 8 Cl⁻\nand 4,441 waters"),
        "large": ("0.1 mol/kg, large", "30 Na⁺, 30 Cl⁻\nand 16,650 waters"),
    }
    held = {name: bulk(name) for name in names}
    halves = {n: np.abs(a.box / 2 @ np.abs(turn.T)) for n, a in held.items()}
    gap = 0.9
    span = 2 * sum(h[0] for h in halves.values()) + 2 * gap + 0.5
    inch = 9.9 / span
    tall = 2 * halves["large"][1]
    height = tall * inch + 1.65
    figure = canvas(height)
    left = 0.05 + 0.25 * inch
    for name, atoms in held.items():
        wide, high = 2 * halves[name][0], 2 * halves[name][1]
        window = (-wide / 2 - 0.2, wide / 2 + 0.2, -high / 2 - 0.2, high / 2 + 0.2)
        axes = blank(
            figure,
            (left - 0.2 * inch, 1.18, (wide + 0.4) * inch, (high + 0.4) * inch),
        )
        show(axes, veiled(atoms, turn, window, inch * 192, 2.2), window)
        draw_box(axes, atoms.box, turn, front=False)
        draw_box(axes, atoms.box, turn, front=True)
        title, contents = names[name]
        middle = left + wide * inch / 2
        write(figure, middle, 0.94, title, ha="center", weight="semibold")
        write(
            figure,
            middle,
            0.80,
            f"edge {atoms.box[0]:.2f} nm\n{contents}",
            ha="center",
            va="top",
            size=SMALL,
            color=MUTED,
            linespacing=1.35,
        )
        left += (wide + gap) * inch
    key = blank(figure, (0.1, height - 1.0, 4.0, 0.9))
    key.set_xlim(0, 4.0 / inch)
    key.set_ylim(0, 0.9 / inch)
    ion_key(key, loc="upper left", borderaxespad=0.1)
    scale_bar(key, 0.1 / inch, 0.12 / inch, 2.0, "2 nm")
    save(figure, "4-a", vector=False)


FIRST_SHELL_NM = {"Na": 0.29, "Cl": 0.355}
"""The first minimum of the Na-O and of the Cl-O distribution over the 200 ns of production.

They are read from ``rdf`` of ``results/series/b1-M-*.npz`` by ``first_minima()``.
"""


def first_minima() -> dict[str, float]:
    """Return the first minimum behind the first peak of both ion-oxygen distributions, in nm."""
    counts: np.ndarray | float = 0.0
    for replica in range(5):
        for start in ("00", "20"):
            path = f"{SPIKE}/results/series/b1-M-r{replica}-{start}.npz"
            counts = counts + np.load(BytesIO(committed(COMMIT, path)))["rdf"].sum(0)
    middle = (np.arange(500) + 0.5) * 0.002
    found = {}
    for row, ion in enumerate(("Na", "Cl")):
        shell = np.asarray(counts)[row] / middle**2
        top = int(np.argmax(shell))
        smooth = np.convolve(shell, np.ones(9) / 9, "same")
        found[ion] = float(middle[top + int(np.argmin(smooth[top : top + 100]))])
    return found


def shells(atoms: Atoms) -> dict[str, list[np.ndarray]]:
    """Return, for each ion, its first shell's waters, moved beside it across the periodic edges."""
    found: dict[str, list[np.ndarray]] = {"Na": [], "Cl": []}
    for ion, places in (("Na", atoms.na), ("Cl", atoms.cl)):
        for at in places:
            shift = np.round((atoms.water[:, 0] - at) / atoms.box) * atoms.box
            near = np.linalg.norm(atoms.water[:, 0] - shift - at, axis=1) < FIRST_SHELL_NM[ion]
            found[ion].append(atoms.water[near] - shift[near][:, None])
    return found


def put_wires(scene: Scene, molecules: np.ndarray) -> None:
    """Add waters as thin sticks alone."""
    for o, h1, h2 in molecules[:, :3]:
        for h in (h1, h2):
            scene.stick(o, h, 0.012, "#6aa9bd")


def one_ion(axes: Axes, ion: str, atoms: Atoms, pick: int, inch: float) -> None:
    """Draw one ion with its first shell, and the distance to its nearest oxygen."""
    centre = (atoms.na if ion == "Na" else atoms.cl)[pick]
    near = shells(atoms)[ion][pick] - centre
    others = [atoms.na - centre, atoms.cl - centre]
    others = [o - np.round(o / atoms.box) * atoms.box for o in others]
    # Look along the direction in which the shell overlaps itself least.
    turn = min(
        (view(a, b) for a in range(0, 360, 15) for b in range(-75, 76, 15)),
        key=lambda t: -_openness(near[:, 0] @ t.T),
    )
    window = (-0.52, 0.52, -0.46, 0.46)
    scene = Scene(window, inch * 192 * 2)
    put_ions(
        scene,
        *((np.zeros((1, 3)), others[0][:0]) if ion == "Na" else (others[0][:0], np.zeros((1, 3)))),
    )
    put_water(scene, near @ turn.T, 1.25)
    show(axes, shrink(scene.picture(outline=0.6, hollows=0.25), 2), window)
    oxygens = near[:, 0] @ turn.T
    flat = np.linalg.norm(oxygens[:, :2], axis=1)
    chosen = int(np.argmax(flat))
    axes.plot([0, oxygens[chosen, 0]], [0, oxygens[chosen, 1]], color="white", lw=2.4, zorder=8)
    axes.plot([0, oxygens[chosen, 0]], [0, oxygens[chosen, 1]], color=INK, lw=1.2, zorder=8)
    axes.annotate(
        f"{np.linalg.norm(oxygens[chosen]):.2f} nm",
        oxygens[chosen, :2],
        xytext=(oxygens[chosen, 0] * 1.05, oxygens[chosen, 1] + 0.10 * np.sign(oxygens[chosen, 1])),
        ha="center",
        va="center",
        size=SMALL,
        zorder=9,
    )


def _openness(where: np.ndarray) -> float:
    """Return the least distance in the picture between an oxygen and another, or the ion."""
    flat = np.vstack([where[:, :2], [[0.0, 0.0]]])
    gaps = np.linalg.norm(flat[:, None] - flat[None], axis=-1)
    return float(gaps[np.triu_indices(len(flat), 1)].min())


def figure_4b() -> None:
    """Draw the box at 1 mol/kg close up, and one ion of each kind with its first shell."""
    atoms, turn = bulk("b1"), view(24, 16)
    half = np.abs(atoms.box / 2 @ np.abs(turn.T))
    inch = 1.36
    window = (-half[0] - 0.25, half[0] + 0.25, -half[1] - 0.25, half[1] + 0.25)
    wide, tall = window[1] - window[0], window[3] - window[2]
    figure = canvas(tall * inch + 0.75)
    height = figure.get_size_inches()[1]
    dots, fine = inch * 192, 2
    middle = atoms.box / 2
    held = shells(atoms)
    whole, wires = Scene(window, dots * fine), Scene(window, dots * fine)
    put_ions(whole, (atoms.na - middle) @ turn.T, (atoms.cl - middle) @ turn.T)
    for each in (*held["Na"], *held["Cl"]):
        inside = ((each[:, 0] > 0) & (each[:, 0] < atoms.box)).all(-1)
        put_water(whole, (each[inside] - middle) @ turn.T)
    put_wires(wires, (atoms.water - middle) @ turn.T)
    fade = (half[2], -half[2], 0.72)
    solid = whole.picture(fade=fade, outline=0.6, hollows=0.3)
    thin = wires.picture(fade=fade, outline=0.0, hollows=0.0)
    before = wires.depth > np.where(np.isfinite(whole.depth), whole.depth, -np.inf)
    picture = over(thin, over(solid, thin, 1.0), np.where(before, 0.30, 0.0))
    axes = blank(figure, (0.0, 0.05, wide * inch, tall * inch))
    show(axes, shrink(picture, fine), window)
    draw_box(axes, atoms.box, turn, front=False)
    draw_box(axes, atoms.box, turn, front=True)
    scale_bar(axes, window[0] + 0.15, window[2] + 0.12, 0.5, "0.5 nm")
    panel(figure, 0.05, height - 0.25, "a", "The box at 1 mol/kg")
    ion_key(axes, loc="lower left", bbox_to_anchor=(0.30, 0.0), borderaxespad=0.1)
    left, side = wide * inch + 0.25, 10.0 - wide * inch - 0.35
    close = side / 1.04
    tall_each = 0.92 * close
    for row, (ion, title, words) in enumerate(
        (
            ("Na", "Na⁺ and its first shell", "The oxygens point to the cation."),
            ("Cl", "Cl⁻ and its first shell", "The hydrogens point to the anion."),
        )
    ):
        counts = np.array([len(w) for w in held[ion]])
        usual = int(np.bincount(counts).argmax())
        places = atoms.na if ion == "Na" else atoms.cl
        opposite = atoms.cl if ion == "Na" else atoms.na
        gap = places[:, None] - opposite[None]
        gap = np.linalg.norm(gap - np.round(gap / atoms.box) * atoms.box, axis=-1).min(1)
        pick = int(max(np.flatnonzero(counts == usual), key=lambda i: gap[i]))
        top = height - 0.25 - row * (height / 2)
        panel(figure, left, top, "bc"[row], title)
        write(figure, left, top - 0.22, words, size=SMALL, color=MUTED)
        box = blank(figure, (left, top - 0.32 - tall_each, side, tall_each))
        one_ion(box, ion, atoms, pick, close)
        write(
            figure,
            left,
            top - 0.42,
            f"{usual} waters within {FIRST_SHELL_NM[ion]:g} nm",
            size=SMALL,
            color=MUTED,
        )
        sys.stdout.write(
            f"{ion}: shells {np.bincount(counts)}, picked {pick}, nearest {gap[pick]:.2f}\n"
        )
    save(figure, "4-b", vector=False)
    write_atoms()


def figure_4c() -> None:
    """Draw the slit from its side, and the charged face of each variant."""
    atoms, turn = slit("W1"), view(0, 0)
    width, slab = SITES * PITCH_NM, 2 * LAYER_NM
    inch = 0.80
    window = (-0.1, width + 0.1, -slab - 0.25, SLIT_NM + slab + 0.25)
    wide, tall = window[1] - window[0], window[3] - window[2]
    face_side = 2.75
    figure = canvas(tall * inch + face_side + 1.75)
    height = figure.get_size_inches()[1]
    panel(
        figure,
        0.05,
        height - 0.25,
        "a",
        "The slit from the side, with 18 sites of −1 e on each face",
    )

    low = height - 0.45 - tall * inch
    axes = blank(figure, (0.0, low, wide * inch, tall * inch))
    fine, dots = 3, inch * 192
    # The scene is in the box's own x and z, seen along +y.
    water, ions, walls = (Scene(window, dots * fine) for _ in range(3))
    # The box is periodic: four columns to the right, no charged site stands on its edge.
    move = np.array([4 * PITCH_NM, 0.0, 0.0])
    atoms.na, atoms.cl = (np.mod(each + move, atoms.box) for each in (atoms.na, atoms.cl))
    moved = atoms.water + move
    atoms.water = moved - np.floor(moved[:, :1] / atoms.box) * atoms.box
    near = atoms.water[:, 0, 1] < 1.6
    put_water(water, atoms.water[near] @ turn.T, 1.1)
    put_ions(ions, atoms.na @ turn.T, atoms.cl @ turn.T)
    grid, chosen = charged("W1")
    for level, marked in ((-2, True), (-1, False), (0, True)):
        for shift in (0.0, SLIT_NM + slab):
            for at, on in zip(grid, chosen, strict=True):
                if at[1] > 3 * PITCH_NM:
                    continue
                along = (at[0] + move[0]) % width
                place = np.array([along, at[1], level * LAYER_NM + shift]) @ turn.T
                walls.sphere(place, 0.15, INK if on and marked else SOLID)
    back = water.picture(fade=(0, -1.6, 0.6), outline=0.3, hollows=0.3)
    back[..., :3] = 1 - 0.62 * (1 - back[..., :3])
    under = np.where(np.isfinite(ions.depth), -ions.depth, 0.0)
    veil = np.maximum(np.exp(-under / 3.0), 0.33)
    picture = over(ions.picture(outline=0.65, hollows=0.2), back, veil)
    picture = over(walls.picture(outline=0.5, hollows=0.2), picture)
    show(axes, shrink(picture, fine), window)
    for z in (-slab - LAYER_NM / 2 + 0.0, SLIT_NM + slab + LAYER_NM / 2):
        axes.axhline(z, color=EDGE, lw=0.7, ls=(0, (3, 2)))

    side = blank(figure, (wide * inch + 0.05, low, 10 - wide * inch - 0.1, tall * inch))
    side.set_xlim(0, (10 - wide * inch - 0.1) / inch)
    side.set_ylim(window[2], window[3])
    arrow = {
        "arrowstyle": "<|-|>",
        "mutation_scale": 9,
        "color": INK,
        "lw": 1.0,
        "shrinkA": 0,
        "shrinkB": 0,
    }
    side.add_patch(FancyArrowPatch((0.25, 0), (0.25, SLIT_NM), **arrow))
    side.text(
        0.5,
        SLIT_NM / 2,
        "4.33 nm between the two charged\nlayers, filled with 7,508 waters,\n68 Na⁺ and 20 Cl⁻",
        va="center",
        linespacing=1.4,
    )
    for y, words in (
        (0.0, "charged layer, the slit's lower face"),
        (SLIT_NM, "charged layer, the slit's upper face"),
    ):
        side.plot([0, 0.4], [y, y], color=INK, lw=1.0)
        side.text(0.5, y, words, va="center")
    side.text(
        0.5,
        -slab / 2 - 0.08,
        "one slab of three layers of sites",
        va="center",
        color=MUTED,
        size=SMALL,
    )
    side.text(
        0.5,
        SLIT_NM + slab / 2 + 0.08,
        "the same slab, repeated by the box's period",
        va="center",
        color=MUTED,
        size=SMALL,
    )
    ion_key(side, loc="upper left", bbox_to_anchor=(0.055, 0.34), borderaxespad=0.0)
    scale_bar(side, 0.5, 0.45, 1.0, "1 nm")

    panel(figure, 0.05, low - 0.35, "b", "A charged face seen from the slit, in the three variants")
    words = {
        "W1": ("18 sites of −1 e", "−0.050 C/m², 24 counter-ions per face"),
        "W2p": ("24 sites of −0.75 e", "−0.050 C/m², 24 counter-ions per face"),
        "W2": ("18 sites of −0.75 e", "−0.0375 C/m², 18 counter-ions per face"),
    }
    for column, (variant, (title, density)) in enumerate(words.items()):
        left = 0.05 + column * (face_side + 0.62)
        face = blank(figure, (left, low - 0.62 - face_side, face_side, face_side))
        face.set_xlim(0, width)
        face.set_ylim(0, width)
        face.set_aspect("equal")
        face.add_patch(Rectangle((0, 0), width, width, fc="#f6f7f9", ec=EDGE, lw=0.8))
        sites, on = charged(variant)
        across, along = WALLS[variant]["grid"]
        sites = np.mod(sites + np.array([SITES // across, SITES // along]) // 2 * PITCH_NM, width)
        charge = -float(WALLS[variant]["charge"])  # type: ignore[arg-type]
        for at in sites[~on]:
            face.add_patch(Circle(at, 0.10, fc=SOLID, ec="none"))
        for at in sites[on]:
            face.add_patch(
                Circle(at, 0.26, fc=INK if charge == 1.0 else SOLID_EDGE, ec=INK, lw=1.0, zorder=3)
            )
            face.plot(
                [at[0] - 0.13, at[0] + 0.13],
                [at[1]] * 2,
                color="white",
                lw=1.8,
                zorder=4,
                solid_capstyle="butt",
            )
        write(figure, left, low - 0.62 - face_side - 0.27, title, weight="semibold")
        write(figure, left, low - 0.62 - face_side - 0.49, density, size=SMALL, color=MUTED)
        if column == 0:
            rule = blank(figure, (left, low - 0.60, face_side, 0.16))
            rule.set_xlim(0, 1)
            rule.set_ylim(0, 1)
            rule.add_patch(FancyArrowPatch((0, 0.4), (1, 0.4), **{**arrow, "arrowstyle": "<|-|>"}))
            rule.text(
                0.5,
                0.4,
                "7.60 nm",
                ha="center",
                va="center",
                size=SMALL,
                bbox={"fc": "white", "ec": "none", "pad": 2},
            )
    save(figure, "4-c", vector=False)


def write_atoms() -> None:
    """Write the box at 1 mol/kg for the page's turning view: each site to a thousandth of a nm."""
    atoms = bulk("b1")
    table = {
        "source": f"{SPIKE}/results/equil/equil-M-b1.npz at {COMMIT}",
        "edge_nm": round(float(atoms.box[0]), 4),
        "water": np.round(atoms.water[:, :3].reshape(-1), 3).tolist(),
        "na": np.round(atoms.na.reshape(-1), 3).tolist(),
        "cl": np.round(atoms.cl.reshape(-1), 3).tolist(),
    }
    path = PAPER / "page" / "data" / "box-b1.json"
    path.write_text(json.dumps(table, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    begin()
    for wanted in sys.argv[1:] or ("4-a", "4-b", "4-c"):
        {"4-a": figure_4a, "4-b": figure_4b, "4-c": figure_4c}[wanted]()
