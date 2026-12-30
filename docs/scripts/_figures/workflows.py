"""The flow and layout figures: pipeline, entry points, provenance, sweeps and the workbench."""

from __future__ import annotations

import textwrap

from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from _figures import common
from nanopnp.core.stages import describe, walk_order
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.case import CaseDocument
from nanopnp.plot import glyphs
from nanopnp.plot.style import NOTE, SMALL, TEXT, Palette, panel_label
from nanopnp.sweep.document import SCHEMA as SWEEP_SCHEMA
from nanopnp.sweep.document import SweepDocument
from nanopnp.sweep.plan import WARM_START_BARRIERS, Point, outline_plan

_STAGE_NOTES: dict[str, str] = {
    "case": "read first",
    "structure": "align the axis",
    "protonation": "charges, radii",
    "density": "3D Gaussians",
    "symmetry": "(r, z) mean",
    "contour": "pore outline",
    "region": "+ membrane",
    "mesh": "triangles",
    "charge": "deposit",
    "materials": "correction fits",
    "solve": "continuation",
    "qoi": "I, G, t₊, EOF",
    "report": "XDMF, VTU",
}
"""A few words under each stage; a stage without one stops the build."""

# Stages with a hard gate, which stops the run; the registry holds no such flag.
_GATED = frozenset(
    {"structure", "protonation", "density", "contour", "region", "mesh", "charge", "solve", "qoi"}
)
# Stage 7 is two registered stages: protonation before stage 2, charge after the mesh.
_LETTERS = {"protonation": "a", "charge": "b"}
_FIRST_ROW = (
    "case",
    "structure",
    "protonation",
    "density",
    "symmetry",
    "contour",
    "region",
    "mesh",
)


def _sheet(height_in: float, x: float = 100.0, y: float = 40.0) -> tuple[Figure, Axes]:
    fig = common.canvas(height_in)
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, x)
    ax.set_ylim(0, y)
    ax.axis("off")
    return fig, ax


def pipeline_overview(p: Palette) -> Figure:
    """Draw the stages in walk order, where each input joins and which stages are gated."""
    order = tuple(walk_order())
    if order[: len(_FIRST_ROW)] != _FIRST_ROW:
        raise ValueError(f"The figure's first row no longer matches the walk {order}.")
    fig, ax = _sheet(3.5)
    rows = (_FIRST_ROW, order[len(_FIRST_ROW) :])
    heights = (26.0, 11.0)
    where: dict[str, tuple[float, float]] = {}
    for stages, y in zip(rows, heights, strict=True):
        for i, stage in enumerate(stages):
            where[stage] = (6.0 + i * 12.6, y)
        ax.plot(
            [where[stages[0]][0], where[stages[-1]][0]], [y, y], color=p.scaffold, lw=1.4, zorder=1
        )
    turn = (where["mesh"][0] + 4.0, 19.0)
    ax.plot(
        [where["mesh"][0], turn[0], turn[0], 1.5, 1.5, where["charge"][0]],
        [heights[0], heights[0], 19.0, 19.0, heights[1], heights[1]],
        color=p.scaffold,
        lw=1.4,
        zorder=1,
    )
    for stage, (x, y) in where.items():
        gated = stage in _GATED
        ax.plot(
            x,
            y,
            "D" if gated else "o",
            ms=8.5 if gated else 8.0,
            color=p.flag if gated else p.ink,
            mew=0,
            zorder=3,
        )
        number = f"{describe(stage).number}{_LETTERS.get(stage, '')}"
        ax.text(x, y - 1.9, f"{number}  {stage}", ha="center", va="top", fontsize=SMALL + 0.3)
        ax.text(
            x,
            y - 4.3,
            _STAGE_NOTES[stage],
            ha="center",
            va="top",
            fontsize=NOTE - 0.5,
            color=p.muted,
            linespacing=1.3,
        )
    for stage, text in (
        ("structure", "structure:\nPDB, mmCIF, MD"),
        ("region", "inputs.profile or\ngeometry.pore"),
        ("mesh", "inputs.mesh"),
    ):
        x, y = where[stage]
        ax.text(x, 35.4, text, ha="center", va="bottom", fontsize=SMALL, linespacing=1.35)
        glyphs.arrow(ax, (x, 34.8), (x, y + 2.0), p.ink, linewidth=0.9, head=7)
    ax.plot(62.0, 2.0, "D", ms=7, color=p.flag, mew=0)
    ax.text(63.5, 2.0, "gate: the run stops with exit code 4", va="center", fontsize=SMALL)
    ax.text(
        1.5,
        2.0,
        "Each result is stored by content hash and reused when its inputs are unchanged.",
        va="center",
        fontsize=SMALL,
        color=p.muted,
    )
    return fig


