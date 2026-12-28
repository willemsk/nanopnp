"""The README's figure: a pore's maps beside its current-voltage curve, over the solved voltages.

It writes its own SVG, because Matplotlib writes no animated one. It rests at each solved state and
moves to the next one: the next state's maps fade in over the present ones, which stay opaque
beneath them, and the marker goes along the curve's line. A state's numbers stand at full strength
only while it rests, and fade out and in between, so that none is read over another state's maps.

The colours, scales and arrows are those of ``docs/javascripts/explainers/maps.mjs``. What comes
from the maps stands in groups that name their file, whose name is a digest of its bytes. Where the
maps are not at hand, as in CI, those groups are taken from the committed figure, provided that it
was drawn in the same colours, ranges and arrows.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from functools import cache, partial
from itertools import pairwise
from pathlib import Path

import numpy as np
from contourpy import contour_generator
from explainer_pages import digits, number, picoamperes
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

from _figures import common
from _figures.explainers import ROUND, divisions, multiples
from nanopnp.plot.style import Palette
from nanopnp.validation.explainer_index import Index, Quantity, StateRecord, load_index, map_of

DOCS = common.HERE.parents[1]
STUDY = "voltage-and-salt"
SALT_M = 0.15
MAPS = DOCS / "_generated" / "explainers" / "maps"
STYLES = DOCS / "javascripts" / "explainers" / "explainers.css"

REST = 1.0
"""Seconds at a solved state."""
MOVE = 0.6
"""Seconds from one solved state to the next."""
END = 2.0
"""Seconds at the first and the last state. The sweep turns there, so each half of it holds half."""
FINE = 4
"""Pixels of a picture for each step of the maps' grid."""
ARROWS_NM = 1.5
"""Wider apart than on the pages, whose maps are twice as large."""
SLOW = 0.0035
"""The share of the greatest speed under which no arrow is drawn, as on the pages."""
_WATER = ("paper", "water", "water-deep")
_HALF_GAP = 8.0
_EDGE = 4.0
"""The least room between a text and either side of the drawing, in pixels."""
_CRISP = 'fill="none" shape-rendering="crispEdges" vector-effect="non-scaling-stroke"'
"""How the axes are stroked, as on the pages: one pixel wide, also where the page scales them."""
_DIVIDED = 6.0
"""The least room between the ticks of a division of the current's axis, in pixels."""
_GROUP = re.compile(r'<g data-maps="([^"]+)">(.*?)</g>', re.DOTALL)
_LOOK = re.compile(r'<svg [^>]*data-look="([^"]+)"')


@dataclass(frozen=True)
class _Layout:
    """Where the parts stand, in the pixels at which the figure is shown."""

    width: float
    height: float
    maps: tuple[float, float]
    unit: float
    gap: float
    curve: tuple[float, float, float, float]
    voltage: tuple[float, float]
    current: tuple[float, float]
    note: tuple[float, float]
    big: float
    text: float
    small: float
    bulk: bool


WIDE = _Layout(
    width=840,
    height=362,
    maps=(298, 28),
    unit=14.0,
    gap=15,
    curve=(62, 104, 240, 281),
    voltage=(4, 14),
    current=(124, 14),
    note=(4, 340),
    big=22,
    text=13,
    small=12,
    bulk=True,
)
NARROW = _Layout(
    width=358,
    height=532,
    maps=(44, 90),
    unit=8.2,
    gap=7,
    curve=(60, 346, 343, 440),
    voltage=(4, 12),
    current=(124, 12),
    note=(4, 510),
    big=22,
    text=12,
    small=11.5,
    bulk=False,
)


def written() -> dict[str, Callable[[Palette, str], str]]:
    """Return the drawings: animated and still, each for a wide page and for a phone."""
    return {
        f"voltage-sweep{still}{narrow}": partial(_drawn, layout=layout, moving=not still)
        for still in ("", "-still")
        for narrow, layout in (("", WIDE), ("-narrow", NARROW))
    }


def swept(index: Index) -> list[tuple[float, float, StateRecord]]:
    """Return the voltage in mV, the current in pA and the record of each solved state."""
    found = []
    for at, point in enumerate(index.points):
        if point.at["electrolyte.concentration_M"] != SALT_M:
            continue
        state = index.full(at)
        current = picoamperes(state)
        if current is not None and state.map is not None:
            voltage = float(str(point.at["boundary_conditions.bias_V"]))
            found.append((float(digits(voltage, 3)), current, state))
    if len(found) < 2:
        raise SystemExit(f"{STUDY} has no sweep at {SALT_M} M for the README's figure to show.")
    return found


def _drawn(palette: Palette, held: str, *, layout: _Layout, moving: bool) -> str:
    index = load_index(DOCS / "explainers" / f"{STUDY}.json")
    return drawn(index, palette, held, layout=layout, moving=moving, folder=MAPS)


def drawn(
    index: Index, palette: Palette, held: str, *, layout: _Layout, moving: bool, folder: Path
) -> str:
    """Return the figure as an SVG.

    Parameters
    ----------
    held
        The committed figure, for the pictures where ``folder`` does not have the maps.
    """
    states = swept(index)
    pen = _Pen(layout)
    colours = _colours(palette.name)
    look = _look(index, colours)
    was = _LOOK.search(held)
    # Pictures in other colours than the bars beside them could not be read against those.
    same = was is not None and was[1] == look
    source = _Maps(index, colours, folder, dict(_GROUP.findall(held)) if same else {})
    shown = states if moving else states[:1]
    plot = _Plot(states, layout)
    motion = _Motion(len(shown))
    outline = source.outline(shown[0][2])
    fixed = [
        _curve(plot, palette, colours, layout, pen, motion),
        _frame(index, palette, colours, layout, pen),
    ]
    # Each state's maps lie on those of the states before it, and fade in over them on the way here.
    maps = [
        f"<g{motion.faded(f'm{at}', [other >= at for other in range(len(shown))])} "
        f'data-state="{state.id}">{source.pictures(state, layout)}</g>'
        for at, (_, _, state) in enumerate(shown)
    ]
    # Its numbers fade out on the way from a state, and the next one's in on the way to it.
    readings = [
        f"<g{motion.faded(f'r{at}', [other == at for other in range(len(shown))], halves=True)} "
        f'data-read="{state.id}">'
        f"{_readings(plot, voltage, current, palette, layout, pen)}</g>"
        for at, (voltage, current, state) in enumerate(shown)
    ]
    marker = _marker(plot, shown, colours, layout, motion)
    over = _over(index, palette, layout)
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {layout.width:g} '
            f'{layout.height:g}" width="{layout.width:g}" height="{layout.height:g}" role="img" '
            f'data-look="{look}">',
            f"<title>{_title(states)}</title>",
            *([motion.style()] if moving else []),
            f'<defs>{pen.glyphs()}<g id="outline">{outline}</g></defs>',
            *fixed,
            *maps,
            over,
            *readings,
            marker,
            "</svg>\n",
        ]
    )


