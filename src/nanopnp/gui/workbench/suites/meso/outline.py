"""The held edit of the outline: its vertices moved, its measure and its seed."""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.geometry.profile import vertices_from_text
from nanopnp.gui.assess import Assessed, AssessFailed, AssessProcess, AssessRequest, Seeded
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.web import meso
from nanopnp.gui.web.builds import MODEL_BLOCKED
from nanopnp.gui.web.meso import MesoModel
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.suites.continuum import TOPIC
from nanopnp.gui.workbench.suites.meso.read import NONE_CHOSEN, ONE_RUN, THREE_KEPT, _MesoRead
from nanopnp.gui.workbench.suites.meso.shown import CHOSEN, LOOK, OUTLINE_TOOLS
from nanopnp.gui.workbench.suites.meso.words import (
    NAME,
    _boxed,
    _case_text,
    _editor,
    _float,
    _index,
    _row,
    _runs,
    _span,
)
from nanopnp.gui.workbench.suites.served import file_changed, project_of
from nanopnp.io.project import STORE_FOLDER

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.meso.side import MesoSide

POLL_S = 0.25
"""How often a measure of the outline, a seed or the deployed charge's drawing is read, in s."""
STALE = "The outline or the model changed while it was being measured. Measure it again."


class _MesoOutline:
    def __init__(self, opened: Opened, side: MesoSide, read: _MesoRead) -> None:
        self.opened = opened
        self._side = side
        self._read = read

    def vertex(
        self, context: Context, root: str, model: str, index: int, r_nm: float, z_nm: float
    ) -> object:
        """Move vertex ``index`` of the held edit to (r, z), and choose it."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        at = _index(editor, index)
        editor.move(at, _float(r_nm, "A vertex's r"), _float(z_nm, "A vertex's z"))
        self._edited(context, shown, at, self._read.held(shown).selected)
        return True

    def pick_vertex(self, context: Context, root: str, model: str, key: str) -> object:
        """Choose the vertex of *Vertices*' row ``key``, as a click on it on the map does."""
        return self.choose(context, root, model, _row(key))

    def edit_vertex(
        self, context: Context, root: str, model: str, key: str, field: str, value: object
    ) -> object:
        """Move the vertex of *Vertices*' row ``key`` to the r or z typed in its cell."""
        if field not in ("r", "z"):
            raise InvalidValueError(f"A vertex's cell is its r or its z, not {field}.")
        shown = self._read.model(context, model)
        editor = _editor(shown)
        index = _index(editor, _row(key))
        r_nm, z_nm = editor.vertices[index]
        typed = _float(value, f"A vertex's {field}")
        return self.vertex(
            context,
            root,
            model,
            index,
            typed if field == "r" else float(r_nm),
            typed if field == "z" else float(z_nm),
        )

    def choose(self, context: Context, root: str, model: str, index: int | None = None) -> object:
        """Choose vertex ``index`` of the held edit, or none."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        at = None if index is None else _index(editor, index)
        self._read.held(shown).choose(at, () if at is None else (at,))
        context.changed(CHOSEN)
        return True

    def select(
        self,
        context: Context,
        root: str,
        model: str,
        index: int | None = None,
        span: bool = False,
        extend: int | None = None,
        box_nm: Sequence[float] | None = None,
        all: bool = False,
    ) -> object:
        """Select vertices of the held edit; with no keyword, clear the selection.

        ``index`` chooses a vertex alone, or with ``span`` selects the run from the chosen
        vertex to it the shorter way round, ties forward. ``extend``, 1 or -1, adds the next
        vertex past the chosen vertex's run forward or back; ``box_nm``, ``[r0, r1, z0, z1]``,
        selects every vertex inside; ``all`` every vertex.
        """
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        held = self._read.held(shown)
        count = len(editor.vertices)
        chosen = held.chosen if held.chosen is not None and held.chosen < count else None
        selected = tuple(index for index in held.selected if index < count)
        if all:
            held.choose(0 if chosen is None else chosen, range(count))
        elif box_nm is not None:
            inside = _boxed(editor, box_nm)
            held.choose(chosen if chosen in inside else (inside[0] if inside else None), inside)
        elif extend is not None:
            if extend not in (1, -1) or isinstance(extend, bool):
                raise InvalidValueError(f"A run is extended by 1 or -1, not {extend}.")
            if chosen is None:
                raise InvalidValueError(NONE_CHOSEN)
            run = next(each for each in _runs(selected, count) if chosen in each)
            added = (run[-1] + 1) % count if extend == 1 else (run[0] - 1) % count
            held.choose(chosen, (*selected, added))
        elif index is not None:
            at = _index(editor, index)
            if span and chosen is not None:
                held.choose(chosen, _span(chosen, at, count))
            else:
                held.choose(at, (at,))
        else:
            held.choose(None)
        context.changed(CHOSEN)
        return True

    def shift(self, context: Context, root: str, model: str, dr_nm: float, dz_nm: float) -> object:
        """Move every selected vertex of the held edit by (dr, dz), as one step."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        held = self._read.held(shown)
        dr, dz = _float(dr_nm, "A step in r"), _float(dz_nm, "A step in z")
        selected = self._read._selected(editor, held)
        editor.replace(
            [
                (r + dr, z + dz) if index in selected else (r, z)
                for index, (r, z) in enumerate(editor.vertices)
            ]
        )
        self._edited(context, shown, held.chosen, selected)
        return True

    def tool(self, context: Context, root: str, model: str, id: str) -> object:
        """Press a tool of Outline's map strip on the held edit's selection."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        if id not in {each for each, _, _ in OUTLINE_TOOLS}:
            named = listed([label for _, label, _ in OUTLINE_TOOLS], "or")
            raise InvalidValueError(f"Outline's tools are {named}, not {id}.")
        with shown.keyed_once():
            reason = self._read._reasons(shown, editor)[id]
            if reason is not None:
                raise InvalidValueError(reason)
            if id == "paste":
                raise InvalidValueError(
                    "Paste vertices needs the clipboard's text. Press Ctrl+V on the Vertices table."
                )
            if id == "select-all":
                return self.select(context, root, model, all=True)
            if id in ("insert", "delete", "undo", "redo"):
                self._step(context, shown, id)
                return True
            self._reshape(context, shown, editor, id)
        return True

    def paste(self, context: Context, root: str, model: str, text: str) -> object:
        """Place the vertices of pasted rows over the selected run, or over the whole loop."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        held = self._read.held(shown)
        rows = vertices_from_text(str(text))
        if not rows:
            raise InvalidValueError("The text has no vertices. Paste rows of r and z in nm.")
        count = len(editor.vertices)
        runs = _runs(tuple(index for index in held.selected if index < count), count)
        if len(runs) > 1:
            raise InvalidValueError(ONE_RUN)
        loop = list(editor.vertices)
        if not runs or len(runs[0]) == count:
            kept: list[tuple[float, float]] = []
            loop = []
        elif runs[0][0] <= runs[0][-1]:
            first, last = runs[0][0], runs[0][-1]
            kept, loop = loop[:first], loop[last + 1 :]
        else:
            # A run across the loop's first vertex: the rows close the loop after the rest.
            kept, loop = loop[runs[0][-1] + 1 : runs[0][0]], []
        placed = [*kept, *rows, *loop]
        if len(placed) < 3:
            raise InvalidValueError(THREE_KEPT)
        editor.replace(placed)
        indices = range(len(kept), len(kept) + len(rows))
        self._edited(context, shown, indices[0], indices)
        return True

    def insert(self, context: Context, root: str, model: str, edge: int) -> object:
        """Insert a vertex at the middle of edge ``edge`` of the held edit, and choose it."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        self._edited(context, shown, editor.insert(_index(editor, edge)))
        return True

    def remove(self, context: Context, root: str, model: str, index: int) -> object:
        """Delete vertex ``index`` of the held edit; a loop of three keeps it."""
        project_of(context, root)
        shown = self._read.model(context, model)
        editor = _editor(shown)
        editor.delete(_index(editor, index))
        self._edited(context, shown, None)
        return True

    def _edited(
        self,
        context: Context,
        model: MesoModel,
        chosen: int | None,
        selected: Sequence[int] | None = None,
    ) -> None:
        # An edit moved: its last measure no longer holds. A write that keeps the vertex count
        # passes the selection it keeps, where the chosen vertex lies; any other selects the
        # chosen vertex alone.
        held = self._read.held(model)
        kept = selected is not None and chosen is not None and chosen in selected
        held.choose(chosen, selected if kept and selected is not None else ())
        held.edits += 1
        if held.assess is None:
            held.assessed = None
        context.changed(LOOK)

    def _outline(self, context: Context, model: MesoModel, verb: str) -> object:
        held = self._read.held(model)
        if verb == "edit":
            model.start_edit()
        elif verb == "seed":
            self._assess(model, None)
        elif verb == "measure":
            self._assess(model, tuple(_editor(model).vertices))
        elif verb == "discard":
            model.drop_edit()
        else:
            name = held.name.strip() or f"{model.name}-edit"
            model.save_edit(name)
            held.assessed, held.name = None, ""
            held.choose(None)
            held.edits += 1
            file_changed(context, TOPIC)
            context.changed(LOOK)
            return {"select": f"continuum/{name}"}
        if verb in ("edit", "discard"):
            held.assessed = None
            held.choose(None)
            held.edits += 1
        # A held edit holds the model's build, which every continuum form says.
        context.changed(TOPIC)
        context.changed(LOOK)
        return True

    def _step(self, context: Context, model: MesoModel, verb: str) -> None:
        editor = _editor(model)
        held = self._read.held(model)
        chosen = held.chosen
        if verb in ("insert", "delete"):
            if chosen is None:
                raise InvalidValueError(NONE_CHOSEN)
            at = _index(editor, chosen)
            if verb == "insert":
                self._edited(context, model, editor.insert(at))
                return
            selected = self._read._selected(editor, held)
            if len(editor.vertices) - len(selected) < 3:
                raise InvalidValueError(THREE_KEPT)
            editor.replace(
                [vertex for index, vertex in enumerate(editor.vertices) if index not in selected]
            )
            self._edited(context, model, None)
            return
        # Undo and Redo here run the project's history, as Ctrl+Z does: the last edit may be
        # another model's or another suite's.
        history = self.opened.history()
        step = None
        if history is not None:
            step = (history.undo if verb == "undo" else history.redo)(self.opened, context)
        if step is None:
            raise InvalidValueError(f"There is no edit to {verb}.")
        context.changed(LOOK)

    def _reshape(
        self,
        context: Context,
        model: MesoModel,
        editor: ProfileEditor,
        id: str,
    ) -> None:
        # Smooth, snap or align the selected vertices: one write, one step of the history.
        # The contour module loads shapely and scikit-image, which the server's import must not
        # load (VER-43), so it is imported here.
        import numpy as np

        from nanopnp.geometry.contour import smooth_vertices, snap_to_lines

        held = self._read.held(model)
        selected = self._read._selected(editor, held)
        loop = np.asarray(editor.vertices, dtype=np.float64)
        if id == "smooth":
            loop = smooth_vertices(loop, selected)
        elif id == "snap":
            lines = meso.isolevel_lines(model)
            if isinstance(lines, str):
                raise InvalidValueError(lines)
            loop[list(selected)] = snap_to_lines(loop[list(selected)], lines)
        else:
            chosen = held.chosen if held.chosen is not None else selected[0]
            axis = 0 if id == "align-r" else 1
            loop[list(selected), axis] = loop[chosen, axis]
        editor.replace([(float(r), float(z)) for r, z in loop])
        self._edited(context, model, held.chosen, selected)

    def _assess(self, model: MesoModel, vertices: tuple[tuple[float, float], ...] | None) -> None:
        held = self._read.held(model)
        if held.assess is not None:
            raise InvalidValueError("A measurement of the outline is running. Wait for its result.")
        case = model.case()
        if case is None:
            raise InvalidValueError(f"{MODEL_BLOCKED}, so the outline cannot be measured.")
        folder = Path(tempfile.mkdtemp(prefix="nanopnp-assess-"))
        written = folder / f"{model.name}.case.yaml"
        written.write_text(case.dumps(), encoding="utf-8")
        process = AssessProcess(
            AssessRequest(
                case=str(written),
                store=str(model.project.root / STORE_FOLDER),
                vertices=vertices,
            )
        )
        process.start()
        held.assess, held.folder, held.assessed = process, folder, None
        held.measuring, held.judged = held.edits, _case_text(model)
        self._watch_assess(*self._read._key(model))

    def _watch_assess(self, root: str, name: str) -> None:
        self.opened.later(
            (NAME, "assess", root, name), POLL_S, lambda: self._poll_assess(root, name)
        )

    def _poll_assess(self, root: str, name: str) -> tuple[str, ...]:
        with self._side.lock:
            held = self._side.kept.get((root, name))
        process = None if held is None else held.assess
        if held is None or process is None:
            return ()
        ended = not process.running
        traced: tuple[str, ...] = ()
        for event in process.drain():
            if isinstance(event, Assessed):
                # A measure of a loop the edit has since left marks places the outline lacks.
                held.assessed = event.assessment if held.edits == held.measuring else STALE
                model = self._opened_model(root, name)
                now = held.judged if model is None else _case_text(model)
                if now != held.judged:
                    held.assessed, held.judged = STALE, now
            elif isinstance(event, Seeded):
                model = self._opened_model(root, name)
                seed = event.seed
                if model is not None:
                    traced = self._traced(model, seed.vertices, seed.digest, seed.name)
                held.assessed = seed.assessment
                held.choose(None)
            elif isinstance(event, AssessFailed):
                held.assessed = event.message
            ended = True
        if not ended:
            self._watch_assess(root, name)
            return ()
        if held.assessed is None:
            held.assessed = "The measurement ended without a result. Measure the outline again."
        held.assess = None
        if held.folder is not None:
            shutil.rmtree(held.folder, ignore_errors=True)
            held.folder = None
        return tuple(dict.fromkeys((TOPIC, LOOK, *traced)))

    def _traced(
        self, model: MesoModel, vertices: Sequence[tuple[float, float]], digest: str, name: str
    ) -> tuple[str, ...]:
        # A seed replaces the outline outside any write: the history keeps it as a step of its
        # own, so that an earlier outline step is never undone over the traced loop. Answers the
        # topics it changed.
        editor = ProfileEditor.from_seed(vertices, digest=digest, name=name)
        history = self.opened.history()
        if history is None:
            model.hold_edit(editor)
            return ()
        context = Context(project=model.project)
        with history.recording(context, label="Outline traced"):
            model.hold_edit(editor)
            context.changed(TOPIC)
            context.changed(LOOK)
        return tuple(context.topics)

    def _opened_model(self, root: str, name: str) -> MesoModel | None:
        project = self.opened.project
        if project is None or str(project.root) != root or name not in project.items("continuum"):
            return None
        return MesoModel(project, name, self.opened.bench.queue)