def entry_points(p: Palette) -> Figure:
    """Three ways in, one engine, one set of files."""
    fig, ax = _sheet(2.7, y=30.0)
    ways = (
        (17.0, "Browser workbench", "nanopnp gui"),
        (50.0, "Command line", "nanopnp run, sweep"),
        (83.0, "Python and notebooks", "Case, Session"),
    )
    for x, title, note in ways:
        glyphs.node(ax, (x, 25.0), 27.0, 7.0, title, p, note=note)
        glyphs.arrow(ax, (x, 21.2), (50.0 + (x - 50.0) * 0.35, 17.4), p.ink, linewidth=0.9)
    glyphs.node(
        ax,
        (50.0, 13.5),
        44.0,
        7.0,
        "one nanopnp engine",
        p,
        note="ePNP-NS on NGSolve and Netgen",
        edge=p.ink,
    )
    files = (
        (17.0, "case file", CASE_SCHEMA),
        (50.0, "artefact store", "results by content hash"),
        (83.0, "manifest", "what reproduce needs"),
    )
    for x, title, note in files:
        ax.text(x, 4.3, title, ha="center", va="bottom", fontsize=SMALL + 0.5)
        ax.text(x, 3.7, note, ha="center", va="top", fontsize=NOTE, color=p.muted)
        glyphs.arrow(ax, (50.0 + (x - 50.0) * 0.35, 9.6), (x, 6.9), p.scaffold, linewidth=0.9)
    return fig


def provenance_flow(p: Palette) -> Figure:
    """Draw what a run records, and how ``reproduce`` checks it."""
    fig, ax = _sheet(2.6, y=30.0)
    columns = (
        (2.0, "Inputs", ("case file", "structure, profile or mesh", "correction files", "fields")),
        (
            28.0,
            "Content hashes",
            ("of every input", "and every stage", "name each stored", "result"),
        ),
        (52.0, "Run directory", ("case.yaml", "run.json", "manifest.json", "corrections/")),
        (
            78.0,
            "nanopnp reproduce",
            ("solves again, in a", "new store, and", "compares every", "quantity"),
        ),
    )
    for x, title, rows in columns:
        ax.text(x, 26.0, title, fontsize=TEXT + 0.5)
        ax.plot([x, x + 19.0], [24.5, 24.5], color=p.scaffold, lw=0.9)
        for i, row in enumerate(rows):
            ax.text(x, 21.0 - i * 3.5, row, fontsize=SMALL, color=p.muted)
    for x in (21.5, 47.0, 71.5):
        glyphs.arrow(ax, (x, 26.9), (x + 4.5, 26.9), p.ink, linewidth=1.0)
    ax.text(
        2.0,
        3.0,
        "manifest.json lists every switch set away from the validated model, "
        "with its default, under deviations.",
        fontsize=SMALL,
    )
    return fig


_BIASES_V = (-0.1, -0.05, 0.05, 0.1)
_SALTS_M = (0.1, 0.5, 1.0)
_ORIGIN = (2, 0)