def _title(states: Sequence[tuple[float, float, StateRecord]]) -> str:
    low, high = (digits(each[0]).replace("-", "\N{MINUS SIGN}") for each in (states[0], states[-1]))
    return (
        "The ions, the potential and the flow of the water in a ClyA pore, with the current, from "
        f"{low} to {high} mV. Illustration, not a prediction."
    )


class _Motion:
    """The animation of the figure, which rests at each state and moves to the next and back."""

    def __init__(self, count: int) -> None:
        self.rests: list[tuple[float, float]] = []
        start = 0.0
        for at in range(count):
            long = END / 2 if at in (0, count - 1) else REST
            self.rests.append((start, start + long))
            start += long + MOVE
        self.total = self.rests[-1][1]
        self._rules: dict[str, str] = {}

    def _frames(self, frames: Iterable[tuple[float, str]]) -> str:
        return "".join(f"{100 * at / self.total:.4f}".rstrip("0").rstrip(".") + f"%{{{each}}}"
                       for at, each in frames)  # fmt: skip

    def _add(self, name: str, base: str, frames: Iterable[tuple[float, str]]) -> str:
        self._rules[name] = (
            f".{name}{{{base}animation-name:{name}}}@keyframes {name}{{{self._frames(frames)}}}"
        )
        return f' class="s {name}"'

    def faded(self, name: str, shown: Sequence[bool], *, halves: bool = False) -> str:
        """Return the class of a part that is shown at the states where ``shown`` holds.

        Parameters
        ----------
        halves
            Whether the part goes in the first half of a move and comes in the second, so that it
            never stands beside what takes its place; it fades over the whole move otherwise.
        """
        if len(self.rests) == 1 or all(shown):
            return ""
        frames: list[tuple[float, str]] = []
        for at, (start, end) in enumerate(self.rests):
            frames += [(start, f"opacity:{int(shown[at])}"), (end, f"opacity:{int(shown[at])}")]
            if halves and at + 1 < len(shown):
                frames.append((end + MOVE / 2, f"opacity:{int(shown[at] and shown[at + 1])}"))
        return self._add(name, f"opacity:{int(shown[0])};", frames)

    def moved(self, name: str, places: Sequence[tuple[float, float]]) -> str:
        """Return the class and the place of a part that goes from one state's place to the next's.

        The place as an attribute is the first state's, which holds where nothing moves.
        """
        first = f' transform="translate({places[0][0]:g} {places[0][1]:g})"'
        if len(places) == 1:
            return first
        frames = [
            (when, f"transform:translate({x:g}px,{y:g}px)")
            for rest, (x, y) in zip(self.rests, places, strict=True)
            for when in rest
        ]
        return self._add(name, "", frames) + first

    def style(self) -> str:
        """Return the style sheet of the parts that were asked for."""
        return (
            f"<style>.s{{animation:{self.total:g}s ease-in-out infinite alternate}}"
            f"{''.join(self._rules.values())}"
            # What a reader sees who asks for no motion, or whose program plays none.
            "@media (prefers-reduced-motion:reduce){.s{animation:none}}</style>"
        )


class _Plot:
    """The places of voltages and currents on the curve, and the values that its axes name."""

    def __init__(self, states: Sequence[tuple[float, float, StateRecord]], layout: _Layout) -> None:
        self.states = states
        self.left, self.top, self.right, self.bottom = layout.curve
        self.volts = [each[0] for each in states]
        known = [each[1] for each in states]
        self.low, self.high, self.amps, self.parts = _opened(
            min(0.0, *known), max(0.0, *known), self.bottom - self.top, 24
        )
        self.floor, self.side = _on_grid(self.bottom + 6), _on_grid(self.left - 8)

    def x(self, value: float) -> float:
        first, last = self.volts[0], self.volts[-1]
        return self.left + (value - first) / (last - first) * (self.right - self.left)

    def y(self, value: float) -> float:
        return self.top + (self.high - value) / (self.high - self.low) * (self.bottom - self.top)


@cache
def _font(weight: str) -> TTFont:
    return TTFont(common.HERE / "fonts" / f"Inter-{weight}.otf")


