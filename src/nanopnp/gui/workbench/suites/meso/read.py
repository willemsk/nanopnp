"""What a model shows in Meso and what is held of it, which each read and write starts from."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.assess import Assessment, AssessProcess
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.render import RenderStep
from nanopnp.gui.web import meso
from nanopnp.gui.web.meso import MesoLook, MesoModel
from nanopnp.gui.web.plane import IMAGES, STAGE_THREE
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.suites.meso.words import _case_text, _runs

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.meso.side import MesoSide

LayerName = Literal["lattice", "deployed", "dielectric"]
NONE_CHOSEN = "Choose a vertex on the map first."
FEWER_THAN_TWO = "Select more than one vertex."
ONE_RUN = "Select one run to paste over."
THREE_KEPT = "An outline needs at least three vertices."

Key = tuple[str, str]


# ``edits`` counts the held edit's changes, and ``measuring`` the count a running measure was
# started at: an answer for a loop the edit has left is stale. ``judged`` is the case measured.
@dataclass
class _Held:
    tool: str = "density"
    images: dict[str, str] = field(default_factory=dict)
    residue: str = ""
    subunit: bool = False
    overlay: meso.Overlay = field(default_factory=meso.Overlay)
    layer: LayerName = "lattice"
    spans: dict[str, float | None] = field(default_factory=dict)
    point: tuple[float, float] | None = None
    charge_point: tuple[float, float] | None = None
    linked: bool = True
    chosen: int | None = None
    selected: tuple[int, ...] = ()
    assess: AssessProcess | None = None
    folder: Path | None = None
    assessed: Assessment | str | None = None
    edits: int = 0
    measuring: int = 0
    judged: str = ""
    name: str = ""
    drawing: str | None = None
    drawing_step: RenderStep | None = None

    def choose(self, chosen: int | None, selected: Sequence[int] = ()) -> None:
        """Hold ``chosen`` and the vertices ``selected`` with it; none chosen selects none."""
        self.chosen = chosen
        self.selected = () if chosen is None else tuple(sorted({*selected, chosen}))


class _MesoRead:
    def __init__(self, opened: Opened, side: MesoSide) -> None:
        self.opened = opened
        self._side = side

    def model(self, context: Context, item: str) -> MesoModel:
        """Return the continuum model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix("continuum/")
        if name not in project.items("continuum"):
            raise UnknownNameError(f"The project has no continuum model {name}.")
        return MesoModel(project, name, self.opened.bench.queue)

    def _key(self, model: MesoModel) -> Key:
        return str(model.project.root), model.name

    def held(self, model: MesoModel) -> _Held:
        """Return what is held of the model, made where none is."""
        with self._side.lock:
            return self._side.kept.setdefault(self._key(model), _Held())

    def look(self, context: Context, model: MesoModel, tool: str | None = None) -> MesoLook:
        """Return what the views show of the model, or a form of ``tool`` shows of it."""
        held = self.held(model)
        held.overlay.held(model)
        if held.assess is None and held.assessed is not None and _case_text(model) != held.judged:
            # A verdict is of one case: a change of it, here, in Molecular or by an undo, ends it.
            held.assessed = None
        shown = held.tool if tool is None else tool
        image = held.images.get(shown, "")
        pictures = STAGE_THREE if shown == "outline" else IMAGES
        # A measure's failures are places on the edited outline, which Outline's map alone draws.
        measured = (
            held.assessed if shown == "outline" and isinstance(held.assessed, Assessment) else None
        )
        return MesoLook(
            tool=shown,
            image=image if image in pictures else "",
            residue=held.residue,
            positive=context.look.positive,
            subunit=held.subunit,
            overlay=held.overlay.drawn(),
            layer=held.layer,
            span=held.spans.get(held.layer),
            point=held.point,
            probe=held.charge_point,
            measured=tuple(
                failure.refusal() for failure in (() if measured is None else measured.failures)
            ),
        )

    def _selected(self, editor: ProfileEditor, held: _Held) -> tuple[int, ...]:
        count = len(editor.vertices)
        selected = tuple(index for index in held.selected if index < count)
        if not selected:
            raise InvalidValueError(NONE_CHOSEN)
        return selected

    def _reasons(self, model: MesoModel, editor: ProfileEditor) -> dict[str, str | None]:
        # Why each of Outline's strip tools cannot act on the held edit, None where it can.
        held = self.held(model)
        count = len(editor.vertices)
        chosen = held.chosen if held.chosen is not None and held.chosen < count else None
        selected = tuple(index for index in held.selected if index < count)
        none = None if selected else NONE_CHOSEN
        history = self.opened.history()
        steps = (
            (False, False)
            if history is None
            else (history.next_undo() is not None, history.next_redo() is not None)
        )
        snap = none
        if snap is None:
            lines = meso.isolevel_lines(model)
            snap = lines if isinstance(lines, str) else None
        align = none or (None if len(selected) > 1 else FEWER_THAN_TWO)
        return {
            "insert": None if chosen is not None else NONE_CHOSEN,
            "delete": none or (THREE_KEPT if count - len(selected) < 3 else None),
            "select-all": None,
            "smooth": none,
            "snap": snap,
            "align-r": align,
            "align-z": align,
            "paste": ONE_RUN if len(_runs(selected, count)) > 1 else None,
            "undo": None if steps[0] else "Nothing to undo.",
            "redo": None if steps[1] else "Nothing to redo.",
        }