def _sweep_points() -> tuple[Point, ...]:
    # The planner itself orders the grid, so parents and waves are the ones a run would use.
    base = CaseDocument.model_validate(
        {
            "schema": CASE_SCHEMA,
            "name": "figure",
            "geometry": {"pore": {"shape": "cylinder", "radius_nm": 2}},
            "electrolyte": {
                "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
                "concentration_M": _SALTS_M[0],
                "parameters": "willems2020_nacl",
            },
            "boundary_conditions": {"bias_V": _BIASES_V[_ORIGIN[0]]},
            "physics": {"model": "epnp-ns", "solid_permittivities": {"membrane": 3.2}},
            "outputs": ["current"],
        }
    )
    document = SweepDocument.model_validate(
        {
            "schema": SWEEP_SCHEMA,
            "name": "figure",
            "base": "figure.case.yaml",
            "axes": [
                {
                    "name": "bias",
                    "path": "boundary_conditions.bias_V",
                    "values": list(_BIASES_V),
                    "origin": _ORIGIN[0],
                },
                {
                    "name": "salt",
                    "path": "electrolyte.concentration_M",
                    "values": list(_SALTS_M),
                    "origin": _ORIGIN[1],
                },
            ],
        }
    )
    return outline_plan(document, base=base).points


def sweep_waves(p: Palette) -> Figure:
    """Draw a grid's warm-start tree as the planner orders it, and what cuts it up."""
    points = _sweep_points()
    fig = common.canvas(4.0)
    grid = fig.add_axes((0.08, 0.16, 0.46, 0.74))
    grid.set_xlim(-0.5, len(_BIASES_V) - 0.5)
    grid.set_ylim(-0.45, len(_SALTS_M) - 0.55)
    for side in ("top", "right", "left", "bottom"):
        grid.spines[side].set_visible(False)
    grid.set_xticks(
        range(len(_BIASES_V)), [f"{v * 1000:+g}".replace("-", "\N{MINUS SIGN}") for v in _BIASES_V]
    )
    grid.set_yticks(range(len(_SALTS_M)), [f"{c:g}" for c in _SALTS_M])
    grid.tick_params(length=0, pad=6)
    grid.set_xlabel("bias, mV")
    grid.set_ylabel("salt, M")
    # One edge is shown failing: its child starts cold.
    failed, child = (3, 0), (3, 1)
    edges = [(points[q.parent].coordinates, q.coordinates) for q in points if q.parent is not None]
    if (failed, child) not in edges:
        raise ValueError("The edge drawn as failed is not one the planner makes.")
    for start, end in edges:
        broken = (start, end) == (failed, child)
        dx, dy = end[0] - start[0], end[1] - start[1]
        grid.annotate(
            "",
            (end[0] - 0.19 * dx, end[1] - 0.22 * dy),
            (start[0] + 0.19 * dx, start[1] + 0.22 * dy),
            arrowprops={
                "arrowstyle": "-|>",
                "color": p.flag if broken else p.ink,
                "lw": 1.0,
                "ls": (0, (4, 2)) if broken else "solid",
                "shrinkA": 0,
                "shrinkB": 0,
            },
        )
    for point in points:
        i, j = point.coordinates
        origin = point.wave == 0
        grid.plot(
            i,
            j,
            "o",
            ms=21,
            mfc=p.ink if origin else p.paper,
            mec=p.flag if (i, j) == failed else p.ink,
            mew=1.1,
            zorder=3,
        )
        grid.text(
            i,
            j,
            f"{point.wave}",
            ha="center",
            va="center_baseline",
            fontsize=TEXT,
            color=p.paper if origin else p.ink,
            zorder=4,
        )
    grid.text(2, -0.36, "origin", ha="center", fontsize=NOTE, color=p.muted)
    grid.text(3.18, 0.5, "failed:\nchild starts\ncold", va="center", fontsize=NOTE, color=p.flag)

    side = fig.add_axes((0.62, 0.0, 0.37, 1.0))
    side.set_xlim(0, 10)
    side.set_ylim(0, 39)
    side.axis("off")
    for y, name in ((33.0, "stabilisation: none"), (27.0, "stabilisation: supg")):
        side.text(0, y + 1.6, name, fontsize=NOTE, color=p.muted)
        for k in range(3):
            fill = p.ink if k == 0 else p.paper
            side.plot(0.5 + 2.2 * k, y - 0.4, "o", ms=13, mfc=fill, mec=p.ink)
            side.text(
                0.5 + 2.2 * k,
                y - 0.4,
                f"{k}",
                ha="center",
                va="center_baseline",
                fontsize=NOTE,
                color=p.paper if k == 0 else p.ink,
            )
            if k < 2:
                start, end = (1.1 + 2.2 * k, y - 0.4), (2.1 + 2.2 * k, y - 0.4)
                glyphs.arrow(side, start, end, p.ink, head=6)
    side.plot([0, 9.5], [30.2, 30.2], color=p.flag, lw=0.9, ls=(0, (4, 2)))
    listed = ", ".join(WARM_START_BARRIERS)
    wrapped = textwrap.fill(listed, width=44, break_long_words=False, break_on_hyphens=False)
    side.text(
        0,
        23.5,
        "Barrier axes:\n" + wrapped + "\n\nAlso salt or temperature that changes the\n"
        "auto wall size; pH, titration, force field and\n"
        "residue edits when protonated atoms shape\nthe mesh; and sample axes.",
        fontsize=NOTE,
        va="top",
        color=p.muted,
        linespacing=1.4,
    )
    panel_label(fig, 0.012, 0.94, "a", "Each point starts from its parent; a number is a wave")
    panel_label(fig, 0.62, 0.94, "b", "No warm start across a barrier axis")
    return fig


