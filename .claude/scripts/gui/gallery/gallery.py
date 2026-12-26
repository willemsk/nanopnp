"""The gallery: a fixture plugin that opens each shared view over a read of its own (WP8.05).

    from gallery import install; install(site)   # then put ``site`` on the server's PYTHONPATH

``install`` writes a fixture distribution into ``site``: this file as its module, its front end
(``index.js`` beside this file, and a small structure the molecule draws) in ``gallery_front/``.
The front end's commands open each view; this module's reads build each scene with
``nanopnp.gui.workbench.scenes`` over the open project's newest run, or, where
``NANOPNP_GALLERY_FIXTURE`` names the trial's fixture folder (``fixture.sh``), over its ``run``.

Reads: ``run``, the run's folder; ``field``, a field's map; ``revolved``, a field turned about
the axis; ``marks``, the map's marks; ``value``,
the field's value under the pointer; ``cut``, the plot along a cut; ``plane``, the Conditions
view's drawing, and ``plane-marks``, its pick; ``outline``, an outline whose vertices move;
``scales``, a cells layer and a grid with a bar each; ``chart``, ``electrolyte``, ``muted``, its
viscosity's curves drawn not applied, or ``iv``; ``molecule``; ``equations``, its first block
marked unverified; ``table``, a table alone; ``opening``, a table with rows under rows, ``long``,
one of 1,000 rows, and ``paced``, one that reads again each 500 ms at most. A map's reads take
each bar's colours as the shared views send them. Writes: ``place``, a probe; ``move-cut``;
``move-vertex``; ``choose-vertex``, ``insert-vertex`` and ``remove-vertex``; ``select-vertices`` and
``vertex-tool``, the outline's selection and its two strip tools, *Select all* and *Smooth*, the
latter held with its reason and doing nothing; ``widen-outline``, the outline's window
grown; ``switch``, a molecule's switch; ``refile``, the molecule's framing renewed; ``clear``;
``reset``, ``clear`` with the outline's vertices and the framing taken back too; ``pick``, a
boundary of the plane; ``pick-region``, a region of the handles' map, the right one answering
the field the page then shows, the first physics model's temperature; ``open-row``, a row whose own
rows show or not; ``beat``, one more on the count ``paced`` shows, which names ``gallery:beat``. The
writes keep the marks in memory, rounded to 0.01 nm, and each names ``gallery:marks``.

The gallery also adds what a plugin may add to the frame (WP8.23): the suite *Gallery*, its icon
``gallery.svg`` of its front end; a kind of item, a sample, kept as
``plugins/gallery/sample/<name>.yaml`` in the project; the tool *Sample* under each sample, its
form a field of each of the five kinds ``sample-form`` serves and ``sample-set`` writes; the
bottom panel's tab *Samples*, which lists what ``samples`` reads; and a command in the View menu
and in a sample's row menu.
"""

from __future__ import annotations

import math
import os
import re
import shutil
import threading
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from nanopnp import Registrar
    from nanopnp.gui.workbench.interface import Arrays, Context
    from nanopnp.post.fields import SolutionFields

HERE = Path(__file__).resolve().parent
PACKAGE = "nanopnp-fixture-gallery"
MODULE = PACKAGE.replace("-", "_")
FRONT = "gallery_front"
NAME = "gallery"
TOPIC = "gallery:marks"
BEAT = "gallery:beat"
LONG_ROWS = 1000
PACE_MS = 500
FIXTURE = "NANOPNP_GALLERY_FIXTURE"
"""The environment variable naming the trial's fixture folder, whose ``run`` the gallery reads."""

ROUND = 2
"""A mark's coordinates are written to 0.01 nm."""
SMOOTH_HELD = "Select more than one vertex."
"""Why the outline's *Smooth* is held: the gallery smooths nothing, and holds it below two."""

STRUCTURE = "structure.pdb"
STRUCTURE_ADDRESS = f"plugins/{NAME}/{STRUCTURE}"
"""Where the page reads the molecule's structure: a file of the gallery's front end."""

# Three residues of a helix, enough for the viewer to build a cartoon.
TINY_PDB = """\
ATOM      1  N   ALA A   1       0.000   0.000   0.000  1.00  0.00           N
ATOM      2  CA  ALA A   1       1.458   0.000   0.000  1.00  0.00           C
ATOM      3  C   ALA A   1       2.009   1.420   0.000  1.00  0.00           C
ATOM      4  O   ALA A   1       1.251   2.390   0.000  1.00  0.00           O
ATOM      5  CB  ALA A   1       1.988  -0.773  -1.199  1.00  0.00           C
ATOM      6  N   ALA A   2       3.332   1.536   0.000  1.00  0.00           N
ATOM      7  CA  ALA A   2       3.970   2.846   0.000  1.00  0.00           C
ATOM      8  C   ALA A   2       5.486   2.665   0.000  1.00  0.00           C
ATOM      9  O   ALA A   2       6.009   1.548   0.000  1.00  0.00           O
ATOM     10  CB  ALA A   2       3.497   3.630   1.222  1.00  0.00           C
ATOM     11  N   ALA A   3       6.193   3.794   0.000  1.00  0.00           N
ATOM     12  CA  ALA A   3       7.650   3.817   0.000  1.00  0.00           C
ATOM     13  C   ALA A   3       8.168   5.250   0.000  1.00  0.00           C
ATOM     14  O   ALA A   3       7.392   6.207   0.000  1.00  0.00           O
ATOM     15  CB  ALA A   3       8.177   3.040  -1.200  1.00  0.00           C
TER      16      ALA A   3
END
"""

SOURCE_LINES = f"""\
[nanopnp.extensions]
{MODULE} = {MODULE}:register
"""


HANDLES = {
    "face": ("Face", "z", 2.0, (0.0, 6.0)),
    "edge": ("Edge", "r", 6.0, (-2.0, 2.0)),
}
"""The handles' map's handles at the start: each label, axis, position and span, in nm."""

REGIONS = (
    ("left", "Left", [0.0, -2.0, 3.0, -2.0, 3.0, 2.0, 0.0, 2.0], "#9ecae1"),
    ("right", "Right", [3.0, -2.0, 6.0, -2.0, 6.0, 2.0, 3.0, 2.0], "#fdd0a2"),
)
"""The handles' map's regions: each pick, title, ring and fill."""

BAR = {
    "title": "Charge",
    "low": "\N{MINUS SIGN}1 e",
    "high": "+1 e",
    "stops": ["#2166ac", "#f7f7f7", "#b2182b"],
}
"""The molecule's bar: a charge from blue to red."""

AXIS_A = (-20.0, 20.0)
"""The molecule's ends along z, in Å, which its scene names as its axis."""

EMPTY = "No structure yet: choose its file in Prepare structure."
"""What the molecule says in place of its canvas when it is read with ``empty``."""

SPECIAL = 'a, "b" _^~\\{}'
"""A cell holding a comma, quotes and every character LaTeX escapes, for the copies' checks."""

ICON = "gallery.svg"
"""The suite's and the kind's icon, a file of the gallery's front end."""

SAMPLE = "gallery:sample"
"""The gallery's kind of item, a sample; the tool under each sample has the same id."""

LEVEL_MOST = 10
"""The highest level and the top of a sample's window: both run from 0."""