class _Pen:
    """Set text as outlines of the repository's own fonts, so that it needs none of the reader's."""

    def __init__(self, layout: _Layout) -> None:
        self._layout = layout
        self._used: dict[str, str] = {}

    def _glyph(self, letter: str, weight: str) -> tuple[str, float]:
        font = _font(weight)
        name = font.getBestCmap()[ord(letter)]
        key = f"glyph-{weight[0].lower()}{ord(letter):x}"
        if key not in self._used:
            pen = SVGPathPen(font.getGlyphSet(), ntos=lambda each: f"{each:.0f}")
            font.getGlyphSet()[name].draw(pen)
            self._used[key] = pen.getCommands()
        return key, font["hmtx"][name][0]

    def glyphs(self) -> str:
        return "".join(f'<path id="{key}" d="{path}"/>' for key, path in self._used.items())

    def text(
        self,
        at: tuple[float, float],
        runs: Sequence[tuple[str, str, str]],
        size: float,
        *,
        anchor: float = 0.0,
    ) -> str:
        """Return runs of text, each with its weight and colour, ``anchor`` of their width left.

        Raises
        ------
        ValueError
            If the text runs into the drawing's edge, where it would be or look cut off.
        """
        scale = size / _font("Regular")["head"].unitsPerEm
        parts, along = [], 0.0
        for text, weight, colour in runs:
            letters = []
            for letter in text:
                key, wide = self._glyph(letter, weight)
                if not letter.isspace():
                    letters.append(f'<use href="#{key}" x="{along:g}"/>')
                along += wide
            parts.append(f'<g fill="{colour}">{"".join(letters)}</g>')
        left = at[0] - anchor * along * scale
        right, top, foot = left + along * scale, at[1] - 0.75 * size, at[1] + 0.2 * size
        side = self._layout.width - _EDGE
        if left < _EDGE or right > side or top < 0 or foot > self._layout.height:
            said = "".join(text for text, _, _ in runs)
            raise ValueError(
                f"{said!r} runs into the drawing's edge, from {left:.1f} to {right:.1f}."
            )
        return (
            f'<g transform="translate({left:.2f} {at[1]:.2f}) scale({scale:.6f} -{scale:.6f})">'
            f"{''.join(parts)}</g>"
        )


def _colours(theme: str) -> dict[str, str]:
    """Return the maps' colours of a theme, from the pages' own style sheet."""
    scheme = {"light": "default", "dark": "slate"}[theme]
    text = STYLES.read_text(encoding="utf-8")
    block = re.search(rf'\[data-md-color-scheme="{scheme}"\] \{{(.*?)\}}', text, re.DOTALL)
    assert block is not None  # the style sheet begins with both
    return dict(re.findall(r"--np-x-([\w-]+): (#\w+);", block[1]))


def _ramp(quantity: Quantity) -> tuple[str, ...]:
    if quantity.over_bulk:
        own = "anion" if "-" in quantity.name else "cation"
        return ("less-deep", "less", "paper", own, f"{own}-deep")
    return ("anion-deep", "anion", "paper", "cation", "cation-deep")


def _turned(factor: np.ndarray, limits: tuple[float, float]) -> np.ndarray:
    """Place a concentration over the bulk's on a bar whose colours turn at the bulk's."""
    held = np.log(factor)
    low, high = -math.log(limits[0]) or 1.0, math.log(limits[1]) or 1.0
    return np.asarray(0.5 + 0.5 * held / np.where(held < 0, low, high))


def _even(limits: tuple[float, float]) -> float:
    return max(-limits[0], limits[1])


def _look(index: Index, colours: dict[str, str]) -> str:
    """Return a digest of what the pictures and arrows are drawn with besides the maps' bytes."""
    ramps = {each.name: [colours[one] for one in _ramp(each)] for each in index.quantities}
    limits = {each.name: each.limits for each in index.quantities}
    water = [colours[each] for each in _WATER]
    held = [ramps, limits, water, colours["solid"], FINE, ARROWS_NM, SLOW]
    return hashlib.sha256(json.dumps(held).encode()).hexdigest()[:16]


