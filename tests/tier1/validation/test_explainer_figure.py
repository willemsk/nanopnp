"""VER-132 (s): the README's figure never shows a state's numbers over another state's maps."""

from __future__ import annotations

import base64
import gzip
import importlib
import io
import itertools
import re
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

from nanopnp.plot.style import LIGHT, PALETTES, Palette
from nanopnp.validation.explainer_index import Index, StateRecord, load_index
from tests import REPOSITORY

FIGURES = REPOSITORY / "docs" / "assets" / "figures"
SLUGS = [f"voltage-sweep{still}{narrow}" for still in ("", "-still") for narrow in ("", "-narrow")]
MAPPED = re.compile(r'<g(?: class="s (m\d+)")? data-state="(\w+)">(.*?)(?=\n<)', re.DOTALL)
READ = re.compile(r'<g(?: class="s (r\d+)")? data-read="(\w+)">(.*?)(?=\n<)', re.DOTALL)
PICTURE = re.compile(r'<g data-maps="([^"]+)"><image[^>]*base64,([^"]+)"/>')


@pytest.fixture
def sweep(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.syspath_prepend(str(REPOSITORY / "docs" / "scripts"))
    return importlib.import_module("_figures.sweep")


@pytest.fixture(scope="module")
def index() -> Index:
    return load_index(REPOSITORY / "docs" / "explainers" / "voltage-and-salt.json")


def words(svg: str) -> list[str]:
    """Return each text of a drawing, read back from the outlines that it is set in."""
    return [
        "".join(chr(int(each, 16)) for each in re.findall(r"#glyph-\w([0-9a-f]+)\"", text))
        for text in re.findall(r'scale\([\d.]+ -[\d.]+\)">(.*?)</g></g>', svg)
    ]


def points(svg: str) -> list[tuple[float, float]]:
    """Return the places of the curve's points, in the order of the states."""
    return [
        (float(x), float(y)) for x, y in re.findall(r'cx="([\d.]+)" cy="([\d.]+)" r="2.6"', svg)
    ]


def shown(state: StateRecord, index: Index) -> tuple[str, str]:
    """Return what a state's numbers have to say, computed without the figure's own code."""
    volts = float(str(index.points[state.point].at["boundary_conditions.bias_V"]))
    assert state.current_A is not None
    current = f"{state.current_A * 1e12:.1f}".replace("-0.0", "0.0")
    return tuple(f"{each}{unit}".replace("-", "\N{MINUS SIGN}") for each, unit in (  # type: ignore[return-value]
        (f"{volts * 1e3:.0f}", "mV"), (current, "pA")
    ))  # fmt: skip


def frames(svg: str, name: str, value: str) -> list[tuple[float, tuple[float, ...]]]:
    """Return a part's keyframes: the percentage of the loop and the numbers that hold there."""
    found = re.search(rf"@keyframes {name}\{{((?:[\d.]+%\{{[^{{}}]*\}})+)\}}", svg)
    assert found is not None, name
    steps = re.findall(rf"([\d.]+)%\{{{value}\}}", found[1])
    assert len(steps) == found[1].count("%{"), name
    assert (float(steps[0][0]), float(steps[-1][0])) == (0.0, 100.0), name
    return [(float(at), tuple(float(each) for each in held)) for at, *held in steps]


def held_at(steps: list[tuple[float, tuple[float, ...]]], at: float) -> list[float]:
    """Return the numbers at a time: between two keyframes they go from one to the other."""
    after = next(n for n, (start, _) in enumerate(steps) if start >= at)
    start, first = steps[max(after - 1, 0)]
    end, last = steps[after]
    along = 1.0 if end == start else (at - start) / (end - start)
    return [a + (b - a) * along for a, b in zip(first, last, strict=True)]


@pytest.mark.parametrize("palette", PALETTES, ids=lambda each: each.name)
@pytest.mark.parametrize("slug", SLUGS)
def test_ver132_no_state_has_its_maps_beside_anothers_voltage_or_current(
    slug: str, palette: Palette, index: Index
) -> None:
    svg = (FIGURES / f"{slug}-{palette.name}.svg").read_text(encoding="utf-8")
    mapped, read = MAPPED.findall(svg), READ.findall(svg)
    states = {state.id: state for state in index.states}
    volts = [
        index.points[states[key].point].at["boundary_conditions.bias_V"] for _, key, _ in mapped
    ]
    every = [
        point.at["boundary_conditions.bias_V"]
        for point in index.points
        if point.at["electrolyte.concentration_M"] == 0.15
    ]
    assert volts == (every[:1] if "still" in slug else every)
    assert [key for _, key, _ in read] == [key for _, key, _ in mapped]
    for (_, key, pictures), (_, _, numbers) in zip(mapped, read, strict=True):
        state = states[key]
        assert index.points[state.point].at["electrolyte.concentration_M"] == 0.15
        # Its voltage and current, large, and again at their axes.
        voltage, current = shown(state, index)
        said = words(numbers)
        assert said[:2] == [voltage, current]
        assert said[3:] == [voltage.removesuffix("mV"), current.removesuffix("pA")]
        # The maps are those that the index names for this state.
        assert state.map is not None
        file, place = state.map
        tags = [tag for tag, _ in PICTURE.findall(pictures)]
        name = index.files[file].name.partition(".")[0]
        assert tags == [f"{name}:{place}:{each}" for each in ("ions", "potential", "velocity")]
    # Where nothing moves, the mark is on the first state's point.
    first = re.search(r'transform="translate\(([\d.]+) ([\d.]+)\)"><circle class="now"', svg)
    assert first is not None
    assert [float(each) for each in first.groups()] == pytest.approx(points(svg)[0], abs=0.75)


@pytest.mark.parametrize("slug", [each for each in SLUGS if "still" not in each])
def test_ver132_the_animation_blends_only_neighbours_and_rests_on_one_state(slug: str) -> None:
    svg = (FIGURES / f"{slug}-light.svg").read_text(encoding="utf-8")
    assert "ease-in-out infinite alternate" in svg  # so the way back is the way there, reversed
    maps = [name for name, _, _ in MAPPED.findall(svg)]
    numbers = [name for name, _, _ in READ.findall(svg)]
    dots = points(svg)
    # The still picture, and the first state's numbers and mark, are what is left without motion.
    assert "@media (prefers-reduced-motion:reduce){.s{animation:none}}</style>" in svg
    steps = {name: frames(svg, name, r"opacity:([01])") for name in [*maps, *numbers] if name}
    mark = frames(svg, "dot", r"transform:translate\(([\d.]+)px,([\d.]+)px\)")
    edges = sorted({at for each in [*steps.values(), mark] for at, _ in each})
    rested, blended = set(), set()
    for at in [*edges, *((a + b) / 2 for a, b in itertools.pairwise(edges))]:
        # A part without a class is on the screen throughout.
        over, said = (
            [held_at(steps[name], at)[0] if name else 1.0 for name in each]
            for each in (maps, numbers)
        )
        top = max(n for n, opacity in enumerate(over) if opacity > 0)
        # What fades in lies on the state before it, which stays opaque beneath it.
        assert all(opacity in (0.0, 1.0) for opacity in over[:top]), at
        assert over[top] == 1.0 or over[top - 1] == 1.0, at
        visible = [n for n, opacity in enumerate(said) if opacity > 0]
        assert len(visible) <= 1, at
        assert all(n in (top, top - 1) for n in visible), at
        for n in (n for n in visible if said[n] == 1.0):
            # At full strength a state's numbers stand over its own maps alone, at its own point.
            assert (top, over[top]) == (n, 1.0), at
            assert held_at(mark, at) == pytest.approx(dots[n], abs=0.75), at
            if at not in edges:  # it stands still there for a time, not for a moment
                rested.add(n)
        if over[top] < 1.0:
            blended.add(top)
    assert rested == set(range(len(dots)))
    assert blended == rested - {0}
    # Without motion the first state stands, whole.
    for name in (name for name in [*maps, *numbers] if name):
        base = re.search(rf"\.{name}\{{opacity:([01]);", svg)
        assert base is not None
        assert base[1] == str(int(name == numbers[0]))


def test_ver132_a_frames_pictures_are_painted_from_its_own_states_bytes(
    sweep: ModuleType, index: Index, tmp_path: Path
) -> None:
    from PIL import Image

    size = index.grid.r_nm[1] * index.grid.z_nm[1]
    order = [state.id for _, _, state in sweep.swept(index)]
    # Each map holds one value everywhere, another for each state of the sweep and 1 elsewhere.
    codes = {key: 20 + 17 * at for at, key in enumerate(order)}
    for file in index.files:
        held = bytes(codes.get(key, 1) for _ in file.scales for key in file.states)
        plain = np.repeat(np.frombuffer(held, dtype=np.uint8), size).tobytes()
        (tmp_path / file.name).write_bytes(gzip.compress(plain))
    svg = sweep.drawn(index, LIGHT, "", layout=sweep.WIDE, moving=True, folder=tmp_path)
    colours = sweep._colours("light")
    (potential,) = (each for each in index.quantities if each.name == "phi_V")
    most = max(-potential.limits[0], potential.limits[1])
    ramp = [
        [int(colours[name][at : at + 2], 16) for at in (1, 3, 5)]
        for name in ("anion-deep", "anion", "paper", "cation", "cation-deep")
    ]
    seen = []
    for (_, key, body), wanted in zip(MAPPED.findall(svg), order, strict=True):
        assert key == wanted
        state = next(each for each in index.states if each.id == key)
        assert state.map is not None
        scale = index.files[state.map[0]].scales["phi_V"]
        value = scale.lo + (codes[key] - 1) / 254 * (scale.hi - scale.lo)
        place = (value + most) / (2 * most) * 4
        colour = [np.interp(place, range(5), [each[at] for each in ramp]) for at in range(3)]
        picture = dict(PICTURE.findall(body))
        (data,) = (each for tag, each in picture.items() if tag.endswith(":potential"))
        pixels = np.asarray(Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB"))
        assert np.abs(pixels.reshape(-1, 3).mean(axis=0) - colour).max() < 4
        seen.append(tuple(pixels[5, 5]))
    assert len(set(seen)) == len(order)


def test_ver132_a_figure_of_other_maps_or_colours_than_its_bars_stops_the_build(
    sweep: ModuleType, index: Index, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    committed = (FIGURES / "voltage-sweep-light.svg").read_text(encoding="utf-8")

    def draw(of: Index, held: str) -> str:
        drawn: str = sweep.drawn(of, LIGHT, held, layout=sweep.WIDE, moving=True, folder=tmp_path)
        return drawn

    # As in CI, which has no maps: what stands in the committed drawing is kept, byte for byte.
    assert draw(index, committed) == committed
    renamed = [
        file.model_copy(update={"name": f"{at:016x}.maps"}) for at, file in enumerate(index.files)
    ]
    with pytest.raises(SystemExit, match=r"explainers\.py fetch"):
        draw(index.model_copy(update={"files": renamed}), committed)
    # Nor do the bars take new colours or ranges beside pictures drawn in the old ones.
    first, *others = index.quantities
    wider = first.model_copy(update={"limits": (first.limits[0] / 2, first.limits[1])})
    with pytest.raises(SystemExit, match=r"explainers\.py fetch"):
        draw(index.model_copy(update={"quantities": [wider, *others]}), committed)
    colours = sweep._colours("light")
    monkeypatch.setattr(sweep, "_colours", lambda _: colours | {"cation": "#123456"})
    with pytest.raises(SystemExit, match=r"explainers\.py fetch"):
        draw(index, committed)
