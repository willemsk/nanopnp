"""The README's figure: a pore's maps beside its current-voltage curve, one solved state at a time.

It writes its own SVG, because Matplotlib writes no animated one. A state's maps, voltage, current
and marker are one group, and the animation shows one group at a time. So no frame mixes two states,
and none lies between two that were solved.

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
from nanopnp.plot.style import Palette
from nanopnp.validation.explainer_index import Index, Quantity, StateRecord, load_index, map_of

DOCS = common.HERE.parents[1]
STUDY = "voltage-and-salt"
SALT_M = 0.15
MAPS = DOCS / "_generated" / "explainers" / "maps"
STYLES = DOCS / "javascripts" / "explainers" / "explainers.css"

SECONDS = 1.2
"""How long a state is shown. The sweep turns at its ends, so the first and the last stay twice."""
FINE = 4
"""Pixels of a picture for each step of the maps' grid."""
ARROWS_NM = 1.5
"""Wider apart than on the pages, whose maps are twice as large."""
SLOW = 0.0035
"""The share of the greatest speed under which no arrow is drawn, as on the pages."""
_WATER = ("paper", "water", "water-deep")
_ROUND = (1, 2, 2.5, 5)
_HALF_GAP = 8.0
_CRISP = 'fill="none" shape-rendering="crispEdges" vector-effect="non-scaling-stroke"'
"""How the axes are stroked, as on the pages: one pixel wide, also where the page scales them."""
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
    height=344,
    maps=(302, 28),
    unit=14.0,
    gap=15,
    curve=(48, 104, 240, 262),
    voltage=(0, 14),
    current=(120, 14),
    note=(0, 322),
    big=22,
    text=13,
    small=12,
    bulk=True,
)
NARROW = _Layout(
    width=358,
    height=516,
    maps=(43, 90),
    unit=8.2,
    gap=8,
    curve=(48, 330, 344, 432),
    voltage=(0, 12),
    current=(120, 12),
    note=(0, 494),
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
    x, y, curve = _curve(states, palette, colours, layout, pen)
    outline = source.outline(shown[0][2])
    fixed = [curve, _frame(index, palette, colours, layout, pen)]
    groups = []
    for at, (voltage, current, state) in enumerate(shown):
        body = [
            source.pictures(state, layout),
            _readings(voltage, current, palette, layout, pen),
            _marker(x(voltage), y(current), colours, layout),
        ]
        style = f' class="s s{at}"' if moving else ""
        groups.append(f'<g{style} data-state="{state.id}">{"".join(body)}</g>')
    over = _over(index, palette, layout)
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {layout.width:g} '
            f'{layout.height:g}" width="{layout.width:g}" height="{layout.height:g}" role="img" '
            f'data-look="{look}">',
            f"<title>{_title(states)}</title>",
            *([_animation(len(shown))] if moving else []),
            f'<defs>{pen.glyphs()}<g id="outline">{outline}</g></defs>',
            *fixed,
            *groups,
            over,
            "</svg>\n",
        ]
    )


def _title(states: Sequence[tuple[float, float, StateRecord]]) -> str:
    low, high = (digits(each[0]).replace("-", "\N{MINUS SIGN}") for each in (states[0], states[-1]))
    return (
        "The ions, the potential and the flow of the water in a ClyA pore, with the current, from "
        f"{low} to {high} mV. Illustration, not a prediction."
    )


