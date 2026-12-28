"""Generate the documentation's figures into ``docs/assets/figures/``, a light and a dark one each.

The figures are drawn with the house style of ``nanopnp.plot.style``, and read what they show from
``nanopnp`` (correction models, sweep planner, mesh sizes, stage registry) or from a run's
artefacts kept by ``_figures/make_data.py``. Those of the explainers read ``docs/explainers/``, and
``_figures/sweep.py`` also the maps that ``explainers.py fetch`` downloads, where they are at hand.

Run::

    uv run docs/scripts/figures.py          # regenerate the SVGs
    uv run docs/scripts/figures.py --check  # exit 1 if committed SVGs differ or are orphaned
"""

from __future__ import annotations

import argparse
import base64
import io
import re
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")

from _figures import explainers, geometry, physics, sweep, workflows
from matplotlib.figure import Figure

from nanopnp.plot.style import PALETTES, Palette, house_style, save_svg

ROOT = Path(__file__).resolve().parents[2]
FIGURES_DIR = ROOT / "docs" / "assets" / "figures"

REGISTRY: dict[str, Callable[[Palette], Figure]] = {
    "pipeline-overview": workflows.pipeline_overview,
    "axisymmetric-domain": physics.axisymmetric_domain,
    "pore-in-membrane": physics.pore_in_membrane,
    "epnpns-vs-pnp": physics.epnpns_vs_pnp,
    "entry-points": workflows.entry_points,
    "structure-to-mesh": geometry.structure_to_mesh,
    "charge-deposition": geometry.charge_deposition,
    "mesh-grading": geometry.mesh_grading,
    "sweep-waves": workflows.sweep_waves,
    "dual-route-current": physics.dual_route_current,
    "provenance-flow": workflows.provenance_flow,
    "correction-curves": physics.correction_curves,
    "workbench-layout": workflows.workbench_layout,
    **explainers.figures(),
}
WRITTEN: dict[str, Callable[[Palette, str], str]] = sweep.written()
"""The figures that write their own SVG, each given the committed one."""
SLUGS = [*REGISTRY, *WRITTEN]

_IMAGE = re.compile(r'data:image/(?:png|webp);base64,\s*([A-Za-z0-9+/=\s]+?)(?=")')
_ID = re.compile(r'(?:id="|url\(#|href="#)([A-Za-z][\w.-]*)')
_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def render(slug: str, palette: Palette, path: Path) -> None:
    """Draw one figure in one theme to ``path``."""
    if slug in WRITTEN:
        held = FIGURES_DIR / f"{slug}-{palette.name}.svg"
        text = held.read_text(encoding="utf-8") if held.is_file() else ""
        path.write_text(WRITTEN[slug](palette, text), encoding="utf-8", newline="\n")
        return
    with house_style(palette):
        figure = REGISTRY[slug](palette)
        save_svg(figure, path)


def _split(svg: str) -> tuple[str, list[float], list[np.ndarray]]:
    """Separate an SVG into its wording, its numbers and its embedded pictures."""
    from PIL import Image

    pictures = [
        np.asarray(Image.open(io.BytesIO(base64.b64decode(data))), dtype=float)
        for data in _IMAGE.findall(svg)
    ]
    svg = _IMAGE.sub("data:image;base64,", svg)
    # Element ids are hashes of the coordinates, so they are renamed in order of appearance.
    names: dict[str, str] = {}
    for name in _ID.findall(svg):
        names.setdefault(name, f"id{len(names)}")
    for name, new in sorted(names.items(), key=lambda item: -len(item[0])):
        svg = svg.replace(name, f"@{new}@")
    numbers = [float(n) for n in _NUMBER.findall(svg)]
    return _NUMBER.sub("#", svg), numbers, pictures


def same(committed: str, drawn: str) -> bool:
    """Whether two SVGs draw the same figure, allowing another machine's last decimals."""
    words_a, numbers_a, pictures_a = _split(committed)
    words_b, numbers_b, pictures_b = _split(drawn)
    return (
        words_a == words_b
        and len(numbers_a) == len(numbers_b)
        and all(abs(a - b) <= 0.01 for a, b in zip(numbers_a, numbers_b, strict=True))
        and len(pictures_a) == len(pictures_b)
        and all(
            a.shape == b.shape and float(np.abs(a - b).mean()) < 1.0
            for a, b in zip(pictures_a, pictures_b, strict=True)
        )
    )


def main(argv: list[str] | None = None) -> int:
    """Write or verify the generated documentation SVGs."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a committed SVG is stale")
    parser.add_argument("--only", action="append", choices=sorted(SLUGS), help="one figure")
    args = parser.parse_args(argv)
    slugs = args.only or SLUGS

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    stale: list[Path] = []
    with tempfile.TemporaryDirectory() as scratch:
        for slug in slugs:
            for palette in PALETTES:
                name = f"{slug}-{palette.name}.svg"
                target = FIGURES_DIR / name
                if not args.check:
                    render(slug, palette, target)
                    continue
                drawn = Path(scratch) / name
                render(slug, palette, drawn)
                if not target.is_file() or not same(
                    target.read_text(encoding="utf-8"), drawn.read_text(encoding="utf-8")
                ):
                    stale.append(target.relative_to(ROOT))

    wanted = {FIGURES_DIR / f"{slug}-{p.name}.svg" for slug in SLUGS for p in PALETTES}
    orphans = sorted(path.relative_to(ROOT) for path in set(FIGURES_DIR.glob("*.svg")) - wanted)
    for path in stale:
        print(f"figures: out of date: {path}", file=sys.stderr)
    for path in orphans:
        print(f"figures: no renderer makes {path}; delete it", file=sys.stderr)
    if stale:
        print("Run 'uv run docs/scripts/figures.py' to regenerate.", file=sys.stderr)
    if stale or orphans:
        return 1
    verb = "up to date" if args.check else "written"
    print(f"figures: {len(slugs) * len(PALETTES)} SVG assets {verb}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
