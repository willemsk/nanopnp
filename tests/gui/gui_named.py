"""What each suite's side holds by an item's name, found by a walk of its dictionaries (VER-126)."""

from __future__ import annotations

import sys
from collections.abc import Iterator, Mapping
from pathlib import Path
from types import ModuleType
from typing import Any

from nanopnp.gui.web import builds, continuum, meso, molecular, physics
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.analysis import AnalysisSide
from nanopnp.gui.workbench.suites.continuum import ContinuumSide
from nanopnp.gui.workbench.suites.library import LibrarySide
from nanopnp.gui.workbench.suites.library import _Shown as Shown
from nanopnp.gui.workbench.suites.meso import MesoSide
from nanopnp.gui.workbench.suites.molecular import MolecularSide
from nanopnp.gui.workbench.suites.physics import PhysicsSide
from nanopnp.gui.workbench.suites.study import StudySide

SUITES = "nanopnp.gui.workbench.suites."
"""What the address of each suite's module or package starts with."""

TAB = "one"
"""The browser tab a value held by tab is held for."""

KEYED: dict[type, dict[str, frozenset[str]]] = {
    MolecularSide: {"molecular": frozenset({"looks", "edits", "dismissed"})},
    ContinuumSide: {
        "continuum": frozenset(
            {"domain", "part", "colour", "bands", "element", "edgeless", "probes"}
        )
    },
    MesoSide: {"continuum": frozenset({"kept"})},
    PhysicsSide: {"physics": frozenset({"shown_in", "picked", "meshed"})},
    StudySide: {"study": frozenset({"kept"})},
    LibrarySide: {},
    AnalysisSide: {},
}
"""Each side's dictionaries and sets keyed by an item's name, by the item's kind."""
OTHERWISE: dict[type, frozenset[str]] = {
    LibrarySide: frozenset({"_shown"}),
    AnalysisSide: frozenset({"unfolded", "scrubbed", "columns"}),
}
"""Those keyed otherwise: the Library's values name an item, Analysis's keys a run or a group."""
BY_TAB = frozenset({"shown_in", "picked", "meshed"})
"""Those whose key starts with the browser tab."""


