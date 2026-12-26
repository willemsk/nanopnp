"""A continuum model in the workbench: the protein geometry, the region and the mesh it builds."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar, cast

from nanopnp.api.project import BUILD_UPTO, own_outline
from nanopnp.core.errors import InvalidValueError
from nanopnp.geometry.profile import PAYLOAD_NAME as PROFILE_PAYLOAD
from nanopnp.geometry.profile import PoreProfile, load_profile
from nanopnp.gui.geometry import EditorState, ProfileEditor
from nanopnp.gui.web.builds import BuiltModel
from nanopnp.io.case import PROFILE_FORMAT
from nanopnp.io.models import ModelKind
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.mesh.quality import QUALITY_FLOOR
from nanopnp.mesh.sizing import case_sizes
from nanopnp.plot.data import DOMAIN_ORDER

__all__ = [
    "DOMAIN_FIELDS",
    "GLOBAL",
    "IDEALISED_FIXED",
    "IDEALISED_PARTS",
    "OUTLINE_STAGES",
    "OUTLINE_WALK",
    "PART_ROWS",
    "PORE_RADIUS",
    "STAGES",
    "SUPPLIED",
    "TOOL_STAGES",
    "WALL",
    "ContinuumModel",
    "held_edits",
    "hold_edits",
    "move_edits",
]

STAGES: tuple[str, ...] = ("density", "symmetry", "contour", "region", "mesh")
"""The stages a continuum model is built of, in the order the walk runs them."""

PORE_RADIUS = "geometry.pore.radius_nm"
OUTLINE_STAGES = ("geometry.density.", "geometry.contour.")
"""The values of stages 2 to 4, which a supplied outline leaves unread."""
OUTLINE_WALK = ("density", "symmetry", "contour")
"""Stages 2 to 4, which draw the outline from the structure: a supplied one runs none."""
GLOBAL = "numerics.mesh.maxh_nm"
WALL = "numerics.mesh.wall_h_nm"
PART_ROWS: tuple[tuple[str, str, str, str | None], ...] = (
    ("protein", "Domains", "numerics.mesh.sizes.protein_nm", "protein_nm"),
    ("electrolyte", "Domains", "numerics.mesh.sizes.electrolyte_nm", "electrolyte_nm"),
    ("membrane", "Domains", GLOBAL, "global_nm"),
    ("wall", "Boundaries", WALL, None),
    ("arc", "Boundaries", "numerics.mesh.sizes.arc_nm", "arc_nm"),
    ("axis", "Boundaries", "numerics.mesh.sizes.axis_in_pore_nm", "axis_in_pore_nm"),
    ("global", "", GLOBAL, "global_nm"),
)
"""The Mesh tool's parts: the part, its group, the case path that sizes it, and its row of the
default sizes, which ``SizeTable`` names; the wall's size is ``auto`` or typed."""
IDEALISED_PARTS = frozenset({"membrane", "wall", "global"})
"""The parts an idealised pore's mesh sizes: its global size and its wall's. A typed
``numerics.mesh.sizes`` entry is refused beside ``geometry.pore``, so none of those rows is one."""
IDEALISED_FIXED = frozenset({"geometry.membrane.centre_z_nm", "numerics.mesh.backend"})
"""The values an idealised pore refuses away from their defaults: it sits at 0, meshed by netgen."""
DOMAIN_FIELDS: dict[str, tuple[str, ...]] = {
    "protein": ("charge.exclusion_offset_nm",),
    "exclusion": ("charge.exclusion_offset_nm",),
    "membrane": ("geometry.membrane.thickness_nm", "geometry.membrane.centre_z_nm"),
    "electrolyte": ("geometry.reservoir.radius_nm", PORE_RADIUS),
}
"""The Region tool's values each domain picked shows."""
TOOL_STAGES = {
    "density": "symmetry",
    "outline": "contour",
    "region": "region",
    "mesh": "mesh",
}
"""The stage each tool of a continuum model builds to."""
SUPPLIED = {
    "geometry.pore": "declares an idealised pore",
    "inputs.profile": "supplies its outline",
    "inputs.mesh": "supplies its mesh",
}
"""What a model that draws its own pore says of it, by the value that declares it."""
EDIT_HELD = (
    "Save the edited outline or discard it first, in Meso \u203a Outline: a build reads the "
    "model's file."
)
"""Why a build waits while a hand edit of the outline is held."""


