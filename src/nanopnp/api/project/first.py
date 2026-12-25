"""A project's first study, made of one structure file: its three models and the study of them."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.project.folder import ProjectError, ProjectFolder, open_folder
from nanopnp.api.project.inputs import staging
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.project.transfer import importing, model_files
from nanopnp.core.paths import PRESETS_DIR
from nanopnp.io.models import MODEL_KINDS, read_model_file
from nanopnp.structure.orient import chain_group

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project

__all__ = ["FIRST_PHYSICS", "PQR_NO_OUTLINE", "first_study"]

FIRST_PHYSICS = "epnp-ns-nacl"
"""The shipped physics model of a first study: ePNP-NS in NaCl with the published corrections."""

PQR_NO_OUTLINE = (
    "It gives no outline of the pore, so a study of this model needs a continuum model with an "
    "idealised pore or an outline file."
)
"""Why a PQR file makes a molecular model and no study."""

_UNNAMED = "structure"
_NAME_LENGTH = 64


def first_study(project: Project, structure: str | Path, *, name: str | None = None) -> str:
    """Make the first study of a project from a structure file; return the study's name.

    See :meth:`Project.first_study`.
    """
    folder = project._folder
    file = Path(structure).expanduser()
    _refuse_held(folder)
    if file.name.lower().endswith(".pqr"):
        raise ProjectError(
            f"{file.name} is a PQR file. {PQR_NO_OUTLINE} Make a molecular model for the file."
        )
    if not file.is_file():
        raise ProjectError(f"{file} is not a file. It cannot be an input.")
    label = _named_after(file.name) if name is None else name
    group = chain_group(file)
    library = open_folder(PRESETS_DIR)
    preset = read_model_file("physics", library.path("physics", FIRST_PHYSICS))
    with (
        staging(folder, [file, *model_files(preset)]) as copies,
        importing(folder, project.inputs, copies) as importer,
    ):
        # Asked again under the lock: another program may have made an item meanwhile.
        folder.index()
        _refuse_held(folder)
        ProjectRuns(folder).refuse_deleted(label)
        for kind in ("molecular", "continuum", "study"):
            folder.free_name(kind, label)
            importer.changes(folder.path(kind, label))
        source = project.inputs.path_for("molecular", copies.place(file))
        project.models.new("molecular", label)
        # The source and its point group form a case only together: one write.
        project.models.set_values(
            "molecular",
            label,
            {"structure.source.path": source, "structure.symmetry.point_group": group},
        )
        project.models.new("continuum", label)
        physics = Path(importer.copy_model(preset, origin="presets")).stem
        project.studies.new(label, label, label, physics)
    return label


def _refuse_held(folder: ProjectFolder) -> None:
    if any(folder.names(kind) for kind in (*MODEL_KINDS, "study")):
        raise ProjectError(
            "The project already holds a model or a study. A first study is made in a project "
            "that holds neither."
        )


def _named_after(file: str) -> str:
    # A name for any file: less a final .gz and then its suffix, in an item name's letters.
    stem = re.sub(r"\.gz$", "", file, flags=re.IGNORECASE)
    stem = stem.rpartition(".")[0] if "." in stem else stem
    stem = re.sub(r"[^A-Za-z0-9._-]", "-", stem)
    stem = re.sub(r"^[^A-Za-z0-9]+", "", stem)
    return stem[:_NAME_LENGTH] or _UNNAMED
