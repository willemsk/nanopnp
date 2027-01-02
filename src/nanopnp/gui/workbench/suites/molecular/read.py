"""What a molecular model shows and what is held of it, which each read and write starts from."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.web.molecular import MolecularModel
from nanopnp.gui.web.molview import residues
from nanopnp.gui.workbench.suites.molecular.words import NAME
from nanopnp.gui.workbench.suites.served import ITEM_TOPICS
from nanopnp.structure.protonated import parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.molecular.side import MolecularSide

TOPIC = ITEM_TOPICS["molecular"]
"""The topic a write of a molecular model names; Molecular's forms and views read again on it."""
BACKGROUNDS = {"near-black": "#101114", "white": "#ffffff", "theme": "theme"}
"""The molecule's background for each value of the setting, the theme's followed by the page."""
CHARGES = {"blue-positive": "blue", "red-positive": "red"}
"""The colour a positive charge takes for each value of the setting."""

Key = tuple[str, str]


class _MolecularRead:
    def __init__(self, opened: Opened, side: MolecularSide) -> None:
        self.opened = opened
        self.exposing = side.exposing
        self._side = side

    def model(self, context: Context, item: str) -> MolecularModel:
        """Return the molecular model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("molecular"):
            raise UnknownNameError(f"The project has no molecular model {name}.")
        return MolecularModel(project, name, self.opened.bench.queue)

    def _key(self, model: MolecularModel) -> Key:
        return str(model.project.root), model.name

    def look(self, model: MolecularModel) -> dict[str, Any]:
        """Return what is shown of the model, its colouring the charge where one stands."""
        with self._side.lock:
            held = dict(self._side.looks.get(self._key(model), {}))
        if "colour" not in held:
            held["colour"] = "charge" if model.charged("charge") else "chain"
        for name, value in (
            ("frame", 0),
            ("overlay", False),
            ("clip", False),
            ("find", ""),
            ("fetch", ""),
            ("fetch_source", "rcsb"),
            ("fetch_assembly", None),
        ):
            held.setdefault(name, value)
        held.setdefault("picked", [])
        held.setdefault("background", None)
        held.setdefault("charges", None)
        return held

    def _set_look(self, model: MolecularModel, **values: object) -> None:
        with self._side.lock:
            self._side.looks.setdefault(self._key(model), {}).update(values)

    def edit(self, model: MolecularModel) -> dict[str, Any]:
        """Return Charge edit's edit in hand: residue, kind, state, number, and the variant's."""
        with self._side.lock:
            held = dict(self._side.edits.get(self._key(model), {}))
        held.setdefault("residue", None)
        held.setdefault("kind", "state")
        held.setdefault("state", None)
        held.setdefault("number", None)
        held.setdefault("name", f"{model.name}-variant")
        held.setdefault("copy", False)
        return held

    def dismissed_of(self, model: MolecularModel) -> set[str]:
        """Return the keys of the warnings dismissed on the model."""
        with self._side.lock:
            return set(self._side.dismissed.get(self._key(model), set()))

    def _set_edit(self, model: MolecularModel, **values: object) -> None:
        with self._side.lock:
            self._side.edits.setdefault(self._key(model), {}).update(values)

    def background(self, context: Context, look: dict[str, Any]) -> str:
        """Return the molecule's background: the look's, else the setting's."""
        chosen = look["background"] or self.opened.settings.value("viewer_background")
        return BACKGROUNDS.get(str(chosen), BACKGROUNDS["near-black"])

    def positive(self, context: Context, look: dict[str, Any]) -> Literal["blue", "red"]:
        """Return the colour a positive charge takes: the look's, else the setting's."""
        chosen = look["charges"]
        return context.look.positive if chosen is None else CHARGES[str(chosen)]  # type: ignore[return-value]

    def picked(self, model: MolecularModel, look: dict[str, Any]) -> list[str]:
        """Return the residues drawn selected; every chain's copy while one is edited."""
        keys = [str(each) for each in look["picked"]]
        if not keys or look.get("tool") != "edit":
            return keys
        numbers = {key.partition(":")[2] for key in keys}
        return [key for key, _ in residues(model) if key.partition(":")[2] in numbers]

    def _picked(self, context: Context, shown: MolecularModel, picked: list[str]) -> None:
        self._set_look(shown, picked=picked)
        if picked and self.look(shown).get("tool") == "edit":
            with shown.keyed_once():
                self._as_edit(shown, picked[0])
        context.changed(TOPIC)

    def _as_edit(self, shown: MolecularModel, key: str) -> None:
        # A residue picked is the edit's: the parent residue, as an edit names it.
        named = dict(residues(shown)).get(key)
        if named is not None:
            resname, _, number = named.split(",")[0].partition(" ")
            self._set_edit(shown, residue=f"{parent_residue(resname)} {number}")
