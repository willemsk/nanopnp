"""The key of a study as a user agreed to a run of it, which its solving process compares."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.case import Case
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import content_hash, file_hash
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.runs import read_record
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import input_files
from nanopnp.sweep.plan import SweepPlanError, read_plan

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.solver import RunRequest

__all__ = ["StudyChangedError", "agreed_key", "agreed_request", "agreed_study", "check_agreed"]

_AGREED_SCHEMA = "nanopnp/agreed/v0.11"


class StudyChangedError(InvalidValueError):
    """A study is not what it was when its run was agreed to, so nothing is solved."""

    rule = ("FR-56",)


def agreed_key(case: Case) -> str:
    """Return the key of what a run of ``case`` solves: its values and its input files' bytes.

    It does not depend on what the store holds, so a run of another study leaves it.

    Raises
    ------
    NanopnpError
        If the case cannot be resolved.
    FileNotFoundError
        If an input file is gone.
    """
    resolved = resolve(case, base=case.source.base)
    files = input_files(resolved, None)
    return content_hash(
        _AGREED_SCHEMA,
        {"case": CaseArtefact(resolved.document).hash},
        {f"file {role}": file_hash(path) for role, path in files.items()},
    )


def check_agreed(found: str, agreed: str | None) -> None:
    """Refuse a study whose key is another than the one agreed to; ``None`` agreed to any.

    Raises
    ------
    StudyChangedError
        If the two differ.
    """
    if agreed is not None and found != agreed:
        raise StudyChangedError(
            "The study has changed since its run was agreed to, so nothing was solved. Look at "
            "what the study holds now, and ask for the run again."
        )


def agreed_study(study: str | Path, agreed: str) -> Case:
    """Read a study's file once and return it as a case, refusing one that has changed.

    Raises
    ------
    StudyChangedError
        If its key is another than ``agreed``.
    """
    case = Case.load(study)
    check_agreed(agreed_key(case), agreed)
    return case


def agreed_request(request: RunRequest, agreed: str) -> Case | None:
    """Refuse a solving process's request whose study has changed; return the study it solves.

    ``None`` for a request of a plan, whose points are read from the plan and its base case, and
    for a rebuild, which reads the run's own case.

    Raises
    ------
    StudyChangedError
        If the study, or what the plan was made of, has changed, or another run stands in the
        folder of a rebuild.
    """
    if request.rebuild is not None:
        if read_record(Path(request.rebuild)).manifest != agreed:
            raise StudyChangedError(
                "Another run stands in the folder now than when its rebuild was agreed to, so "
                "nothing was solved. Ask for the rebuild again."
            )
        return None
    if request.study is not None:
        agreed_study(request.study, agreed)
        return None
    if request.plan is None:
        return agreed_study(request.case, agreed)
    plan = read_plan(Path(request.plan))
    check_agreed(plan.hash, agreed)
    try:
        plan.base_case()
    except SweepPlanError as error:
        raise StudyChangedError(
            "The study of the sweep has changed since the sweep was agreed to, so nothing was "
            "solved. Look at what the study holds now, and ask for the sweep again."
        ) from error
    return None