class Named:
    """One side of each suite over ``opened``, and what is held there by an item's name."""

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.sides: dict[type, Any] = {kind: kind(opened) for kind in KEYED}
        # A value held by a name in a dictionary no list here names is one no write forgets.
        for kind, side in self.sides.items():
            held = {name for name, value in vars(side).items() if isinstance(value, dict | set)}
            listed = frozenset().union(*KEYED[kind].values(), OTHERWISE.get(kind, frozenset()))
            assert held == listed, f"{kind.__name__} holds {held ^ listed}, which none forgets"
            parts = held_by_parts(side)
            assert not parts, f"{kind.__name__}'s parts hold {parts}, which none forgets"

    def _tables(self, kind: str) -> Iterator[tuple[str, Any]]:
        for each, by_kind in KEYED.items():
            for name in by_kind.get(kind, ()):
                yield f"{each.__name__}.{name}", getattr(self.sides[each], name)

    def _server(self, root: Path, kind: str, name: str) -> Mapping[str, tuple[Any, Any]]:
        """Return each table that ``gui.web`` holds by a model's name, with the model's key."""
        slot: dict[str, tuple[Any, Any]] = (
            {} if kind == "study" else {"builds": (builds._MODELS, (root, kind, name))}
        )
        drafts: dict[str, dict[str, tuple[Any, Any]]] = {
            "molecular": {
                "drafts": (molecular._DRAFTS, (root, name)),
                "staged": (molecular._STAGED, (root, name)),
            },
            "continuum": {"edits": (continuum._EDITS, (root, name))},
            "physics": {"chosen": (physics._CHOSEN, (root, name))},
        }
        return {**slot, **drafts.get(kind, {})}

    def fill(self, root: Path, kind: str, name: str) -> set[str]:
        """Hold a value in every place that keeps one for the item; return the places' names."""
        for where, table in self._tables(kind):
            key: tuple[str, ...] = (str(root), name)
            if where.partition(".")[2] in BY_TAB and where.startswith("PhysicsSide"):
                key = (TAB, *key)
            if isinstance(table, set):
                table.add(key)
            else:
                table[key] = _value(where)
        for where, (table, key) in self._server(root, kind, name).items():
            table[key] = builds._Held() if where == "builds" else _value(where)
        shown = self._shown(root)
        if kind == "study":
            shown.study = name
            self.sides[PhysicsSide].shown_in[TAB, str(root), "shown-in-it"] = name
        else:
            shown.picked = f"project/{kind}/{name}"
            shown.unticked |= {f"{kind}/{name}", f"{kind}/{name}|charge.ph"}
        return self.held(root, kind, name)

    def held(self, root: Path, kind: str, name: str) -> set[str]:
        """Return each place that holds a value for the item."""
        found = {
            where
            for where, table in self._tables(kind)
            if any(key[-2:] == (str(root), name) for key in table)
        }
        found |= {
            where for where, (table, key) in self._server(root, kind, name).items() if key in table
        }
        shown = self._shown(root)
        if kind == "study":
            values = self.sides[PhysicsSide].shown_in.values()
            found |= {"Library.study"} if shown.study == name else set()
            found |= {"Physics.shown_in"} if name in values else set()
            return found
        found |= {"Library.picked"} if shown.picked == f"project/{kind}/{name}" else set()
        ticks = {each for each in shown.unticked if each.partition("|")[0] == f"{kind}/{name}"}
        return found | {f"Library.unticked:{each.partition('|')[2]}" for each in ticks}

    def fill_results(self, root: Path) -> None:
        """Hold a value in each of Analysis's places, which are keyed by a run or a group."""
        side, key = self.sides[AnalysisSide], (str(root), "held")
        side.unfolded.add(key)
        side.scrubbed[key] = 1
        side.columns[key] = {}

    def of_folder(self, root: Path) -> set[str]:
        """Return each table, of the suites and of ``gui.web``, with a key that names the folder."""
        tables: dict[str, Any] = {
            f"{kind.__name__}.{name}": table
            for kind, side in self.sides.items()
            for name, table in vars(side).items()
            if isinstance(table, dict | set)
        }
        for module in (builds, continuum, meso, molecular, physics):
            for part in _with_parts(module):
                for name, table in vars(part).items():
                    if isinstance(table, dict) and name.isupper():
                        tables[f"{part.__name__}.{name}"] = table
        return {
            where
            for where, table in tables.items()
            if any(isinstance(key, tuple) and _in_folder(key, root) for key in table)
        }

    def _shown(self, root: Path) -> Any:  # noqa: ANN401 - the Library's own record of a tab
        return self.sides[LibrarySide]._shown.setdefault((root, TAB), Shown())


def _with_parts(module: ModuleType) -> list[ModuleType]:
    # A package exports only the tables that a file outside takes, and each part holds its own.
    inside = f"{module.__name__}."
    return [module, *(part for name, part in list(sys.modules.items()) if name.startswith(inside))]


def held_by_parts(side: object) -> set[str]:
    """Return each dictionary and set that a part of ``side`` holds, as ``<part's class>.<name>``.

    A part is a value of the side, or of another part, whose class lies in the side's own package,
    by itself or in a list or a tuple. A slot is read as an attribute is.
    """
    package = SUITES + type(side).__module__.removeprefix(SUITES).partition(".")[0]
    seen, waiting, found = {id(side)}, [side], set[str]()
    while waiting:
        holder = waiting.pop()
        for name, value in _attributes(holder).items():
            if isinstance(value, dict | set) and holder is not side:
                found.add(f"{type(holder).__name__}.{name}")
            for each in value if isinstance(value, list | tuple) else (value,):
                module = type(each).__module__
                inside = module == package or module.startswith(f"{package}.")
                if inside and id(each) not in seen:
                    seen.add(id(each))
                    waiting.append(each)
    return found


def _attributes(holder: object) -> dict[str, object]:
    slots = {
        name
        for each in type(holder).__mro__
        for name in vars(each).get("__slots__", ())
        if not name.startswith("__") and hasattr(holder, name)
    }
    return {name: getattr(holder, name) for name in slots} | getattr(holder, "__dict__", {})


def _in_folder(key: tuple[Any, ...], root: Path) -> bool:
    return any(
        part == str(root) or (isinstance(part, Path) and root in (part, *part.parents))
        for part in key
    )


def _value(where: str) -> Any:  # noqa: ANN401 - a stand-in for what the place holds
    from nanopnp.gui.workbench.suites.meso import _Held

    return _Held() if where == "MesoSide.kept" else object()