class _Maps:
    """The parts of the figure that come from the maps, drawn or taken from the committed one."""

    def __init__(
        self, index: Index, colours: dict[str, str], folder: Path, held: dict[str, str]
    ) -> None:
        self.index = index
        self.colours = colours
        self.folder = folder
        self.held = held

    def _tagged(self, state: StateRecord, what: str, draw: Callable[[], str]) -> str:
        assert state.map is not None  # `swept` leaves such a state out
        file, place = state.map
        name = self.index.files[file].name
        key = f"{name.partition('.')[0]}:{place}:{what}"
        if (self.folder / name).is_file():
            body = draw()
        elif key in self.held:
            body = self.held[key]
        else:
            raise SystemExit(
                f"The maps of the state {state.id} are not here, and the committed figure does not "
                "hold them as they are to be drawn. "
                "Run uv run docs/scripts/explainers.py fetch, then uv run docs/scripts/figures.py."
            )
        return f'<g data-maps="{key}">{body}</g>'

    def _map(self, state: StateRecord, quantity: Quantity) -> np.ndarray:
        return map_of(self.index, state, quantity.name, self.folder)

    def _water(self, state: StateRecord) -> np.ndarray:
        """Return how much of the water stands about each point, as ``wet`` in ``maps.mjs``."""
        some = np.zeros((self.index.grid.z_nm[1], self.index.grid.r_nm[1]), dtype=bool)
        for quantity in self.index.quantities:
            values = self._map(state, quantity)
            if np.isnan(values).any():
                some |= ~np.isnan(values)
        # The axis mirrors the grid, and its other edges go on as they are.
        around = np.pad(some.astype(float), ((1, 1), (0, 1)), mode="edge")
        around = np.concatenate([around[:, 1:2], around], axis=1)
        smooth = around[:-2] + 2 * around[1:-1] + around[2:]
        return np.asarray((smooth[:, :-2] + 2 * smooth[:, 1:-1] + smooth[:, 2:]) / 16)

    def outline(self, state: StateRecord) -> str:
        """Return the edge of the water on both halves, in hundredths of a nm from the axis."""

        def draw() -> str:
            step = self.index.grid.step_nm * 100
            rows = self.index.grid.z_nm[1]
            path = ""
            for line in contour_generator(z=self._water(state)).lines(0.5):
                points = [(r * step, (rows - 1 - z) * step) for r, z in np.asarray(line)]
                for side in (1, -1):
                    path += "M" + "L".join(f"{side * r:.0f} {z:.0f}" for r, z in points)
            return f'<path d="{path}"/>'

        return self._tagged(state, "outline", draw)

    def pictures(self, state: StateRecord, layout: _Layout) -> str:
        """Return the maps of a state, each in its place."""
        ions = [each for each in self.index.quantities if each.over_bulk]
        fields = {each.field: each for each in self.index.quantities if not each.over_bulk}
        parts = {
            "ions": lambda: self._picture(
                state,
                [self._share(state, each) for each in ions],
                [_ramp(each) for each in ions],
            ),
            "potential": lambda: self._picture(
                state, [self._share(state, fields["potential"])], [_ramp(fields["potential"])]
            ),
            "velocity": lambda: self._velocity(state),
        }
        return "".join(
            f'<g transform="{_place(layout, at)}">{self._tagged(state, name, draw)}</g>'
            for at, (name, draw) in enumerate(parts.items())
        )

    def _share(self, state: StateRecord, quantity: Quantity) -> np.ndarray:
        """Return where each value stands along its bar, 0 to 1."""
        values = self._map(state, quantity)
        if quantity.over_bulk:
            bulk = self.index.points[state.point].bulk_M[quantity.name]
            return _turned(values / bulk, quantity.limits)
        most = _even(quantity.limits)
        return np.asarray((values + most) / (2 * most))

    def _flow(self, state: StateRecord) -> tuple[np.ndarray, np.ndarray, float]:
        radial, axial = (each for each in self.index.quantities if each.field == "velocity")
        return self._map(state, radial), self._map(state, axial), axial.limits[1]

    def _velocity(self, state: StateRecord) -> str:
        radial, axial, most = self._flow(state)
        speed = np.sqrt(np.hypot(radial, axial) / most)
        path = "".join(_arrow(*each) for each in arrows(radial, axial, most, self.index))
        # The class gives the arrows the width of their line, which the layout sets.
        return self._picture(state, [speed], [_WATER]) + f'<path class="a" d="{path}"/>'

    def _picture(
        self, state: StateRecord, halves: Sequence[np.ndarray], ramps: Sequence[Sequence[str]]
    ) -> str:
        water = self._water(state)
        left, right = (
            self._half(values, ramp, water if np.isnan(values).any() else None)
            for values, ramp in ((halves[0], ramps[0]), (halves[-1], ramps[-1]))
        )
        image = np.concatenate([left[:, ::-1], right], axis=1)
        held = io.BytesIO()
        Image.fromarray(image).save(held, "WEBP", quality=90, method=6)
        code = base64.b64encode(held.getvalue()).decode()
        rows, columns = halves[0].shape
        wide, high = (round((each - 1) * self.index.grid.step_nm * 100) for each in (columns, rows))
        return (
            f'<image x="{-wide}" width="{2 * wide}" height="{high}" '
            f'href="data:image/webp;base64,{code}"/>'
        )

    def _half(self, share: np.ndarray, ramp: Sequence[str], water: np.ndarray | None) -> np.ndarray:
        """Return the pixels to the right of the axis, each from the points about it with a value.

        ``picture`` in ``maps.mjs`` draws the pages' maps in the same way.
        """
        rows, columns = share.shape
        z = (np.arange((rows - 1) * FINE)[::-1] + 0.5) / FINE
        r = (np.arange((columns - 1) * FINE) + 0.5) / FINE
        row, column = z.astype(int)[:, None], r.astype(int)[None, :]
        dz, dr = z[:, None] - row, r[None, :] - column
        total, weight, wetted = (np.zeros((len(z), len(r))) for _ in range(3))
        for up in (0, 1):
            for out in (0, 1):
                own = (dz if up else 1 - dz) * (dr if out else 1 - dr)
                found = share[row + up, column + out]
                known = ~np.isnan(found)
                total += np.where(known, own * np.where(known, found, 0.0), 0.0)
                weight += own * known
                wetted += own * (1.0 if water is None else water[row + up, column + out])
        inside = (weight > 0) & (wetted >= 0.5)
        place = np.clip(total / np.where(weight > 0, weight, 1.0), 0.0, 1.0)
        table = LinearSegmentedColormap.from_list("", [self.colours[each] for each in ramp])
        solid = np.array([int(self.colours["solid"][at : at + 2], 16) for at in (1, 3, 5)])
        pixels = np.where(inside[..., None], np.rint(table(place)[..., :3] * 255), solid)
        return np.asarray(pixels, dtype=np.uint8)