TAGS = {"pore": "Pore", "salt": "Salt", "protein": "Protein"}
"""The tags a sample may carry, by value, with their labels."""

SAMPLE_TEMPLATE: dict[str, object] = {
    "level": 5,
    "window": [2, 8],
    "tags": ["salt"],
    "text": "",
    "colour": "#2a78d6",
}
"""A new sample's values: each field's default."""

# Each field of a sample's form: its label, its kind and what it adds.
SAMPLE_FIELDS: dict[str, tuple[str, str, dict[str, object]]] = {
    "level": ("Level", "slider", {"min": 0, "max": LEVEL_MOST, "step": 1}),
    "window": ("Window", "range", {"min": 0, "max": LEVEL_MOST, "step": 1}),
    "tags": ("Tags", "multi", {}),
    "text": ("Text", "code", {"lines": 4, "help": "Plain text, such as a few lines of YAML."}),
    "colour": ("Colour", "colour", {}),
}

STEP_EDGES = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
STEP_COUNTS = (1.0, 4.0, 9.0, 6.0, 2.0, None)
"""A histogram's edges and counts, the last edge closing the last bin."""


def install(site: Path) -> Path:
    """Write the gallery's fixture distribution into ``site`` and return it."""
    site.mkdir(parents=True, exist_ok=True)
    shutil.copy(Path(__file__), site / f"{MODULE}.py")
    info = site / f"{MODULE}-1.0.dist-info"
    if info.exists():
        shutil.rmtree(info)
    info.mkdir()
    (info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {PACKAGE}\nVersion: 1.0\n", encoding="utf-8"
    )
    (info / "entry_points.txt").write_text(SOURCE_LINES, encoding="utf-8")
    front = site / FRONT
    front.mkdir(exist_ok=True)
    shutil.copy(HERE / "index.js", front / "index.js")
    shutil.copy(HERE / ICON, front / ICON)
    (front / STRUCTURE).write_text(TINY_PDB, encoding="utf-8")
    return site