def _animation(count: int) -> str:
    """Show the states in turn and back again, each at once and alone."""
    share = 100 / count
    rules = [
        f".s{{opacity:0;animation:{count * SECONDS:g}s step-end infinite alternate}}",
        # What a reader sees who asks for no motion, or whose program plays none.
        ".s0{opacity:1}",
    ]
    for at in range(count):
        start, end = round(at * share, 4), round((at + 1) * share, 4)
        steps = "" if at == 0 else "0%{opacity:0}"
        steps += f"{start:g}%{{opacity:1}}"
        steps += "" if at == count - 1 else f"{end:g}%{{opacity:0}}"
        # The last keyframe holds the last state while the sweep turns.
        steps += f"100%{{opacity:{int(at == count - 1)}}}"
        rules.append(f"@keyframes k{at}{{{steps}}}.s{at}{{animation-name:k{at}}}")
    rules.append("@media (prefers-reduced-motion:reduce){.s{animation:none}}")
    return f"<style>{''.join(rules)}</style>"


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
            If the text runs over the drawing's edge, where it would be cut off.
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
        if left < 0 or right > self._layout.width or top < 0 or foot > self._layout.height:
            said = "".join(text for text, _, _ in runs)
            raise ValueError(
                f"{said!r} runs over the drawing's edge, from {left:.1f} to {right:.1f}."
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
    least = math.floor(math.log10(high - low)) - 2
    for power in range(4):
        for each in _ROUND:
            step = each * 10.0 ** (least + power)
            first, last = math.ceil(low / step - 1e-9), math.floor(high / step + 1e-9)
            values = [float(f"{at * step:.12g}") for at in range(first, last + 1)]
            if len(values) > 1 and fits(values):
                return values
    return [low, high]


_Tick = tuple[float, str]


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
    low = max(each * power for each in _ROUND if each * power <= quarter)
    more = tick(low)
    return [*map(tick, values), more if fits([*values, low]) else (more[0], "")]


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
    parts: list[str] = []

    def y(z: float) -> float:
        return top + (high - z) * layout.unit

    spine = _on_grid(left - 7)
    lines = f"M{spine:g} {_on_grid(bottom) + 0.5:g}V{_on_grid(top) - 0.5:g}"
    apart = 26 if layout.bulk else 30
    heights = _regular(low, high, lambda found: y(found[0]) - y(found[1]) >= apart)
    for z in heights:
        lines += f"M{spine - 4.5:g} {_on_grid(y(z)):g}h4"
        parts.append(
            pen.text((spine - 6, y(z) + 4), [(_signed(z), "Regular", muted)], size, anchor=1)
        )
    parts.append(
        pen.text(
            (spine + 1, top - 12), [("z", "Italic", muted), (", nm", "Regular", muted)], size,
            anchor=1,
        )
    )  # fmt: skip
    # Each side's name stands in the last gap of the scale's labels.
    for name, end, last, before in (
        ("cis", high, heights[-1], heights[-2]),
        ("trans", low, heights[0], heights[1]),
    ):
        middle = (last + (end if abs(end - last) >= 2 else before)) / 2
        parts.append(
            pen.text((spine - 6, y(middle) + 4), [(name, "Regular", muted)], size, anchor=1)
        )

    ions = [each for each in index.quantities if each.over_bulk]
    fields = {each.field: each for each in index.quantities if not each.over_bulk}
    title = top - 11
    bars: list[tuple[float, float, Sequence[str], list[_Tick], str]] = []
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
        bars.append((start, room, _ramp(ion), _ticks_of(ion, bulk, room, size), text))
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
        ticks = (
            _speeds(quantity.limits[1], room, size)
            if quantity.field == "velocity"
            else _ticks_of(quantity, 1.0, room, size)
        )
        bars.append((start + inset, room, ramp, ticks, ""))

    bar = _on_grid(bottom + 25)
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
        for place, text in ticks:
            lines += f"M{_on_grid(start + place * room):g} {bar + 8.5:g}v5"
            if text:
                parts.append(
                    pen.text(
                        (start + place * room, bar + 25), [(text, "Regular", muted)], size,
                        anchor=0.5,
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
    states: Sequence[tuple[float, float, StateRecord]],
    palette: Palette,
    colours: dict[str, str],
    layout: _Layout,
    pen: _Pen,
) -> tuple[Callable[[float], float], Callable[[float], float], str]:
    """Return the places of a voltage and of a current, and the curve with its axes."""
    left, top, right, bottom = layout.curve
    volts = [each[0] for each in states]
    known = [each[1] for each in states]
    low, high = min(0.0, *known), max(0.0, *known)
    muted, size = palette.muted, layout.small

    def x(value: float) -> float:
        return left + (value - volts[0]) / (volts[-1] - volts[0]) * (right - left)

    def y(value: float) -> float:
        return top + (high - value) / (high - low) * (bottom - top)

    floor, side = _floor(layout), _on_grid(left - 8)
    # Each line ends at the outer edge of a tick there.
    across = f"{_on_grid(x(volts[0])) - 0.5:g} {{:g}}H{_on_grid(x(volts[-1])) + 0.5:g}"
    along = f"{{:g}} {_on_grid(y(low)) + 0.5:g}V{_on_grid(y(high)) - 0.5:g}"
    lines = f"M{across.format(floor)}M{along.format(side)}"
    parts = []
    for value in volts:
        lines += f"M{_on_grid(x(value)):g} {floor + 0.5:g}v3"

    def clear(found: list[float]) -> bool:
        # The ticks land on values that were solved.
        return set(found) <= set(volts) and _clear(
            [(x(each) - left, _signed(each)) for each in found], size, right - left
        )

    for value in _regular(volts[0], volts[-1], clear):
        lines += f"M{_on_grid(x(value)):g} {floor + 0.5:g}v6"
        parts.append(
            pen.text((x(value), floor + 19), [(_signed(value), "Regular", muted)], size, anchor=0.5)
        )
    for value in _regular(low, high, lambda found: y(found[0]) - y(found[1]) >= 24):
        lines += f"M{side - 0.5:g} {_on_grid(y(value)):g}h-5"
        parts.append(
            pen.text((side - 7, y(value) + 4), [(_signed(value), "Regular", muted)], size, anchor=1)
        )
    zero = f"M{across.format(_on_grid(y(0)))}"
    if volts[0] < 0 < volts[-1]:
        zero += f"M{along.format(_on_grid(x(0)))}"
    line = " ".join(f"{x(v):.2f},{y(i):.2f}" for v, i, _ in states)
    dots = "".join(f'<circle cx="{x(v):.2f}" cy="{y(i):.2f}" r="2.6"/>' for v, i, _ in states)
    parts += [
        pen.text((0, top - 14), [("Current, pA", "Regular", muted)], size),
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
    return x, y, "".join(parts)


def _floor(layout: _Layout) -> float:
    """Return the height of the voltage's axis."""
    return _on_grid(layout.curve[3] + 6)


def _readings(voltage: float, current: float, palette: Palette, layout: _Layout, pen: _Pen) -> str:
    """Return the voltage and the current of a state, in words and at a size to read them by."""
    muted, ink, down = palette.muted, palette.ink, layout.big + 4
    (left, top), (right, _) = layout.voltage, layout.current
    said = number(current, 1)
    way = "" if float(f"{current:.1f}") == 0 else f"towards {'cis' if current > 0 else 'trans'}"
    return "".join(
        [
            pen.text((left, top), [("Voltage", "Regular", muted)], layout.text),
            pen.text((left, top + down), [(f"{_signed(voltage)} mV", "Bold", ink)], layout.big),
            pen.text((right, top), [("Current", "Regular", muted)], layout.text),
            pen.text((right, top + down), [(f"{said} pA", "Bold", ink)], layout.big),
            pen.text((right, top + down + 18), [(way, "Regular", muted)], layout.text),
        ]
    )


def _marker(x: float, y: float, colours: dict[str, str], layout: _Layout) -> str:
    """Return the mark of the present state on the curve and on the axis of the voltage."""
    accent, floor, tick = colours["accent"], _floor(layout), _on_grid(x)
    drop = f'<path d="M{tick:g} {y + 7:.2f}V{floor:g}" stroke="{colours["edge"]}" '
    return (
        (f'{drop}stroke-dasharray="2 3" {_CRISP}/>' if y + 7 < floor else "")
        + f'<path d="M{tick:g} {floor + 0.5:g}v6" stroke="{accent}" stroke-width="3" {_CRISP}/>'
        + f'<circle class="now" cx="{x:.2f}" cy="{y:.2f}" r="5.5" fill="{accent}"/>'
    )