def workbench_layout(p: Palette) -> Figure:
    """Draw the five regions of the browser workbench and the shortcut that shows each."""
    fig, ax = _sheet(4.2, y=48.0)

    def region(x: float, y: float, w: float, h: float, title: str, key: str) -> None:
        ax.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor=p.scaffold, lw=0.9))
        ax.text(x + 1.0, y + h - 2.0, title, fontsize=SMALL + 0.5, va="center")
        ax.text(
            x + w - 1.0, y + h - 2.0, key, fontsize=NOTE, va="center", ha="right", color=p.muted
        )

    def rows(x: float, y: float, lines: tuple[str, ...], step: float = 2.7) -> None:
        for i, line in enumerate(lines):
            ax.text(x, y - i * step, line, fontsize=NOTE, color=p.muted)

    ax.add_patch(Rectangle((1, 43), 98, 4, fill=False, edgecolor=p.scaffold, lw=0.9))
    ax.text(2, 45, "File   Edit   View   Go   Help", fontsize=SMALL, va="center")
    ax.text(50, 45, "project name     ◆ 3 changed", fontsize=SMALL, va="center", ha="center")
    ax.text(98, 45, "Commands  Ctrl+K", fontsize=SMALL, va="center", ha="right")

    region(1, 2, 13, 41, "Suites", "")
    rows(
        2,
        36.0,
        (
            "0  Library",
            "1  Molecular",
            "2  Meso",
            "3  Continuum",
            "4  Physics",
            "5  Study",
            "6  Analysis",
            "plugin suites",
            "",
            "Ctrl+Alt+0 … 9",
        ),
        3.0,
    )
    region(14, 14, 19, 29, "Project tree", "Ctrl+B")
    rows(15, 36.0, ("project map", "studies and their models", "runs and sweeps", "results"), 3.0)
    region(33, 14, 23, 29, "Properties", "Ctrl+Alt+B")
    rows(
        34,
        36.0,
        ("the chosen tool's settings,", "with units and resets", "◆ marks a changed value"),
        3.0,
    )
    region(56, 14, 43, 29, "View area", "Ctrl+\\ splits")
    rows(57, 36.0, ("maps, plots, tables, 3D views,", "in tabs that can be split"), 3.0)
    region(14, 2, 85, 12, "Bottom panel", "Ctrl+J")
    rows(
        15,
        6.5,
        (
            "Queue     Requests     Log     Problems     Changed values     Console     "
            "+ suite and plugin tabs",
        ),
    )
    ax.text(
        98,
        0.4,
        "Every shortcut can be rebound in Settings (Ctrl+Alt+S).",
        ha="right",
        fontsize=NOTE - 0.5,
        color=p.muted,
    )
    return fig
