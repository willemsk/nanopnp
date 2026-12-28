"""VER-132 (s): the README's figure shows each solved state's maps under its own numbers."""

from __future__ import annotations

import base64
import gzip
import importlib
import io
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
GROUP = re.compile(r'<g(?: class="s (s\d+)")? data-state="(\w+)">(.*?)(?=\n<)', re.DOTALL)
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


def shown(state: StateRecord, index: Index) -> tuple[str, str]:
    """Return what a state's frame has to say, computed without the figure's own code."""
    volts = float(str(index.points[state.point].at["boundary_conditions.bias_V"]))
    assert state.current_A is not None
    current = f"{state.current_A * 1e12:.1f}".replace("-0.0", "0.0")
    return tuple(f"{each}{unit}".replace("-", "\N{MINUS SIGN}") for each, unit in (  # type: ignore[return-value]
        (f"{volts * 1e3:.0f}", "mV"), (current, "pA")
    ))  # fmt: skip


@pytest.mark.parametrize("palette", PALETTES, ids=lambda each: each.name)
@pytest.mark.parametrize("slug", SLUGS)
def test_ver132_no_frame_has_one_states_maps_under_anothers_voltage_or_current(
    slug: str, palette: Palette, index: Index
) -> None:
    svg = (FIGURES / f"{slug}-{palette.name}.svg").read_text(encoding="utf-8")
    groups = GROUP.findall(svg)
    states = {state.id: state for state in index.states}
    volts = [
        index.points[states[key].point].at["boundary_conditions.bias_V"] for _, key, _ in groups
    ]
    every = [
        point.at["boundary_conditions.bias_V"]
        for point in index.points
        if point.at["electrolyte.concentration_M"] == 0.15
    ]
    assert volts == (every[:1] if "still" in slug else every)
    dots = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="2.6"/>', svg)
    assert len(dots) == len(every)
    for at, (_, key, body) in enumerate(groups):
        state = states[key]
        assert index.points[state.point].at["electrolyte.concentration_M"] == 0.15
        said = words(body)
        assert (said[1], said[3]) == shown(state, index)
        # The maps are those that the index names for this state, and the marker is on its point.
        assert state.map is not None
        file, place = state.map
        tags = [tag for tag, _ in PICTURE.findall(body)]
        name = index.files[file].name.partition(".")[0]
        assert tags == [f"{name}:{place}:{each}" for each in ("ions", "potential", "velocity")]
        assert re.findall(r'class="now" cx="([\d.]+)" cy="([\d.]+)"', body) == [dots[at]]


@pytest.mark.parametrize("slug", [each for each in SLUGS if "still" not in each])
def test_ver132_the_animation_never_shows_two_states_at_once_nor_none(slug: str) -> None:
    svg = (FIGURES / f"{slug}-light.svg").read_text(encoding="utf-8")
    names = [name for name, _, _ in GROUP.findall(svg)]
    assert "step-end infinite alternate" in svg  # so nothing fades, and the way back is the same
    frames: dict[str, list[tuple[float, int]]] = {}
    for name, rule in re.findall(r"@keyframes k(\d+)\{((?:[\d.]+%\{opacity:[01]\})+)\}", svg):
        steps = re.findall(r"([\d.]+)%\{opacity:([01])\}", rule)
        frames[f"s{name}"] = [(float(at), int(on)) for at, on in steps]
    assert list(frames) == names

    def visible(name: str, at: float) -> int:
        return [on for start, on in frames[name] if start <= at][-1]

    edges = {start for steps in frames.values() for start, _ in steps}
    for at in sorted(edges | {each + 0.01 for each in edges if each < 100}):
        order = [name for name in names if visible(name, at)]
        assert order == [names[min(int((at + 1e-3) * len(names) / 100), len(names) - 1)]]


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
    for (_, key, body), wanted in zip(GROUP.findall(svg), order, strict=True):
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