# A hand edit of each model's outline, kept for the server's life until it is saved or dropped.
_EDITS: dict[tuple[Path, str], ProfileEditor] = {}


def held_edits(root: Path) -> dict[str, object]:
    """Return each continuum model's outline edit held in a project, frozen, by the model's name."""
    return {name: editor.state() for (where, name), editor in list(_EDITS.items()) if where == root}


def hold_edits(root: Path, states: Mapping[str, object | None]) -> None:
    """Set each named model's outline edit to a frozen state; None drops it."""
    for name, state in states.items():
        if state is None:
            _EDITS.pop((root, name), None)
            continue
        # The history hands back only what :func:`held_edits` gave it.
        frozen = cast("EditorState", state)
        editor = _EDITS.get((root, name))
        if editor is None:
            _EDITS[(root, name)] = ProfileEditor.from_state(frozen)
        else:
            editor.restore(frozen)


def move_edits(root: Path, name: str, new: str | None) -> None:
    """Hold a continuum model's outline edit under its new name, or with None drop it."""
    found = _EDITS.pop((root, name), None)
    if found is not None and new is not None:
        _EDITS[(root, new)] = found


def forget_edits(root: Path) -> None:
    """Drop every outline edit held for a project."""
    # A copy: a read in another thread may hold a new model's edits meanwhile.
    for key in [key for key in list(_EDITS) if key[0] == root]:
        _EDITS.pop(key, None)