class Gallery:
    """The gallery's reads and writes over the project open; its marks are held in memory."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.probes: list[tuple[float, float]] = []
        self.cuts: dict[str, tuple[str, float]] = {"c1": ("r", 0.0)}
        self.vertices: list[tuple[float, float]] | None = None
        self.chosen: int | None = None
        self.selected: list[int] = []
        self.wide = False
        self.switches: dict[str, bool] = {"one": False}
        self.held: dict[Path, SolutionFields] = {}
        self.picked: str | None = None
        self.handles: dict[str, tuple[str, str, float, tuple[float, float]]] = dict(HANDLES)
        self.region: str | None = None
        self.residues: list[str] = []
        self.row: str | None = None
        self.cells: dict[str, str] = {}
        self.terms_out: list[str] = []
        self.open = {"b"}
        self.beats = 0
        self.background = "#ffffff"
        self.representation = "cartoon"
        self.framing = 0

    # The run and its fields.

    def run_folder(self, context: Context) -> Path:
        """Return the run the gallery reads: the fixture's, else the project's newest."""
        from nanopnp.core.errors import InvalidValueError
        from nanopnp.gui.web.analysis import AnalysisModel

        fixture = os.environ.get(FIXTURE)
        if fixture:
            return Path(fixture) / "run"
        project = context.project
        if project is None:
            raise InvalidValueError("The gallery reads a run of the open project: open one.")
        model = AnalysisModel(project)
        for study in model.studies():
            for choice in model.choices(study):
                if not choice.sweep:
                    return choice.directory
        raise InvalidValueError("The open project holds no run.")

    def fields(self, context: Context) -> SolutionFields:
        """Return the run's fields, read once.

        The open project's store is read first: a copied project's records name the old one.
        """
        from nanopnp.api.results import RunData
        from nanopnp.core.errors import InvalidValueError

        folder = self.run_folder(context)
        with self.lock:
            found = self.held.get(folder)
        if found is None:
            project = context.project
            read = (
                project.results.fields(folder)
                if project is not None
                else RunData.open(folder).fields(write=True)
            )
            if read is None:
                raise InvalidValueError(f"The run {folder} holds no fields.")
            found = read
            with self.lock:
                self.held[folder] = found
        return found

    def run(self, context: Context) -> object:
        """Return the run's folder."""
        return str(self.run_folder(context))

    # The map.

    def field(self, context: Context, quantity: str = "potential", **view: str) -> Arrays:
        """Return a field's map, its marks and the value under the pointer the gallery's."""
        from nanopnp.gui.workbench import scenes

        return scenes.field(
            self.fields(context),
            quantity,
            look=context.look,
            colours=scenes.colours_of(view),
            marks=f"{NAME}/marks",
            values=f"{NAME}/value",
        )

    def revolved(self, context: Context, quantity: str = "potential", **view: str) -> Arrays:
        """Return a field revolved about the axis, its cut faces parted by the mesh's materials."""
        from nanopnp.api.results import RunData
        from nanopnp.gui.web.plane import DOMAINS
        from nanopnp.gui.workbench import scenes

        folder = self.run_folder(context)
        project = context.project
        mesh = project.results.mesh(folder) if project is not None else RunData.open(folder).mesh()
        return scenes.revolved(
            self.fields(context),
            quantity,
            look=context.look,
            colours=scenes.colours_of(view),
            mesh=mesh,
            titles=DOMAINS,
        )

    def value(
        self, context: Context, r_nm: str, z_nm: str, quantity: str = "potential", **_view: str
    ) -> object:
        """Return the field's value at ``(r_nm, z_nm)`` in the display unit, as a probe's."""
        import numpy as np

        from nanopnp.gui.workbench import scenes
        from nanopnp.gui.workbench.scenes import display_of
        from nanopnp.post.fields import field_at

        r, z = float(r_nm), float(z_nm)
        unit, factor = display_of(quantity, context.look)
        found = float(field_at(self.fields(context), quantity, np.array([r]), np.array([z]))[0])
        value = found * factor
        if not math.isfinite(value):
            return scenes.hovered(None, "outside the field")
        return scenes.hovered(value, context.look.text(value, unit))

    def marks(self, context: Context, quantity: str = "potential", **_view: str) -> object:
        """Return the probes with the field's value at each, the cuts and the outline's vertices.

        A map reads its marks with its own parameters; those but ``quantity`` are not the marks'.
        """
        import numpy as np

        from nanopnp.gui.workbench import scenes
        from nanopnp.gui.workbench.scenes import display_of
        from nanopnp.post.fields import field_at

        unit, factor = display_of(quantity, context.look)
        fields = self.fields(context)
        with self.lock:
            probes = list(self.probes)
            cuts = dict(self.cuts)
            vertices = None if self.vertices is None else list(self.vertices)
            chosen = self.chosen
            selected = list(self.selected)
        listed = []
        for r_nm, z_nm in probes:
            value = (
                float(field_at(fields, quantity, np.array([r_nm]), np.array([z_nm]))[0]) * factor
            )
            shown = math.isfinite(value)
            listed.append(
                {
                    "r_nm": r_nm,
                    "z_nm": z_nm,
                    "value": value if shown else None,
                    "text": context.look.text(value, unit) if shown else "outside the field",
                }
            )
        return scenes.marks(
            probes=listed,
            cuts=[
                {
                    "id": key,
                    "axis": axis,
                    "at_nm": at,
                    "text": f"{axis} = {context.look.text(at, 'nm')}",
                }
                for key, (axis, at) in cuts.items()
            ],
            vertices=vertices,
            outline="edited",
            chosen=chosen,
            selected=selected,
            # The outline's strip tools stand while it is drawn.
            tools=[]
            if vertices is None
            else [
                {"id": "select-all", "label": "Select all", "icon": "select-all", "held": None},
                {
                    "id": "smooth",
                    "label": "Smooth",
                    "icon": "smooth",
                    "held": None if len(selected) > 1 else SMOOTH_HELD,
                },
            ],
            writes={
                "probe": f"{NAME}/place",
                "cut": f"{NAME}/move-cut",
                "vertex": f"{NAME}/move-vertex",
                "choose": f"{NAME}/choose-vertex",
                "insert": f"{NAME}/insert-vertex",
                "remove": f"{NAME}/remove-vertex",
                "select": f"{NAME}/select-vertices",
                "tool": f"{NAME}/vertex-tool",
                "clear": f"{NAME}/clear",
            },
            topics=[TOPIC],
        )

    def cut(
        self, context: Context, quantity: str = "potential", cut: str = "c1", r_nm: str = ""
    ) -> object:
        """Return the plot along a cut at ``r_nm``, else where the cut stands, in display units."""
        from nanopnp.core.quantities import quantity as catalogue_quantity
        from nanopnp.gui.web.chart import Axis, Chart, Panel, Series
        from nanopnp.gui.web.plane import SERIES
        from nanopnp.gui.workbench import scenes
        from nanopnp.gui.workbench.scenes import display_of
        from nanopnp.plot.data import axial_cutline

        with self.lock:
            stood = self.cuts.get(cut, ("r", 0.0))[1]
        at = float(r_nm) if r_nm else stood
        unit, factor = display_of(quantity, context.look)
        z_nm, values = axial_cutline(self.fields(context), quantity, r_nm=at)
        name = catalogue_quantity(quantity).label
        chart = Chart(
            (Panel(Axis("z (nm)"), Axis(f"{name} ({unit})" if unit else name)),),
            (
                Series(
                    "cut",
                    f"r = {context.look.text(at, 'nm')}",
                    tuple(float(z) for z in z_nm),
                    tuple(float(v) * factor if math.isfinite(v) else None for v in values),
                    SERIES[0],
                ),
            ),
            label=f"{name} along z at r = {context.look.text(at, 'nm')}",
        )
        return scenes.plot(chart, look=context.look, topics=[TOPIC], follows=(cut, "r_nm"))

    def plane(self, context: Context, mesh: str = "", **view: str) -> Arrays:
        """Return the Conditions view's drawing as a map: the fixture's run, else the first study.

        Under the trial's fixture it draws the run's ``case.yaml`` over the fixture's store, the
        trial's 110,000 triangles; else the open project's first study over its store.
        """
        from nanopnp.api.case import Case
        from nanopnp.core.errors import InvalidValueError
        from nanopnp.gui.web.plane import physics_plane, stored_stages
        from nanopnp.gui.workbench import scenes
        from nanopnp.io.store import Store
        from nanopnp.pipeline.case import resolve

        fixture = os.environ.get(FIXTURE)
        if fixture:
            # The run's record names its structure as the case beside it did: the fixture's own.
            case, store, title = (
                Case.load(Path(fixture) / "run" / "case.yaml"),
                Store(Path(fixture) / "store"),
                "Conditions of the trial",
            )
            base = Path(fixture)
        else:
            project = context.project
            if project is None:
                raise InvalidValueError("The gallery's plane is the open project's: open one.")
            study = project.items("study")[0]
            case, store = project.studies.case(study), project.session().store
            title = f"Conditions of {study}"
            base = case.source.base
        resolved = resolve(case, base=base)
        with self.lock:
            picked = self.picked
        drawn = physics_plane(
            resolved, stored_stages(resolved, store), pick=picked, mesh=mesh in ("1", "true")
        )
        return scenes.from_plane(
            drawn,
            look=context.look,
            title=title,
            colours=scenes.colours_of(view),
            marks=f"{NAME}/plane-marks",
            topics=[TOPIC],
        )

    def outline(self, context: Context, **view: str) -> Arrays:
        """Return an outline whose vertices the marks move, over the fluid's boundary."""
        from nanopnp.gui.web.plane import Plane
        from nanopnp.gui.workbench import scenes
        from nanopnp.plot.data import fluid_outline_nm, pore_window

        fields = self.fields(context)
        window = pore_window(fields)
        with self.lock:
            if self.vertices is None:
                r0, r1, z0, z1 = window
                width, height = r1 - r0, z1 - z0
                self.vertices = [
                    (round(r0 + fr * width, ROUND), round(z0 + fz * height, ROUND))
                    for fr, fz in ((0.2, 0.3), (0.6, 0.3), (0.6, 0.7), (0.2, 0.7))
                ]
            vertices = list(self.vertices)
            wide = self.wide
        if wide:
            r0, r1, z0, z1 = window
            grown = (r1 - r0) / 2.0, (z1 - z0) / 2.0
            window = (r0 - grown[0], r1 + grown[0], z0 - grown[1], z1 + grown[1])
        layers = (
            {
                "id": "fluid",
                "kind": "line",
                "role": "outline",
                "segments": True,
                "points_nm": fluid_outline_nm(fields).ravel().tolist(),
                "title": "Fluid's boundary",
            },
            {
                "id": "edited",
                "kind": "polygon",
                "role": "edited",
                "points_nm": [value for point in vertices for value in point],
                "title": "Outline",
            },
        )
        plane = Plane("model", scenes.AXES, window, layers)
        return scenes.from_plane(
            plane,
            look=context.look,
            title="Outline",
            colours=scenes.colours_of(view),
            marks=f"{NAME}/marks",
            topics=[TOPIC],
        )

    def scales(self, context: Context, **view: str) -> Arrays:
        """Return a cells layer with a bar and a grid, each to be drawn on a log or a symlog scale.

        Eight triangles valued from 10⁻³ to 10², and a grid of 8 by 8 quads valued r·z, which
        crosses zero.
        """
        import numpy as np

        from nanopnp.gui.web.plane import Plane
        from nanopnp.gui.workbench import scenes

        vertices = [0.0, 0.0, 2.0, 0.0, 4.0, 0.0, 6.0, 0.0, 8.0, 0.0]
        vertices += [0.0, 2.0, 2.0, 2.0, 4.0, 2.0, 6.0, 2.0, 8.0, 2.0]
        triangles = []
        for k in range(4):
            triangles += [k, k + 1, k + 5, k + 1, k + 6, k + 5]
        values = [1e-3, 1e-2, 1e-1, 1.0, 10.0, 30.0, 60.0, 100.0]
        layers = (
            {
                "id": "cells",
                "kind": "mesh",
                "title": "Cells",
                "vertices_nm": vertices,
                "triangles": triangles,
                "values": values,
                "palette": ["#440154", "#21918c", "#fde725"],
                "scale": [values[0], values[-1]],
                "categorical": False,
                "bar": {"quantity": "Cells' value", "unit": ""},
            },
            {
                "id": "grid",
                "kind": "image",
                "title": "Grid",
                "scale": [-26.25, 26.25],
                "bar": {"quantity": "r·z", "unit": "nm²"},
            },
        )
        edges_r, edges_z = np.linspace(0.0, 8.0, 9), np.linspace(-4.0, 4.0, 9)
        r_mid, z_mid = 0.5 * (edges_r[1:] + edges_r[:-1]), 0.5 * (edges_z[1:] + edges_z[:-1])
        grid = scenes.Grid(edges_r, edges_z, np.outer(z_mid, r_mid))
        plane = Plane("model", scenes.AXES, (0.0, 8.0, -4.0, 4.0), layers)
        return scenes.from_plane(
            plane,
            look=context.look,
            grids={"grid": grid},
            title="Scales",
            colours=scenes.colours_of(view),
        )

    # The handles' map: two regions, a handle along each axis.

    def regions(self, context: Context, **view: str) -> Arrays:
        """Return two filled regions, each picked by a click or by keys, and the handles' marks."""
        from nanopnp.gui.web.plane import Plane
        from nanopnp.gui.workbench import scenes

        with self.lock:
            region = self.region
        layers = tuple(
            {
                "id": f"region-{name}",
                "kind": "domain",
                "role": "domain",
                "title": title,
                "rings": [ring],
                "domain": name,
                "picked": region == name,
                "fill": fill,
                "filled": True,
            }
            for name, title, ring, fill in REGIONS
        )
        plane = Plane("model", scenes.AXES, (0.0, 8.0, -4.0, 4.0), layers)
        return scenes.from_plane(
            plane,
            look=context.look,
            title="Handles",
            colours=scenes.colours_of(view),
            marks=f"{NAME}/handle-marks",
            topics=[TOPIC],
        )

    def handle_marks(self, context: Context, **_view: str) -> object:
        """Return the handles, each with its label and position, and the writes that move them."""
        from nanopnp.gui.workbench import scenes

        with self.lock:
            handles = dict(self.handles)
        return scenes.marks(
            handles=[
                {
                    "id": key,
                    "label": label,
                    "axis": axis,
                    "at_nm": at,
                    "span_nm": span,
                    "text": f"{label}, {axis} = {context.look.text(at, 'nm')}",
                }
                for key, (label, axis, at, span) in handles.items()
            ],
            writes={"handle": f"{NAME}/move-handle", "pick": f"{NAME}/pick-region"},
            topics=[TOPIC],
            context={"source": NAME},
        )

    def move_handle(self, context: Context, id: str, at_nm: float, source: str = "") -> object:
        """Move the handle ``id`` along its axis to ``at_nm``, rounded to 0.01 nm."""
        from nanopnp.core.errors import InvalidValueError

        at = round(float(at_nm), ROUND)
        with self.lock:
            if id not in self.handles:
                raise InvalidValueError(f"The gallery has no handle {id!r}.")
            label, axis, _, span = self.handles[id]
            self.handles[id] = (label, axis, at, span)
        context.changed(TOPIC)
        return at

    def pick_region(self, context: Context, id: str | None = None, source: str = "") -> object:
        """Pick a region of the handles' map, or none; the right one answers a field to show.

        The right region answers ``{item, field}``, the open project's first physics model and
        its temperature, which the map then shows, focused; any other pick answers its id.
        """
        with self.lock:
            self.region = id or None
        context.changed(TOPIC)
        project = context.project
        models = [] if project is None else project.items("physics")
        if self.region == "right" and models:
            return {"item": f"physics/{models[0]}", "field": "electrolyte.temperature_K"}
        return self.region

    def steps(self, context: Context) -> object:
        """Return a histogram as a stepped series, its last edge closing its last bin."""
        from nanopnp.gui.web.chart import Axis, Chart, Panel, Rule, Series
        from nanopnp.gui.workbench import scenes

        chart = Chart(
            (Panel(Axis("quality"), Axis("elements")),),
            (Series("counts", "Elements", STEP_EDGES, STEP_COUNTS, "#2a78d6", steps=True),),
            rules=(Rule("floor", 0.3, "Floor"),),
            label="Elements by quality",
        )
        return scenes.plot(chart, look=context.look)

    # The others.

    def chart(self, context: Context, which: str = "electrolyte") -> object:
        """Return Electrolyte's chart of the project's first study, or the I-V of its runs.

        ``muted`` draws Electrolyte's chart with every correction of the set applied but the
        viscosity's, as a model that reads none of it has it: its curves faded and named not
        applied.
        """
        from nanopnp.core.errors import InvalidValueError
        from nanopnp.gui.web.analysis import AnalysisModel, iv_chart
        from nanopnp.gui.web.plane import electrolyte_chart
        from nanopnp.gui.workbench import scenes
        from nanopnp.materials.electrolyte import CorrectionSwitches
        from nanopnp.pipeline.case import resolve

        project = context.project
        if project is None:
            raise InvalidValueError("The gallery's charts are the open project's: open one.")
        study = project.items("study")[0]
        if which == "iv":
            chart = iv_chart(AnalysisModel(project).choices(study))
        elif which in ("electrolyte", "muted"):
            case = project.studies.case(study)
            resolved = resolve(case, base=case.source.base)
            electrolyte, unread = resolved.electrolyte, frozenset[str]()
            if which == "muted":
                # Every correction applied from the set, the viscosity's left unread.
                switches = CorrectionSwitches.for_model(electrolyte.parameter_file)
                electrolyte, unread = electrolyte.with_switches(switches), frozenset({"viscosity"})
            chart = electrolyte_chart(
                electrolyte, resolved.concentration_M, look=context.look, unread=unread
            )
        else:
            raise InvalidValueError(
                f"The gallery's charts are electrolyte, muted and iv, not {which!r}."
            )
        return scenes.plot(chart, look=context.look)

    def molecule(self, context: Context, representation: str = "", empty: str = "") -> object:
        """Return the molecule's scene: the gallery's small structure, as a cartoon.

        ``representation`` draws it otherwise, else the one ``molecule-look`` holds; ``empty``
        draws no structure and says so. ``refile`` renews its framing.
        """
        from nanopnp.gui.web.layers import components
        from nanopnp.gui.web.molview import scene
        from nanopnp.gui.workbench import scenes
        from nanopnp.io.project import Layer

        with self.lock:
            picked, background = list(self.residues), self.background
            on = self.switches["one"]
            drawn, framing = representation or self.representation, self.framing
        if empty:
            return scenes.molecule(
                {"metadata": {"version": "1.4"}, "root": {"kind": "root", "children": []}},
                {},
                background=background,
                topics=[TOPIC],
                empty=EMPTY,
            )
        document = scene(
            None,
            structure_url=STRUCTURE,
            components=components(
                [Layer(style=drawn)],  # type: ignore[arg-type]
                backbone=True,
                sets=[None],
                colours={},
            ),
        )
        return scenes.molecule(
            document,
            {f"{STRUCTURE}?frame=0": STRUCTURE_ADDRESS},
            background=background,
            topics=[TOPIC],
            picked=picked,
            bar=BAR,
            pick=f"{NAME}/pick-residue",
            context={"source": NAME},
            switches=[{"id": "one", "label": "One subunit", "on": on, "icon": "subunit"}],
            keys=[
                {"text": "Positive", "colour": "#2166ac"},
                {"text": "Negative", "colour": "#b2182b"},
            ],
            switch=f"{NAME}/switch",
            framing=f"tiny-{framing}",
            axis=AXIS_A,
        )

    def equations(self, context: Context) -> object:
        """Return the equations of the project's first study's model, less the terms taken out.

        The first block is marked unverified, naming its own term, as a block of a term that states
        no analytic case is: every shipped term states one. Each part that joins an equation has a
        chip that takes it out or puts it back, by :meth:`set_term`; each equation's own term has a
        fixed one, and the last leads to a field of the project's first physics model.
        """
        from nanopnp.core.errors import InvalidValueError
        from nanopnp.gui.workbench import scenes
        from nanopnp.physics.registry import declaration
        from nanopnp.physics.terms import alone, written
        from nanopnp.pipeline.case import resolve

        project = context.project
        if project is None:
            raise InvalidValueError("The gallery's equations are the open project's: open one.")
        case = project.studies.case(project.items("study")[0])
        resolved = resolve(case, base=case.source.base)
        declared = declaration(resolved.model)
        with self.lock:
            left_out = list(self.terms_out)
        shown = written(declared.terms, lambda term: term.name not in left_out)
        texts = [each.equation for each in shown]
        first = shown[0].term.name if shown else ""

        def joined(name: str, out: list[str], **chip: object) -> scenes.EquationTerm:
            write = {"field": "out", "value": out}
            return scenes.EquationTerm(name=name, write=write, **chip)

        chips = {}
        for each in shown:
            own = scenes.EquationTerm(
                name=each.declared.name,
                state="fixed",
                why="The gallery keeps each equation's own term.",
                verified=each.term.name != first,
            )
            if each is shown[-1]:
                item = f"physics/{project.items('physics')[0]}"
                lead = {"item": item, "field": "electrolyte.temperature_K", "label": "Temperature"}
                own = scenes.EquationTerm(name=each.declared.name, state="on", leads=lead)
            parts = [
                joined(part.name, [*left_out, part.name], state="on", mark=mark)
                for mark, part in enumerate(each.joined)
            ]
            chips[each.term.name] = [own, *parts]
        return scenes.equations(
            shown,
            lists=[("Terms", [each.term.name for each in shown])],
            tables=[("symbols", "Symbols", ("Symbol", "Meaning", "Unit"), self.symbols(texts))],
            unverified={first: [first]} if shown else None,
            terms=chips,
            offers=[
                scenes.TermOffer(
                    term=joined(
                        name,
                        [other for other in left_out if other != name],
                        state="off",
                        why="It is taken out of the gallery's equations.",
                    ),
                    latex=alone(term),
                    goes=f"Goes to {term.joins}.",
                    package="nanopnp",
                )
                for name in left_out
                for term in declared.terms
                if term.name == name
            ],
            switch=f"{NAME}/set-term",
            context={"source": NAME},
            topics=[TOPIC],
        )

    @staticmethod
    def symbols(texts: list[str]) -> list[tuple[str, str, str]]:
        """Return the rows of the symbols ``texts`` use: each symbol's LaTeX, meaning and unit."""
        from nanopnp.physics.terms import symbols_in

        return [(f"${each.tex}$", each.meaning, each.unit) for each in symbols_in(texts)]

    def table(self, context: Context) -> object:
        """Return a table alone: the symbols of the project's first study's equations.

        Each row's *Order* is a number out of the rows' order, a column to sort by, and a box
        whose text typed :meth:`edit_cell` holds and the row then shows; the rows stand in two
        groups, and a last row's meaning holds :data:`SPECIAL`.
        """
        from nanopnp.gui.workbench import scenes

        blocks = self.equations(context)
        assert isinstance(blocks, dict)
        texts = [each["latex"] for each in blocks["blocks"]]
        symbols = [*self.symbols(texts), ("$q$", SPECIAL, "1")]
        count = len(symbols)
        orders = [float((7 * k + 3) % (count + 1)) for k in range(count)]
        keys = [f"s{k}" for k in range(count)]
        with self.lock:
            row = self.row
            cells = dict(self.cells)
        rows = [
            (*row, cells.get(key, context.look.text(order, "")))
            for row, order, key in zip(symbols, orders, keys, strict=True)
        ]
        return scenes.table(
            "Symbols",
            ("Symbol", "Meaning", "Unit", "Order"),
            rows,
            values=[[None, None, None, order] for order in orders],
            groups=["First" if k < count // 2 else "Second" for k in range(count)],
            notes=["Each symbol the equations use."],
            topics=[TOPIC],
            keys=keys,
            picked=[] if row is None else [row],
            filter=True,
            pick=f"{NAME}/pick-row",
            edits=[[None, None, None, "order"] for _ in keys],
            edit=f"{NAME}/edit-cell",
            context={"source": NAME},
        )

    def opening(self, context: Context) -> object:
        """Return a table of runs and of three sweeps, each sweep's points under it where open.

        The sweeps' keys are ``a`` to ``c`` and a point's ``a:<index>``. The points' currents are
        out of their order, and only ``b``'s hold the word *brine*.
        """
        from nanopnp.gui.workbench import scenes

        with self.lock:
            row, shown = self.row, set(self.open)
        listed: list[tuple[str, str, float | None, int, bool | None]] = [
            ("r1", "Run 1", 4.0, 0, None),
            ("r2", "Run 2", 9.0, 0, None),
        ]
        for key, current, salt in (("a", 2.0, "water"), ("b", 7.0, "brine"), ("c", 5.0, "water")):
            listed.append((key, f"Sweep {key.upper()}", current, 0, key in shown))
            if key in shown:
                listed += [
                    (f"{key}:{index}", f"Point {index} in {salt}", current + own, 1, None)
                    for index, own in enumerate((3.0, 1.0, 2.0))
                ]
        return scenes.table(
            "Runs and sweeps",
            ("Run", "Current"),
            [(head, context.look.text(current, "nA")) for _, head, current, _, _ in listed],
            values=[[None, current] for _, _, current, _, _ in listed],
            topics=[TOPIC],
            keys=[key for key, *_ in listed],
            picked=[] if row is None else [row],
            filter=True,
            pick=f"{NAME}/pick-row",
            context={"source": NAME},
            levels=[level for *_, level, _ in listed],
            opens=[mark for *_, mark in listed],
            fold=f"{NAME}/open-row",
        )

    def long(self, context: Context) -> object:
        """Return a table of :data:`LONG_ROWS` rows, their keys ``n0`` on, out of order by value."""
        from nanopnp.gui.workbench import scenes

        with self.lock:
            row = self.row
        orders = [float((7 * k + 3) % (LONG_ROWS + 1)) for k in range(LONG_ROWS)]
        return scenes.table(
            "A long table",
            ("Row", "Order", "Words"),
            [
                (f"Row {k}", f"{order:.0f}", "A sentence that would wrap in a narrow column. " * 3)
                for k, order in enumerate(orders)
            ],
            values=[[None, order, None] for order in orders],
            topics=[TOPIC],
            keys=[f"n{k}" for k in range(LONG_ROWS)],
            picked=[] if row is None else [row],
            filter=True,
            pick=f"{NAME}/pick-row",
            context={"source": NAME},
        )

    def paced(self, context: Context) -> object:
        """Return the count of :meth:`beat`'s writes, read again each :data:`PACE_MS` at most."""
        from nanopnp.gui.workbench import scenes

        with self.lock:
            beats = self.beats
        return scenes.table(
            "Beats", ("Beats",), [(str(beats),)], topics=[BEAT], keys=["beats"], pace_ms=PACE_MS
        )

    def plane_marks(self, context: Context, **_view: str) -> object:
        """Return the Conditions map's marks: the boundary picked, and the write that picks."""
        from nanopnp.gui.workbench import scenes

        return scenes.marks(
            writes={"pick": f"{NAME}/pick"}, topics=[TOPIC], context={"source": NAME}
        )

    # The writes.

    def pick(self, context: Context, id: str | None = None, source: str = "") -> object:
        """Pick a boundary of the Conditions map, or none; ``source`` is the marks' context."""
        from nanopnp.core.errors import InvalidValueError

        if source != NAME:
            raise InvalidValueError("A pick names the gallery's map in its context.")
        with self.lock:
            self.picked = id or None
        context.changed(TOPIC)
        return self.picked

    def place(self, context: Context, r_nm: float, z_nm: float) -> object:
        """Place a probe at ``(r_nm, z_nm)``, rounded to 0.01 nm."""
        point = (round(float(r_nm), ROUND), round(float(z_nm), ROUND))
        with self.lock:
            self.probes.append(point)
        context.changed(TOPIC)
        return list(point)

    def move_cut(self, context: Context, at_nm: float, axis: str = "r", id: str = "") -> object:
        """Move the cut ``id`` to ``at_nm``, rounded to 0.01 nm; a new cut where ``id`` is empty."""
        from nanopnp.core.errors import InvalidValueError

        if axis not in ("r", "z"):
            raise InvalidValueError(f"A cut's axis is r or z, not {axis!r}.")
        at = round(float(at_nm), ROUND)
        with self.lock:
            key = id or f"c{len(self.cuts) + 1}"
            self.cuts[key] = (axis, at)
        context.changed(TOPIC)
        return {"id": key, "at_nm": at}

    def move_vertex(self, context: Context, index: int, r_nm: float, z_nm: float) -> object:
        """Move the outline's vertex ``index`` to ``(r_nm, z_nm)``, rounded to 0.01 nm."""
        from nanopnp.core.errors import InvalidValueError

        point = (round(float(r_nm), ROUND), round(float(z_nm), ROUND))
        with self.lock:
            if self.vertices is None or not 0 <= int(index) < len(self.vertices):
                raise InvalidValueError(f"The outline has no vertex {index}.")
            self.vertices[int(index)] = point
        context.changed(TOPIC)
        return list(point)

    def choose_vertex(self, context: Context, index: int | None = None) -> object:
        """Choose the outline's vertex ``index``, or none."""
        from nanopnp.core.errors import InvalidValueError

        with self.lock:
            count = 0 if self.vertices is None else len(self.vertices)
            if index is not None and not 0 <= int(index) < count:
                raise InvalidValueError(f"The outline has no vertex {index}.")
            self.chosen = None if index is None else int(index)
            self.selected = [] if index is None else [int(index)]
        context.changed(TOPIC)
        return self.chosen

    def select_vertices(
        self,
        context: Context,
        index: int | None = None,
        box_nm: list[float] | None = None,
        all: bool = False,
        **_rest: object,
    ) -> object:
        """Select every vertex, those inside ``box_nm``, vertex ``index`` alone, or none."""
        with self.lock:
            points = self.vertices or []
            if all:
                self.selected = list(range(len(points)))
            elif box_nm is not None:
                r0, r1, z0, z1 = (float(each) for each in box_nm)
                self.selected = [
                    k for k, (r, z) in enumerate(points) if r0 <= r <= r1 and z0 <= z <= z1
                ]
            else:
                self.selected = [] if index is None else [int(index)]
            self.chosen = self.selected[0] if self.selected else None
        context.changed(TOPIC)
        return self.selected

    def vertex_tool(self, context: Context, id: str) -> object:
        """Press the outline's strip tool ``id``: *Select all* selects every vertex."""
        from nanopnp.core.errors import InvalidValueError

        if id == "select-all":
            return self.select_vertices(context, all=True)
        if id == "smooth":
            raise InvalidValueError(SMOOTH_HELD)
        raise InvalidValueError(f"The outline has no tool {id}.")

    def insert_vertex(self, context: Context, edge: int) -> object:
        """Insert a vertex at the middle of the edge from vertex ``edge`` to the next; choose it."""
        from nanopnp.core.errors import InvalidValueError

        with self.lock:
            if self.vertices is None or not 0 <= int(edge) < len(self.vertices):
                raise InvalidValueError(f"The outline has no edge {edge}.")
            at = int(edge)
            (r0, z0), (r1, z1) = self.vertices[at], self.vertices[(at + 1) % len(self.vertices)]
            middle = (round((r0 + r1) / 2.0, ROUND), round((z0 + z1) / 2.0, ROUND))
            self.vertices.insert(at + 1, middle)
            self.chosen = at + 1
        context.changed(TOPIC)
        return list(middle)

    def remove_vertex(self, context: Context, index: int) -> object:
        """Remove the outline's vertex ``index``; an outline keeps three."""
        from nanopnp.core.errors import InvalidValueError

        with self.lock:
            if self.vertices is None or not 0 <= int(index) < len(self.vertices):
                raise InvalidValueError(f"The outline has no vertex {index}.")
            if len(self.vertices) <= 3:
                raise InvalidValueError("An outline keeps three vertices at least.")
            del self.vertices[int(index)]
            self.chosen = None
        context.changed(TOPIC)
        return None

    def widen_outline(self, context: Context, wide: bool = True) -> object:
        """Grow the outline's window to twice its size, or take it back."""
        with self.lock:
            self.wide = bool(wide)
        context.changed(TOPIC)
        return None

    def switch(self, context: Context, id: str, on: bool, source: str = "") -> object:
        """Set the molecule's switch ``id``, as its strip's button writes it."""
        from nanopnp.core.errors import InvalidValueError

        self._ours(source)
        with self.lock:
            if id not in self.switches:
                raise InvalidValueError(f"The molecule has no switch {id}.")
            self.switches[id] = bool(on)
        context.changed(TOPIC)
        return None

    def pick_residue(self, context: Context, key: str, source: str = "") -> object:
        """Pick the molecule's residue ``key``, as a click in the molecule writes it."""
        self._ours(source)
        with self.lock:
            self.residues = [key]
        context.changed(TOPIC)
        return key

    def pick_row(self, context: Context, key: str, source: str = "") -> object:
        """Pick the table's row ``key``, as a click or Enter on the row writes it."""
        self._ours(source)
        with self.lock:
            self.row = key
        context.changed(TOPIC)
        return key

    def open_row(self, context: Context, key: str, open: bool, source: str = "") -> object:
        """Show or hide the rows under ``key``, as the row's button writes it."""
        self._ours(source)
        with self.lock:
            (self.open.add if open else self.open.discard)(key)
        context.changed(TOPIC)
        return key

    def beat(self, context: Context) -> object:
        """Count one more, and name :data:`BEAT`."""
        with self.lock:
            self.beats += 1
            beats = self.beats
        context.changed(BEAT)
        return beats

    def edit_cell(
        self, context: Context, key: str, field: str, value: str, source: str = ""
    ) -> object:
        """Hold the text typed in the table's row ``key``, as its *Order* box writes it."""
        from nanopnp.core.errors import InvalidValueError

        self._ours(source)
        if field != "order":
            raise InvalidValueError(f"The table edits a row's order, not its {field}.")
        with self.lock:
            self.cells[key] = value
        context.changed(TOPIC)
        return value

    def set_term(
        self, context: Context, field: str, value: list[str] | None = None, source: str = ""
    ) -> object:
        """Keep the terms ``value`` names out of the equations, as a term's chip writes it."""
        from nanopnp.core.errors import InvalidValueError

        self._ours(source)
        if field != "out":
            raise InvalidValueError(f"The equations take the terms left out, not {field}.")
        with self.lock:
            self.terms_out = list(value or [])
        context.changed(TOPIC)
        return None

    def molecule_look(
        self,
        context: Context,
        background: str = "#ffffff",
        picked: str = "",
        representation: str = "cartoon",
    ) -> object:
        """Set the molecule's background, how it is drawn and the residues drawn picked."""
        with self.lock:
            self.background = background
            self.residues = [each for each in picked.split(",") if each]
            self.representation = representation
        context.changed(TOPIC)
        return None

    def refile(self, context: Context) -> object:
        """Renew the molecule's framing, as a structure read again does."""
        with self.lock:
            self.framing += 1
        context.changed(TOPIC)
        return self.framing

    @staticmethod
    def _ours(source: str) -> None:
        from nanopnp.core.errors import InvalidValueError

        if source != NAME:
            raise InvalidValueError("A pick names the gallery in its context.")

    def clear(self, context: Context) -> object:
        """Remove the probes and the picks, and take the cuts and the handles back."""
        with self.lock:
            self.residues = []
            self.row = None
            self.cells = {}
            self.terms_out = []
            self.open = {"b"}
            self.background = "#ffffff"
            self.representation = "cartoon"
            self.probes.clear()
            self.cuts = {"c1": ("r", 0.0)}
            self.picked = None
            self.handles = dict(HANDLES)
            self.region = None
            self.chosen = None
            self.selected = []
            self.wide = False
            self.switches = {"one": False}
        context.changed(TOPIC)
        return None

    def reset(self, context: Context) -> object:
        """Take every mark, the outline's vertices and the molecule's framing back to the start."""
        with self.lock:
            self.vertices = None
            self.framing = 0
        return self.clear(context)


HELD = Gallery()
"""The gallery's one state: a registered handler is a function, which keys what it reads."""


def run(context: Context) -> object:
    """Return the run's folder."""
    return HELD.run(context)


def field(context: Context, **parameters: str) -> Arrays:
    """Return a field's map."""
    return HELD.field(context, **parameters)


def revolved(context: Context, **parameters: str) -> Arrays:
    """Return a field revolved about the axis."""
    return HELD.revolved(context, **parameters)


def marks(context: Context, **parameters: str) -> object:
    """Return the map's marks."""
    return HELD.marks(context, **parameters)


def cut(context: Context, **parameters: str) -> object:
    """Return the plot along a cut."""
    return HELD.cut(context, **parameters)


def plane(context: Context, **parameters: str) -> Arrays:
    """Return the Conditions view's drawing."""
    return HELD.plane(context, **parameters)


def outline(context: Context, **parameters: str) -> Arrays:
    """Return the outline's map."""
    return HELD.outline(context, **parameters)


def value(context: Context, **parameters: str) -> object:
    """Return the field's value under the pointer."""
    return HELD.value(context, **parameters)


def scales(context: Context, **parameters: str) -> Arrays:
    """Return the scales' map."""
    return HELD.scales(context, **parameters)


def refile(context: Context) -> object:
    """Renew the molecule's framing."""
    return HELD.refile(context)


def chart(context: Context, **parameters: str) -> object:
    """Return a chart."""
    return HELD.chart(context, **parameters)


def molecule(context: Context, **parameters: str) -> object:
    """Return the molecule's scene."""
    return HELD.molecule(context, **parameters)


def equations(context: Context) -> object:
    """Return the equations' scene."""
    return HELD.equations(context)


def table(context: Context) -> object:
    """Return a table alone."""
    return HELD.table(context)


def opening(context: Context) -> object:
    """Return a table with rows under rows."""
    return HELD.opening(context)


def long(context: Context) -> object:
    """Return a table of 1,000 rows."""
    return HELD.long(context)


def paced(context: Context) -> object:
    """Return a table read again at a set pace."""
    return HELD.paced(context)


def plane_marks(context: Context, **parameters: str) -> object:
    """Return the Conditions map's marks."""
    return HELD.plane_marks(context, **parameters)


def pick(context: Context, id: str | None = None, source: str = "") -> object:
    """Pick a boundary of the Conditions map."""
    return HELD.pick(context, id, source)


def place(context: Context, r_nm: float, z_nm: float) -> object:
    """Place a probe."""
    return HELD.place(context, r_nm, z_nm)


def move_cut(context: Context, at_nm: float, axis: str = "r", id: str = "") -> object:
    """Move or place a cut."""
    return HELD.move_cut(context, at_nm, axis, id)


def move_vertex(context: Context, index: int, r_nm: float, z_nm: float) -> object:
    """Move an outline's vertex."""
    return HELD.move_vertex(context, index, r_nm, z_nm)


def choose_vertex(context: Context, index: int | None = None) -> object:
    """Choose an outline's vertex."""
    return HELD.choose_vertex(context, index)


def insert_vertex(context: Context, edge: int) -> object:
    """Insert an outline's vertex on an edge."""
    return HELD.insert_vertex(context, edge)


def remove_vertex(context: Context, index: int) -> object:
    """Remove an outline's vertex."""
    return HELD.remove_vertex(context, index)


def select_vertices(context: Context, **values: object) -> object:
    """Select an outline's vertices."""
    return HELD.select_vertices(context, **values)  # type: ignore[arg-type]


def vertex_tool(context: Context, id: str) -> object:
    """Press a tool of the outline's strip."""
    return HELD.vertex_tool(context, id)


def widen_outline(context: Context, wide: bool = True) -> object:
    """Grow the outline's window."""
    return HELD.widen_outline(context, wide)


def switch(context: Context, id: str, on: bool, source: str = "") -> object:
    """Set a molecule's switch."""
    return HELD.switch(context, id, on, source)


def clear(context: Context) -> object:
    """Clear the marks."""
    return HELD.clear(context)


def reset(context: Context) -> object:
    """Take the gallery back to its start, as a test of a shared server does at its entry."""
    return HELD.reset(context)


def regions(context: Context, **parameters: str) -> Arrays:
    """Return the handles' map."""
    return HELD.regions(context, **parameters)


def handle_marks(context: Context, **parameters: str) -> object:
    """Return the handles' marks."""
    return HELD.handle_marks(context, **parameters)


def move_handle(context: Context, id: str, at_nm: float, source: str = "") -> object:
    """Move a handle."""
    return HELD.move_handle(context, id, at_nm, source)


def pick_region(context: Context, id: str | None = None, source: str = "") -> object:
    """Pick a region of the handles' map."""
    return HELD.pick_region(context, id, source)


def steps(context: Context) -> object:
    """Return the stepped series' chart."""
    return HELD.steps(context)


def pick_residue(context: Context, key: str, source: str = "") -> object:
    """Pick a residue of the molecule."""
    return HELD.pick_residue(context, key, source)


def pick_row(context: Context, key: str, source: str = "") -> object:
    """Pick a row of the table."""
    return HELD.pick_row(context, key, source)


def open_row(context: Context, key: str, open: bool, source: str = "") -> object:
    """Show or hide the rows under a row of the table."""
    return HELD.open_row(context, key, open, source)


def beat(context: Context) -> object:
    """Count one more beat."""
    return HELD.beat(context)


def edit_cell(context: Context, key: str, field: str, value: str, source: str = "") -> object:
    """Hold the text typed in a row of the table."""
    return HELD.edit_cell(context, key, field, value, source)


def set_term(
    context: Context, field: str, value: list[str] | None = None, source: str = ""
) -> object:
    """Keep the terms named out of the equations."""
    return HELD.set_term(context, field, value, source)


def molecule_look(
    context: Context, background: str = "#ffffff", picked: str = "", representation: str = "cartoon"
) -> object:
    """Set the molecule's background, look and picks."""
    return HELD.molecule_look(context, background, picked, representation)


def sample_checked(body: Mapping[str, object]) -> object:
    """Return a sample's file as taken, or raise ``ValueError`` naming the value refused."""
    level, window, tags = body.get("level"), body.get("window"), body.get("tags")
    colour, text = body.get("colour"), body.get("text")
    if not isinstance(level, int) or not 0 <= level <= LEVEL_MOST:
        raise ValueError(f"level: 0 ≤ level ≤ {LEVEL_MOST}, not {level}.")
    if (
        not isinstance(window, list)
        or len(window) != 2
        or not all(isinstance(each, int) for each in window)
        or not 0 <= window[0] <= window[1] <= LEVEL_MOST
    ):
        raise ValueError(f"window: 0 ≤ low ≤ high ≤ {LEVEL_MOST}.")
    if not isinstance(tags, list) or not set(tags) <= set(TAGS):
        raise ValueError("tags: each is pore, salt or protein.")
    if not isinstance(text, str):
        raise ValueError("text: a text.")
    if not isinstance(colour, str) or re.fullmatch("#[0-9a-f]{6}", colour) is None:
        raise ValueError(f"colour: #rrggbb in lower case, not {colour}.")
    return body


def sample_form(context: Context, item: str = "", tool: str = "") -> object:
    """Return a sample's form: a field of each of the five kinds and their values."""
    from nanopnp.core.errors import InvalidValueError
    from nanopnp.gui.workbench.forms import Choice, FormField, FormSection, ServedForm

    project = context.project
    if project is None:
        raise InvalidValueError("No project is open, so no sample can be shown.")
    sample = project.plugin_items.read(SAMPLE, item.partition("/")[2])
    fields = []
    for key, (label, kind, extra) in SAMPLE_FIELDS.items():
        value, default = sample.get(key, SAMPLE_TEMPLATE[key]), SAMPLE_TEMPLATE[key]
        added = dict(extra)
        if kind == "multi":
            added["choices"] = [Choice(value=each, label=label) for each, label in TAGS.items()]
        fields.append(
            FormField(
                id=f"gallery.{key}",
                label=label,
                kind=kind,
                value=value,
                default=default,
                changed=None if value == default else "value",
                resets=True,
                **added,
            )
        )
    return ServedForm(sections=[FormSection(fields=fields)]).model_dump(mode="json")


def sample_set(
    context: Context,
    root: str,
    item: str,
    tool: str,
    field: str | None = None,
    value: object = None,
    reset: bool = False,
    action: str | None = None,
) -> object:
    """Set or reset a value of a sample's file, which the kind's check refuses in a wrong shape."""
    from nanopnp.core.errors import InvalidValueError

    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project. Reload it.")
    key = (field or "").removeprefix("gallery.")
    if key not in SAMPLE_FIELDS:
        raise InvalidValueError(f"A sample has no field named {field}.")
    name = item.partition("/")[2]
    sample = project.plugin_items.read(SAMPLE, name)
    sample[key] = SAMPLE_TEMPLATE[key] if reset else value
    project.plugin_items.write(SAMPLE, name, sample)
    context.named(f"{'Reset' if reset else 'Set'} the {SAMPLE_FIELDS[key][0].lower()} of {name}")
    context.changed(SAMPLE)
    return None


def samples(context: Context) -> object:
    """Return the open project's samples, each with its level and colour, for the tab."""
    project = context.project
    if project is None:
        return []
    found = []
    for name in project.items(SAMPLE):
        sample = project.plugin_items.read(SAMPLE, name)
        found.append({"name": name, "level": sample.get("level"), "colour": sample.get("colour")})
    return found


def register(registrar: Registrar) -> None:
    """Register the gallery through the workbench plugins' door."""
    from nanopnp.core.plugins import PluginKind, PluginSuite

    registrar.written_for(0)
    registrar.workbench_plugin(
        NAME,
        Path(__file__).resolve().parent / FRONT,
        api=0,
        title="Gallery",
        suites=[PluginSuite(NAME, "Gallery", "use", ICON, SAMPLE)],
        kinds=[
            PluginKind(
                SAMPLE,
                "Samples",
                "sample",
                "samples",
                ICON,
                NAME,
                model=sample_checked,
                template=SAMPLE_TEMPLATE,
            )
        ],
        reads={
            "sample-form": sample_form,
            "samples": samples,
            "run": run,
            "field": field,
            "revolved": revolved,
            "marks": marks,
            "cut": cut,
            "plane": plane,
            "outline": outline,
            "chart": chart,
            "molecule": molecule,
            "equations": equations,
            "table": table,
            "opening": opening,
            "long": long,
            "paced": paced,
            "plane-marks": plane_marks,
            "regions": regions,
            "handle-marks": handle_marks,
            "steps": steps,
            "value": value,
            "scales": scales,
        },
        writes={
            "sample-set": sample_set,
            "place": place,
            "move-cut": move_cut,
            "move-vertex": move_vertex,
            "choose-vertex": choose_vertex,
            "insert-vertex": insert_vertex,
            "remove-vertex": remove_vertex,
            "select-vertices": select_vertices,
            "vertex-tool": vertex_tool,
            "widen-outline": widen_outline,
            "switch": switch,
            "clear": clear,
            "reset": reset,
            "pick": pick,
            "move-handle": move_handle,
            "pick-region": pick_region,
            "pick-residue": pick_residue,
            "pick-row": pick_row,
            "edit-cell": edit_cell,
            "set-term": set_term,
            "open-row": open_row,
            "beat": beat,
            "molecule-look": molecule_look,
            "refile": refile,
        },
    )
