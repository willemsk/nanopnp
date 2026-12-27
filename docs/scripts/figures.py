"""Generate the nanopnp documentation SVG figures into ``docs/assets/figures/``.

Every figure is emitted as a deterministic light/dark pair sharing the colour tokens
of ``docs/design/tokens.css`` and ``docs/scripts/brand.py``. Where it can, a figure reads
what it draws from ``nanopnp`` itself (correction models, stage order, mesh sizes, vocabularies,
sweep planner), so that a change in the code shows as a stale figure.

Run::

    uv run docs/scripts/figures.py          # regenerate all 24 SVGs into docs/assets/figures/
    uv run docs/scripts/figures.py --check  # exit 1 if committed SVGs differ or are orphaned
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from _figures.common import DARK, LIGHT, FigurePalette
from _figures.physics import (
    render_axisymmetric_domain,
    render_correction_curves,
    render_dual_route_current,
    render_epnpns_vs_pnp,
)
from _figures.pipeline import (
    render_charge_deposition,
    render_mesh_grading,
    render_structure_to_mesh,
)
from _figures.workflows import (
    render_entry_points,
    render_pipeline_overview,
    render_provenance_flow,
    render_sweep_waves,
    render_workbench_layout,
)

ROOT = Path(__file__).resolve().parents[2]
FIGURES_DIR = ROOT / "docs" / "assets" / "figures"

Renderer = Callable[[FigurePalette], str]

REGISTRY: dict[str, Renderer] = {
    "pipeline-overview": render_pipeline_overview,
    "axisymmetric-domain": render_axisymmetric_domain,
    "epnpns-vs-pnp": render_epnpns_vs_pnp,
    "entry-points": render_entry_points,
    "structure-to-mesh": render_structure_to_mesh,
    "charge-deposition": render_charge_deposition,
    "mesh-grading": render_mesh_grading,
    "sweep-waves": render_sweep_waves,
    "dual-route-current": render_dual_route_current,
    "provenance-flow": render_provenance_flow,
    "correction-curves": render_correction_curves,
    "workbench-layout": render_workbench_layout,
}


def build_assets(only: set[str] | None = None) -> dict[Path, str]:
    """Return each generated figure SVG path mapped to its rendered XML text."""
    assets: dict[Path, str] = {}
    for slug, renderer in REGISTRY.items():
        if only is not None and slug not in only:
            continue
        assets[FIGURES_DIR / f"{slug}-light.svg"] = renderer(LIGHT)
        assets[FIGURES_DIR / f"{slug}-dark.svg"] = renderer(DARK)
    return assets


def main(argv: list[str] | None = None) -> int:
    """Write or verify the generated documentation SVGs in ``docs/assets/figures/``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail with exit status 1 if an SVG differs from disk or no renderer makes it",
    )
    parser.add_argument(
        "--only",
        action="append",
        choices=sorted(REGISTRY),
        help="generate or check only the named figure slug(s)",
    )
    args = parser.parse_args(argv)

    only = set(args.only) if args.only else None
    assets = build_assets(only=only)
    if args.check:
        stale = [
            path.relative_to(ROOT)
            for path, content in assets.items()
            if not path.is_file() or path.read_text(encoding="utf-8") != content
        ]
        orphans = (
            []
            if only is not None
            else sorted(
                path.relative_to(ROOT) for path in set(FIGURES_DIR.glob("*.svg")) - set(assets)
            )
        )
        for rel in stale:
            print(f"figures: out of date: {rel}", file=sys.stderr)
        for rel in orphans:
            print(f"figures: no renderer makes {rel}; delete it", file=sys.stderr)
        if stale:
            print("Run 'uv run docs/scripts/figures.py' to regenerate.", file=sys.stderr)
        if stale or orphans:
            return 1
        print(f"figures: {len(assets)} SVG assets up to date.")
        return 0

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    for path, content in assets.items():
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote {path.relative_to(ROOT)} ({len(content):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