@dataclass
class ContinuumModel(BuiltModel):
    """One continuum model of a project: each stage's state, its build and what it built."""

    kind: ClassVar[ModelKind] = "continuum"
    stages: ClassVar[tuple[str, ...]] = STAGES
    upto: ClassVar[str] = BUILD_UPTO["continuum"]

    def own_outline(self) -> str | None:
        """Return the value with which the model draws its own pore, or None where it has none."""
        return self._once("own_outline", lambda: own_outline(self.body()))

    def own_walk(self) -> tuple[str, ...]:
        """Return the model's own stages its build walks.

        A supplied pore, outline or mesh runs no stage 2 to 4, even where its case is refused
        and the walk falls back to every stage.
        """
        walked = self.walked()
        if self.own_outline() is None:
            return walked
        return tuple(stage for stage in walked if stage not in OUTLINE_WALK)

    def status(self) -> str:
        """Return what the model is built over, in a sentence."""
        supplied = self.own_outline()
        if supplied is not None:
            return f"This model {SUPPLIED[supplied]}, so it reads no molecular model."
        if (molecular := self.molecular()) is not None:
            return f"Built over molecular model {molecular}, outside any study."
        return "The project holds no molecular model for this model to be built over."

    def build_held(self) -> str | None:
        """Return why the model's build waits, a hand edit of its outline held, or None."""
        return None if self.editor() is None else EDIT_HELD

    def unbuilt(self, tool: str) -> str | None:
        """Return why a tool's stage does not run for this model, its state's word, or None."""
        stage = TOOL_STAGES.get(tool)
        if stage is None or self.case() is None or stage in self.own_walk():
            return None
        return "outline supplied" if self.own_outline() == "inputs.profile" else "supplied"

    def held(self, path: str) -> bool:
        """Return whether a value is shown but not set: unread by the walk, or fixed by the pore.

        A supplied outline runs no stage 2 to 4, so their values are unread; an idealised pore
        refuses a centre or a mesher of its own.
        """
        unread = path.startswith(OUTLINE_STAGES) and "contour" not in self.own_walk()
        return unread or (path in IDEALISED_FIXED and self.own_outline() == "geometry.pore")

    def domains(self) -> list[str]:
        """Return the domains the model's region holds, the smallest first."""
        case = self.case()
        named = list(DOMAIN_ORDER)
        if self.own_outline() == "geometry.pore":
            named.remove("protein")
        if case is None or case.charge is None or not case.charge.exclusion_offset_nm:
            named.remove("exclusion")
        return named

    def used(self) -> set[str]:
        """Return the parts this model's mesh is sized by: none for a supplied mesh."""
        supplied = self.own_outline()
        if supplied == "inputs.mesh":
            return set()
        if supplied == "geometry.pore":
            return set(IDEALISED_PARTS)
        return {row[0] for row in PART_ROWS}

    def scale(self) -> float:
        """Return the size scale the mesh's sizes are multiplied by."""
        case = self.case()
        return case.numerics.mesh.size_scale if case is not None else 1.0

    def part_sizes(self) -> dict[str, tuple[float | None, str]]:
        """Return each part's base size in nm and where it comes from: typed, table or auto."""
        case = self.case()
        if case is None:
            return {}
        mesh = case.numerics.mesh
        base = case_sizes(case)
        typed: dict[str, float | None] = {GLOBAL: mesh.maxh_nm}
        typed |= {f"numerics.mesh.sizes.{k}": v for k, v in mesh.sizes.model_dump().items()}
        found: dict[str, tuple[float | None, str]] = {}
        for part, _, path, row in PART_ROWS:
            if row is None:
                wall = mesh.wall_h_nm
                found[part] = (None, "auto") if wall == "auto" else (float(wall), "typed")
            elif part == "membrane":
                found[part] = (base.global_nm, "global")
            else:
                source = "typed" if typed.get(path) is not None else "default"
                found[part] = (getattr(base, row), source)
        return found

    def built_table(self) -> dict[str, float]:
        """Return the scaled sizes the built mesh used, by ``SizeTable`` row, or {} unbuilt.

        The store holds the mesh only while its key matches the model's values now.
        """
        held = self.artefacts()
        if "mesh" not in held:
            return {}
        table = _mapping(_mapping(held["mesh"].parameters.get("sizing")).get("table"))
        return {k: float(v) for k, v in table.items() if isinstance(v, int | float)}

    def next_table(self) -> dict[str, float]:
        """Return the scaled sizes the next build uses, from the library's table."""
        case = self.case()
        if case is None:
            return {}
        return {
            k: float(v)
            for k, v in case_sizes(case).scaled(self.scale()).summary().items()
            if isinstance(v, int | float)
        }

    def built_wall_nm(self) -> float | None:
        """Return the wall size the built mesh used, scaled, or None unbuilt."""
        held = self.artefacts()
        if "mesh" not in held:
            return None
        sizing = _mapping(held["mesh"].parameters.get("sizing"))
        value = _mapping(sizing.get("wall")).get("wall_h_nm")
        return float(value) if isinstance(value, int | float) else None

    def gate(self) -> tuple[object, object, object] | None:
        """Return the built mesh's least SICN, least gamma and the gate's floor, or None unbuilt.

        A stored mesh passed its gate: stage 6 refuses one below the floor it records.
        """
        held = self.artefacts()
        if "mesh" not in held:
            return None
        quality = _mapping(held["mesh"].summary.get("quality"))
        return (
            quality.get("min_sicn"),
            quality.get("min_gamma"),
            quality.get("floor", QUALITY_FLOOR),
        )

    def readout(self, tool: str) -> list[tuple[str, object, str | None]]:
        """Return the built figures a tool shows: each name, value and unit, None for a count."""
        held = self.artefacts()
        rows: list[tuple[str, object, str | None]] = []
        if tool == "region" and "region" in held:
            areas = _mapping(held["region"].summary.get("face_areas_nm2"))
            rows += [(f"Area, {name}", area, "nm²") for name, area in areas.items()]
        elif tool == "mesh" and "mesh" in held:
            summary = held["mesh"].summary
            quality = _mapping(summary.get("quality"))
            rows.append(("Elements", summary.get("elements", "?"), None))
            rows.append(("Least SICN", quality.get("min_sicn"), "dimensionless"))
            rows.append(("Least gamma", quality.get("min_gamma"), "dimensionless"))
        return rows

    def molecular(self) -> str | None:
        """Return the molecular model the model is built over, or None where it reads none."""
        if self.own_outline() is not None:
            return None
        return self.project.models.molecular_for(self.name)

    def pair(self, molecular: str | None) -> None:
        """Build the model over a molecular model from now on; None returns to the default one.

        Raises
        ------
        ProjectError
            If the project holds no such molecular model.
        """
        self.project.models.set_built_with(self.name, molecular)

    def profile(self) -> Path | None:
        """Return the outline file the model supplies as ``inputs.profile``, or None."""
        case = self.case()
        if case is None or case.inputs.profile is None or case.inputs.profile.path is None:
            return None
        return Path(case.inputs.profile.path)

    def outline(self) -> PoreProfile | None:
        """Return the outline an edit starts from: stage 4's as built, else the supplied one."""
        held = self.artefacts()
        if "contour" in held:
            return load_profile(held["contour"].payload[PROFILE_PAYLOAD])
        path = self.profile()
        if path is None or not path.is_file():
            return None
        return load_profile(path)

    def editor(self) -> ProfileEditor | None:
        """Return the hand edit of the model's outline held now, or None."""
        return _EDITS.get((self.project.root, self.name))

    def start_edit(self) -> ProfileEditor:
        """Start a hand edit of the model's outline, or return the one held.

        Raises
        ------
        InvalidValueError
            If the model has no outline to edit: none built, none supplied.
        """
        key = (self.project.root, self.name)
        if key not in _EDITS:
            outline = self.outline()
            if outline is None:
                raise InvalidValueError(
                    f"The continuum model {self.name} has no outline to edit. Build its geometry, "
                    "or supply an outline as inputs.profile.",
                    case_paths=("inputs.profile",),
                )
            _EDITS[key] = ProfileEditor.from_profile(outline)
        return _EDITS[key]

    def hold_edit(self, editor: ProfileEditor) -> None:
        """Hold an edit started elsewhere, as from a seed of a refused loop."""
        _EDITS[(self.project.root, self.name)] = editor

    def drop_edit(self) -> None:
        """Forget the hand edit held, unsaved."""
        _EDITS.pop((self.project.root, self.name), None)

    def save_edit(self, name: str) -> Path:
        """Save the hand edit as a new continuum model that supplies it; return the model's file.

        The outline is written to the project's inputs, named by its digest; the new model is
        this one's values with the outline as ``inputs.profile`` and stages 2 to 4's values
        removed, so a study runs it with its molecular model's structure and charge.

        Raises
        ------
        InvalidValueError
            If no edit is held, the loop would not load, or the new model is refused.
        """
        editor = self.editor()
        if editor is None:
            raise InvalidValueError(f"The continuum model {self.name} holds no edit to save.")
        folder = self.project.root / INPUTS_FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        held = {path.name for path in folder.iterdir()}
        written = editor.save(folder)
        value = {"path": self.project.inputs.path_for(self.kind, written), "format": PROFILE_FORMAT}
        try:
            location = self.project.models.derive(
                "continuum",
                self.name,
                name,
                {"inputs.profile": value, "geometry.density": None, "geometry.contour": None},
            )
        except Exception:
            # The outline is named by its digest, so a file the folder held before is another
            # model's and stays.
            if written.name not in held:
                written.unlink(missing_ok=True)
            raise
        self.drop_edit()
        return location


def _mapping(value: object) -> dict[str, Any]:
    return dict(value) if isinstance(value, dict) else {}