def arrows(
    radial: np.ndarray, axial: np.ndarray, most: float, index: Index
) -> Iterable[tuple[float, float, float, float]]:
    """Yield the middle and the length of each arrow of the flow, in nm, ``z`` from the top."""
    step = index.grid.step_nm
    every = max(1, round(ARROWS_NM / step))
    rows, columns = axial.shape
    for row in range(every // 2, rows, every):
        for column in range(every // 2, columns, every):
            across, up = float(radial[row, column]), float(axial[row, column])
            speed = math.hypot(across, up)
            if not speed > SLOW * most:
                continue
            long = (math.sqrt(min(speed / most, 1.0)) * 0.7 + 0.3) * ARROWS_NM * 0.9
            for side in (1, -1):
                yield (
                    side * column * step,
                    (rows - 1 - row) * step,
                    side * across / speed * long,
                    -up / speed * long,
                )


def _arrow(x: float, y: float, dx: float, dy: float) -> str:
    """Return an arrow about its middle, in hundredths of a nm."""
    long = math.hypot(dx, dy)
    ux, uy = dx / long * 0.3, dy / long * 0.3
    tip = (x + dx / 2, y + dy / 2)
    points = [
        (x - dx / 2, y - dy / 2),
        tip,
        (tip[0] - ux - uy * 0.7, tip[1] - uy + ux * 0.7),
        tip,
        (tip[0] - ux + uy * 0.7, tip[1] - uy - ux * 0.7),
    ]
    tail, *head = (f"{px * 100:.0f} {py * 100:.0f}" for px, py in points)
    return f"M{tail}L{head[0]}M{'L'.join(head[1:])}"


def _place(layout: _Layout, at: int) -> str:
    """Return the transform that puts a map's hundredths of a nm in its place."""
    left, top = layout.maps
    middle = left + at * (12 * layout.unit + layout.gap) + 6 * layout.unit
    return f"translate({middle:g} {top:g}) scale({layout.unit / 100:g})"


def _over(index: Index, palette: Palette, layout: _Layout) -> str:
    """Return what lies on the maps of every state: the pore's edge and the axis."""
    high = round((index.grid.z_nm[1] - 1) * index.grid.step_nm * 100)
    line = 100 / layout.unit
    parts = [
        f'<g transform="{_place(layout, at)}"><use href="#outline" stroke-width="{line:.1f}"/>'
        f'<path d="M0 0V{high}" stroke-width="{0.8 * line:.1f}" '
        f'stroke-dasharray="{6 * line:.0f} {3 * line:.0f} {1.5 * line:.0f} {3 * line:.0f}" '
        'opacity="0.4"/></g>'
        for at in range(3)
    ]
    # The arrows stand in the states' groups, and take their line from here.
    style = (
        f"<style>.a{{fill:none;stroke:{palette.ink};stroke-width:{line:.1f};"
        "stroke-linecap:round;stroke-linejoin:round}</style>"
    )
    return f'{style}<g fill="none" stroke="{palette.ink}">{"".join(parts)}</g>'


def _width(text: str, size: float) -> float:
    return sum((0.3 if each in ". ," else 0.64) * size for each in text)


def _clear(labels: Sequence[tuple[float, str]], size: float, room: float) -> bool:
    """Whether labels leave each other room and stay by their bar, as on the pages."""
    halves = [(at, _width(text, size) / 2) for at, text in sorted(labels)]
    return all(at - half > -_HALF_GAP and at + half < room + _HALF_GAP for at, half in halves) and (
        all(b - a >= one + two + 6 for (a, one), (b, two) in pairwise(halves))
    )


def _on_grid(at: float) -> float:
    """Return the middle of the pixel at ``at``, where a line one pixel wide is sharp."""
    return math.floor(round(at, 6)) + 0.5


def _signed(value: float) -> str:
    return digits(value).replace("-", "\N{MINUS SIGN}")


def _regular(low: float, high: float, fits: Callable[[list[float]], bool]) -> list[float]:
    """Return the round values from ``low`` to ``high`` at the least step that ``fits``."""
    for step in _steps(high - low):
        values = multiples(low, high, step)
        if len(values) > 1 and fits(values):
            return values
    return [low, high]


def _steps(span: float) -> list[float]:
    """Return the round steps that an axis over ``span`` may take, the finest first."""
    least = math.floor(math.log10(span)) - 2
    return [each * 10.0 ** (least + power) for power in range(4) for each in ROUND]


def _opened(
    low: float, high: float, length: float, apart: float
) -> tuple[float, float, list[float], list[float]]:
    """Return the ends of an axis whose range is the figure's to choose, its round values and parts.

    The round values stand at least ``apart`` pixels from each other over ``length``, and the ends
    at those multiples of a round division of their step that leave the least room empty. ``opened``
    in ``axes.mjs`` places the axes of the pages in the same way.
    """
    for step in _steps(high - low):
        for part in [*divisions(step), step]:
            start = float(f"{math.floor(low / part + 1e-9) * part:.12g}") + 0.0
            end = float(f"{math.ceil(high / part - 1e-9) * part:.12g}") + 0.0
            per = length / (end - start)
            if part * per < _DIVIDED:
                continue
            values = multiples(start, end, step)
            if len(values) > 1 and step * per >= apart:
                return start, end, values, multiples(start, end, part)
            break
    return low, high, [low, high], []


_Tick = tuple[float, str]


def _round(value: float) -> bool:
    # Zero, or one of the values that a step is made of times a power of ten, of either sign.
    size = float(f"{abs(value):.12g}")
    if size == 0:
        return True
    mantissa = size / 10.0 ** math.floor(math.log10(size))
    return any(math.isclose(mantissa, each, rel_tol=1e-9) for each in ROUND)


def _capped(
    ticks: Sequence[_Tick], ends: tuple[float, float], room: float, size: float
) -> list[tuple[float, str, float]]:
    """Return a bar's ticks with one at each end: its place, label and the label's anchor.

    A round value stands about its end's tick or, failing that, runs from it towards the middle. Any
    other, and one that has room in neither way, is left out.
    """
    found = [(at, text, 0.5) for at, text in ticks]
    labels = [(at * room, text) for at, text in ticks if text]
    for place, value in enumerate(ends):
        if any(abs(at - place) * room < 0.5 for at, _ in ticks):
            continue
        text = _signed(float(f"{value:.3g}"))
        half = _width(text, size) / 2
        stands = (
            (place * room, 0.5),
            (half if place == 0 else room - half, float(place)),
        )
        for middle, anchor in stands if _round(value) else ():
            if _clear([*labels, (middle, text)], size, room):
                labels.append((middle, text))
                found.append((float(place), text, anchor))
                break
        else:
            found.append((float(place), "", 0.5))
    return found


def _ticks_of(quantity: Quantity, bulk: float, room: float, size: float) -> list[_Tick]:
    """Return the ticks of an ion's bar or a potential's: their place, 0 to 1, and their label."""
    if quantity.over_bulk:

        def place(value: float) -> float:
            return float(_turned(np.array(value / bulk), quantity.limits))

        named: list[_Tick] = []
        ticks: list[_Tick] = []
        # From the top down, where an ion gathers.
        for power in range(3, -10, -1):
            at = place(10.0**power)
            if not 0 <= at <= 1:
                continue
            label = (at * room, digits(float(f"1e{power}")))
            clear = _clear([*named, label], size, room)
            named += [label] if clear else []
            ticks.append((at, label[1] if clear else ""))
        return ticks[::-1]
    most = _even(quantity.limits)

    def along(value: float) -> float:
        return (value + most) / (2 * most)

    def labelled(found: list[float]) -> list[_Tick]:
        # Every other tick has its value, so that they stand as close as on the pages.
        step = found[1] - found[0]
        return [
            (along(each), _signed(each) if round(each / step) % 2 == 0 else "") for each in found
        ]

    def fits(found: list[float]) -> bool:
        return _clear([(at * room, text) for at, text in labelled(found) if text], size, room)

    return labelled(_regular(-most, most, fits))


def _speeds(most: float, room: float, size: float) -> list[_Tick]:
    """Return the ticks of the speed's bar, whose colour grows as the root of the speed."""

    def tick(value: float) -> _Tick:
        return math.sqrt(value / most), _signed(value)

    def fits(values: list[float]) -> bool:
        return _clear([(tick(each)[0] * room, tick(each)[1]) for each in values], size, room)

    values = _regular(0.0, most, fits)
    # One round value more in the lower half, where the regular ticks leave none.
    quarter = values[1] / 4
    power = 10.0 ** math.floor(math.log10(quarter))
    low = max(each * power for each in ROUND if each * power <= quarter)
    more = tick(low)
    return [*map(tick, values), more if fits([*values, low]) else (more[0], "")]


def _apart(layout: _Layout) -> float:
    """Return the least room between two heights on the maps' scale, in pixels."""
    return 26 if layout.bulk else 30


def _heights(index: Index, palette: Palette, layout: _Layout, pen: _Pen) -> tuple[str, list[str]]:
    """Return the lines and the lettering of the maps' scale of heights, with the sides' names."""
    left, top = layout.maps
    grid = index.grid
    low = grid.z_nm[0]
    high = low + (grid.z_nm[1] - 1) * grid.step_nm
    bottom = top + (high - low) * layout.unit
    muted, size = palette.muted, layout.small
    parts: list[str] = []

    def y(z: float) -> float:
        return top + (high - z) * layout.unit

    spine = _on_grid(left - 7)
    lines = f"M{spine:g} {_on_grid(bottom) + 0.5:g}V{_on_grid(top) - 0.5:g}"
    heights = _regular(low, high, lambda found: y(found[0]) - y(found[1]) >= _apart(layout))
    named = list(heights)
    for z in (low, high):
        if z in heights:
            continue
        lines += f"M{spine - 4.5:g} {_on_grid(y(z)):g}h4"
        if all(abs(y(z) - y(other)) >= size + 2 for other in named):
            named = sorted([*named, z])
    for z in named:
        parts.append(
            pen.text((spine - 6, y(z) + 4), [(_signed(z), "Regular", muted)], size, anchor=1)
        )
    for z in heights:
        lines += f"M{spine - 4.5:g} {_on_grid(y(z)):g}h4"
    parts.append(
        pen.text(
            (spine + 1, top - 12), [("z", "Italic", muted), (", nm", "Regular", muted)], size,
            anchor=1,
        )
    )  # fmt: skip
    # Each side's name stands in the outermost gap of the scale's labels that holds it.
    for name, order in (("cis", named[::-1]), ("trans", named)):
        first, second = next(
            (one, two) for one, two in pairwise(order) if abs(y(one) - y(two)) >= 2.2 * size
        )
        parts.append(
            pen.text(
                (spine - 6, y((first + second) / 2) + 4), [(name, "Regular", muted)], size, anchor=1
            )
        )
    return lines, parts


def _radii(index: Index, palette: Palette, layout: _Layout, pen: _Pen) -> tuple[str, list[str]]:
    """Return the lines and the lettering of the distances from the pore's axis under the maps."""
    left, top = layout.maps
    grid = index.grid
    bottom = top + (grid.z_nm[1] - 1) * grid.step_nm * layout.unit
    wide = 12 * layout.unit
    muted, size = palette.muted, layout.small
    lines, parts = "", []
    reach = float(f"{(grid.r_nm[1] - 1) * grid.step_nm:.12g}")
    ry = _on_grid(bottom + 7)
    below = ry + 4 + size
    # Its labels are one digit each, and stand closer than the heights' do on a phone.
    close = _apart(layout) if layout.bulk else 16
    radii = _regular(-reach, reach, lambda found: (found[1] - found[0]) * layout.unit >= close)
    across = sorted({-reach, *radii, reach})
    # Between maps that stand close, a value at an end runs inwards from its tick.
    inward = layout.gap < 14
    for at in range(3):
        middle = left + at * (wide + layout.gap) + wide / 2

        def x(r: float, middle: float = middle) -> float:
            return middle + r * layout.unit

        lines += f"M{_on_grid(x(-reach)) - 0.5:g} {ry:g}H{_on_grid(x(reach)) + 0.5:g}"
        taken: list[tuple[float, float]] = []
        # The regular values first, so that an end's one gives way to them.
        for r in sorted(across, key=lambda each: each not in radii):
            lines += f"M{_on_grid(x(r)):g} {ry + 0.5:g}v4"
            text = _signed(abs(r))
            anchor = (0.0 if r < 0 else 1.0) if inward and abs(r) == reach else 0.5
            long = _width(text, size)
            place = x(r) + (0.5 - anchor) * long
            if r not in radii and any(
                abs(place - other) < (long + length) / 2 + 4 for other, length in taken
            ):
                continue
            taken.append((place, long))
            parts.append(pen.text((x(r), below), [(text, "Regular", muted)], size, anchor=anchor))
    parts.append(
        pen.text(
            (left - 6, below), [("r", "Italic", muted), (", nm", "Regular", muted)], size, anchor=1
        )
    )
    return lines, parts


def _frame(
    index: Index, palette: Palette, colours: dict[str, str], layout: _Layout, pen: _Pen
) -> str:
    """Return what stands about the maps in every state: titles, heights and colour bars."""
    left, top = layout.maps
    grid = index.grid
    low = grid.z_nm[0]
    high = low + (grid.z_nm[1] - 1) * grid.step_nm
    bottom = top + (high - low) * layout.unit
    wide = 12 * layout.unit
    edge, muted, size = colours["edge"], palette.muted, layout.small
    lines, parts = "", []

    for more, said in (_heights(index, palette, layout, pen), _radii(index, palette, layout, pen)):
        lines += more
        parts += said

    ions = [each for each in index.quantities if each.over_bulk]
    fields = {each.field: each for each in index.quantities if not each.over_bulk}
    title = top - 11
    bars: list[tuple[float, float, Sequence[str], list[tuple[float, str, float]], str]] = []
    between = 14.0 if layout.bulk else 12.0
    inset = 4.0
    for at, ion in enumerate(ions):
        room = (wide - between) / 2 - inset
        start = left + inset + at * (room + between)
        species = ion.name.removeprefix("c_").removesuffix("_mol_m3")
        name = species.replace("+", "\N{SUPERSCRIPT PLUS SIGN}").replace(
            "-", "\N{SUPERSCRIPT MINUS}"
        )
        colour = palette.anion if "-" in species else palette.cation
        bulk = index.points[swept(index)[0][2].point].bulk_M[ion.name]
        parts.append(
            pen.text(
                (left + wide * (1 + 2 * at) / 4, title),
                [(name, "Bold", colour), (f", {ion.unit}", "Regular", muted)],
                layout.text,
                anchor=0.5,
            )
        )
        text = f"bulk {digits(bulk)} {ion.unit}" if layout.bulk else "bulk"
        ends = (ion.limits[0] * bulk, ion.limits[1] * bulk)
        ticks = _capped(_ticks_of(ion, bulk, room, size), ends, room, size)
        bars.append((start, room, _ramp(ion), ticks, text))
    potential = fields["potential"]
    velocity = [each for each in index.quantities if each.field == "velocity"][-1]
    for at, (quantity, ramp) in enumerate(((potential, _ramp(potential)), (velocity, _WATER))):
        start = left + (at + 1) * (wide + layout.gap)
        room = wide - 2 * inset
        parts.append(
            pen.text(
                (start + wide / 2, title),
                [
                    (quantity.field.capitalize(), "Bold", palette.ink),
                    (f", {quantity.unit}", "Regular", muted),
                ],
                layout.text,
                anchor=0.5,
            )
        )
        if quantity.field == "velocity":
            ticks = _capped(
                _speeds(quantity.limits[1], room, size), (0.0, quantity.limits[1]), room, size
            )
        else:
            most = _even(quantity.limits)
            ticks = _capped(_ticks_of(quantity, 1.0, room, size), (-most, most), room, size)
        bars.append((start + inset, room, ramp, ticks, ""))

    bar = _on_grid(bottom + 50)
    defs = ""
    for at, (start, room, ramp, ticks, bulk_text) in enumerate(bars):
        stops = "".join(
            f'<stop offset="{each / (len(ramp) - 1):g}" stop-color="{colours[name]}"/>'
            for each, name in enumerate(ramp)
        )
        defs += f'<linearGradient id="ramp-{at}">{stops}</linearGradient>'
        parts.append(
            f'<rect x="{_on_grid(start):g}" y="{bar:g}" '
            f'width="{_on_grid(start + room) - _on_grid(start):g}" height="8" '
            f'{_CRISP.replace("none", f"url(#ramp-{at})")} stroke="{edge}"/>'
        )
        for place, text, anchor in ticks:
            lines += f"M{_on_grid(start + place * room):g} {bar + 8.5:g}v5"
            if text:
                parts.append(
                    pen.text(
                        (start + place * room, bar + 25), [(text, "Regular", muted)], size,
                        anchor=anchor,
                    )
                )  # fmt: skip
        if bulk_text:
            middle = start + room / 2
            parts.append(
                f'<path d="M{_on_grid(middle):g} {bar - 0.5:g}v-5" stroke="{palette.ink}" '
                f"{_CRISP}/>"
            )
            parts.append(
                pen.text(
                    (middle, bar - 9), [(bulk_text, "Regular", palette.ink)], size - 0.5, anchor=0.5
                )
            )
    return f'<defs>{defs}</defs><path d="{lines}" stroke="{edge}" {_CRISP}/>{"".join(parts)}'


def _curve(
    plot: _Plot,
    palette: Palette,
    colours: dict[str, str],
    layout: _Layout,
    pen: _Pen,
    motion: _Motion,
) -> str:
    """Return the curve with its axes, whose labels give way to a state's values at the axis."""
    left, top, right = plot.left, plot.top, plot.right
    states, volts, floor, side = plot.states, plot.volts, plot.floor, plot.side
    shown = states[: len(motion.rests)]
    low, high = plot.low, plot.high
    muted, size = palette.muted, layout.small
    x, y = plot.x, plot.y
    # Each line ends at the outer edge of a tick there.
    across = f"{_on_grid(x(volts[0])) - 0.5:g} {{:g}}H{_on_grid(x(volts[-1])) + 0.5:g}"
    along = f"{{:g}} {_on_grid(y(low)) + 0.5:g}V{_on_grid(y(high)) - 0.5:g}"
    lines = f"M{across.format(floor)}M{along.format(side)}"
    parts = []

    def named(name: str, label: str, clear: Sequence[bool]) -> None:
        """Add an axis's label, which is shown at the states whose own value leaves it room."""
        if len(clear) == 1 and not clear[0]:
            return
        parts.append(f"<g{motion.faded(name, clear, halves=True)}>{label}</g>")

    def volts_clear(found: list[float]) -> bool:
        # The ticks land on values that were solved.
        return set(found) <= set(volts) and _clear(
            [(x(each) - left, _signed(each)) for each in found], size, right - left
        )

    rounds = _regular(volts[0], volts[-1], volts_clear)
    under = [(x(each), _signed(each)) for each in rounds]
    for value in (volts[0], volts[-1]):
        text = _signed(value)
        if value not in rounds and all(
            abs(x(value) - at) >= (_width(text, size) + _width(said, size)) / 2 + 6
            for at, said in under
        ):
            under.append((x(value), text))
    for value in volts:
        lines += f"M{_on_grid(x(value)):g} {floor + 0.5:g}v3"
    for value in {volts[0], volts[-1], *rounds}:
        lines += f"M{_on_grid(x(value)):g} {floor + 0.5:g}v6"
    for number_, (at, text) in enumerate(under):
        clear = [
            abs(at - x(voltage)) >= (_width(text, size) + _width(_signed(voltage), size)) / 2 + 6
            for voltage, _, _ in shown
        ]
        named(f"v{number_}", pen.text((at, floor + 19), [(text, "Regular", muted)], size,
                                      anchor=0.5), clear)  # fmt: skip
    rounds = list(plot.amps)
    heights = [each for each in (low, high) if each not in rounds]
    for value in list(heights):
        if not all(abs(y(value) - y(other)) >= size + 2 for other in rounds):
            heights.remove(value)
    for value in plot.parts:
        lines += f"M{side - 0.5:g} {_on_grid(y(value)):g}h-3"
    for value in {low, high, *rounds}:
        lines += f"M{side - 0.5:g} {_on_grid(y(value)):g}h-5"
    for number_, value in enumerate([*rounds, *heights]):
        clear = [abs(y(value) - y(current)) >= size + 2 for _, current, _ in shown]
        label = pen.text((side - 7, y(value) + 4), [(_signed(value), "Regular", muted)], size,
                         anchor=1)  # fmt: skip
        named(f"c{number_}", label, clear)
    zero = f"M{across.format(_on_grid(y(0)))}"
    if volts[0] < 0 < volts[-1]:
        zero += f"M{along.format(_on_grid(x(0)))}"
    line = " ".join(f"{x(v):.2f},{y(i):.2f}" for v, i, _ in states)
    dots = "".join(f'<circle cx="{x(v):.2f}" cy="{y(i):.2f}" r="2.6"/>' for v, i, _ in states)
    (_, voltage_top), (current_left, _) = layout.voltage, layout.current
    parts += [
        pen.text((layout.voltage[0], voltage_top), [("Voltage", "Regular", muted)], layout.text),
        pen.text((current_left, voltage_top), [("Current", "Regular", muted)], layout.text),
        pen.text((layout.voltage[0], top - 14), [("Current, pA", "Regular", muted)], size),
        pen.text(((left + right) / 2, floor + 35), [("Voltage, mV", "Regular", muted)], size,
                 anchor=0.5),
        pen.text(layout.note, [(f"ClyA in {SALT_M:g} M NaCl", "Regular", muted)], size),
        pen.text(
            (layout.note[0], layout.note[1] + 16),
            [("Illustration, not a prediction", "Bold", muted)],
            size,
        ),
        f'<path d="{lines}" stroke="{colours["edge"]}" {_CRISP}/>',
        f'<path d="{zero}" stroke="{colours["edge"]}" stroke-dasharray="5 4" {_CRISP}/>',
        f'<polyline points="{line}" stroke="{palette.ink}" stroke-width="2" fill="none"/>',
        f'<g fill="{palette.ink}">{dots}</g>',
    ]  # fmt: skip
    return "".join(parts)


def _readings(
    plot: _Plot,
    voltage: float,
    current: float,
    palette: Palette,
    layout: _Layout,
    pen: _Pen,
) -> str:
    """Return a state's voltage and current, at a size to read them by and at their axes."""
    muted, ink, down, size = palette.muted, palette.ink, layout.big + 4, layout.small
    (left, top), (right, _) = layout.voltage, layout.current
    said = number(current, 1)
    way = "" if float(f"{current:.1f}") == 0 else f"towards {'cis' if current > 0 else 'trans'}"
    return "".join(
        [
            pen.text((left, top + down), [(f"{_signed(voltage)} mV", "Bold", ink)], layout.big),
            pen.text((right, top + down), [(f"{said} pA", "Bold", ink)], layout.big),
            pen.text((right, top + down + 18), [(way, "Regular", muted)], layout.text),
            pen.text((plot.x(voltage), plot.floor + 19), [(_signed(voltage), "Bold", ink)], size,
                     anchor=0.5),
            pen.text((plot.side - 7, plot.y(current) + 4), [(said, "Bold", ink)], size, anchor=1),
        ]
    )  # fmt: skip


def _marker(
    plot: _Plot,
    shown: Sequence[tuple[float, float, StateRecord]],
    colours: dict[str, str],
    layout: _Layout,
    motion: _Motion,
) -> str:
    """Return the mark of the present state on the curve, dotted to its value on each axis."""
    accent, edge = colours["accent"], colours["edge"]
    floor, side = plot.floor, plot.side
    at = [(_on_grid(plot.x(voltage)), _on_grid(plot.y(current))) for voltage, current, _ in shown]
    points = motion.moved("dot", at)
    down = motion.moved("tx", [(x, 0.0) for x, _ in at])
    up = motion.moved("ty", [(0.0, y) for _, y in at])
    # The dotted lines end at the axes, wherever the mark is.
    return (
        f'<clipPath id="plot"><rect x="{side:g}" y="0" width="{plot.right + 10 - side:g}" '
        f'height="{floor:g}"/></clipPath>'
        f'<g clip-path="url(#plot)"><g{points}>'
        f'<path d="M0 7V{layout.height:g}M-7 0H-{layout.width:g}" '
        f'stroke="{edge}" stroke-dasharray="2 3" {_CRISP}/></g></g>'
        f'<g{down}><path d="M0 {floor + 0.5:g}v6" stroke="{accent}" stroke-width="3" {_CRISP}/></g>'
        f'<g{up}><path d="M{side - 0.5:g} 0h-5" stroke="{accent}" stroke-width="3" {_CRISP}/></g>'
        f'<g{points}><circle class="now" r="5.5" fill="{accent}"/></g>'
    )
