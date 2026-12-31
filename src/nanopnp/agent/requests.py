"""The solves that an assistant asks for in the project folder, and the answers of a workbench."""

from __future__ import annotations

import logging
import re
import secrets
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Final, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.agent.budget import read_budget
from nanopnp.agent.proposal import What
from nanopnp.agent.record import sendable
from nanopnp.api.project import atomic_write_bytes, project_lock
from nanopnp.core.errors import InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.hashing import Canonicalisable

__all__ = [
    "ANSWERS_KEPT",
    "ENDED",
    "REQUESTS_FOLDER",
    "AnswerState",
    "Request",
    "RequestAnswer",
    "RequestError",
    "answer_request",
    "answered",
    "leave_request",
    "move_answer",
    "read_answers",
    "read_requests",
    "request_files",
    "settle_answers",
    "show_request",
    "shown_call",
    "waiting",
    "withdraw_request",
]

logger = logging.getLogger(__name__)

REQUESTS_FOLDER = "agent/requests"
"""The folder of the requests, from the project's folder."""

ANSWERS_KEPT = 20
"""How many answers whose solves have ended stay in the folder, the newest."""

AnswerState = Literal["declined", "queued", "running", "finished", "failed", "stopped"]
"""Where an answered request stands: the user's no, or its solve in the workbench's queue."""

ENDED: Final[frozenset[AnswerState]] = frozenset({"declined", "finished", "failed", "stopped"})
"""The states that nothing follows."""

_ID = r"[0-9a-f]{16}"
_REQUEST = re.compile(rf"({_ID})\.json")
_ANSWER = re.compile(rf"({_ID})\.answer\.json")


class RequestError(InvalidValueError):
    """No such request waits: it was answered or withdrawn, or there never was one."""

    rule = ("FR-56",)


class _File(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    id: str = Field(pattern=rf"^{_ID}$")
    """What names the file, and the request that it is or belongs to."""
    at: AwareDatetime


class Request(_File):
    """A solve that an assistant asks for, which waits for the user's answer in a workbench.

    It names what is asked for and says nothing of what it would build, which the workbench works
    out itself.
    """

    schema_: Literal["nanopnp/request/v0.11"] = Field(
        default="nanopnp/request/v0.11", alias="schema"
    )
    actor: str
    """The assistant's program that asked first."""
    study: str
    """The study; of a rebuild, the name of the folder that holds the study's runs."""
    what: What
    run: str | None = None
    """The run that is rebuilt, by its path in the project; None for the other three."""
    call: str = Field(pattern=rf"^{_ID}$")
    """The last call that asked for it, so that a workbench can say that it showed it since."""

    @model_validator(mode="after")
    def _names_its_run(self) -> Request:
        if (self.run is None) == (self.what == "rebuild"):
            raise ValueError("A run is named for a rebuild, and for nothing else.")
        # The page titles the request by its study, so another's name would hide what is solved.
        if self.run is not None and PurePosixPath(self.run).parent.name != self.study:
            raise ValueError("The run lies in the folder of another study than the one named.")
        return self

    def document(self) -> dict[str, Canonicalisable]:
        """Return the request as JSON-ready data for the assistant."""
        return _document(self, "waiting", self.run, None, None)


class _Shown(_File):
    schema_: Literal["nanopnp/request-shown/v0.11"] = Field(
        default="nanopnp/request-shown/v0.11", alias="schema"
    )
    call: str


class RequestAnswer(_File):
    """What became of a request that the user answered in a workbench.

    It repeats what was asked for, because the request itself goes as it is answered.
    """

    schema_: Literal["nanopnp/request-answer/v0.11"] = Field(
        default="nanopnp/request-answer/v0.11", alias="schema"
    )
    actor: str
    study: str
    what: What
    state: AnswerState
    run: str | None = None
    """The run that was written or rebuilt, by its path in the project."""
    sweep: str | None = None
    """The folder of a sweep's or a mesh check's points, likewise."""
    message: str | None = None

    def document(self) -> dict[str, Canonicalisable]:
        """Return the answer as JSON-ready data for the assistant."""
        return _document(self, self.state, self.run, self.sweep, self.message)


def leave_request(
    root: Path, *, actor: str, study: str, what: What, run: str | None = None
) -> Request:
    """Leave a request in the project for the user's answer, and return it.

    A second call for the same run finds the request that waits. It keeps its first time and
    program, and takes a new :attr:`Request.call`, so that an open workbench reads it again.

    Raises
    ------
    InvalidValueError
        If the folder of the requests lies behind a link.
    OSError
        If the file cannot be written.
    ProjectBusyError
        If another program holds the project for too long.
    """
    with project_lock(root):
        asked = (study, what, run)
        made = next(
            (held for held in read_requests(root) if (held.study, held.what, held.run) == asked),
            None,
        )
        call = secrets.token_hex(8)
        if made is None:
            made = Request(
                id=secrets.token_hex(8),
                at=_now(),
                actor=sendable(actor),
                study=study,
                what=what,
                run=run,
                call=call,
            )
        else:
            made = made.model_copy(update={"call": call})
        _write(_file(root, made.id), made)
        return made


def read_requests(root: Path) -> tuple[Request, ...]:
    """Return the requests that wait for an answer, the oldest first.

    A file that does not read, that names another request than its name does, or that lies behind
    a link is passed over and logged.
    """
    with project_lock(root):
        found = [
            held
            for id_ in _named(root, _REQUEST)
            if (held := _read(root, _file(root, id_), id_, Request)) is not None
            and answered(root, id_) is None
        ]
    return tuple(sorted(found, key=lambda held: (held.at, held.id)))


def read_answers(root: Path) -> tuple[RequestAnswer, ...]:
    """Return the answers that are kept, the oldest first, with the same files passed over."""
    with project_lock(root):
        found = [held for id_ in _named(root, _ANSWER) if (held := answered(root, id_)) is not None]
    return tuple(sorted(found, key=lambda held: (held.at, held.id)))


def request_files(root: Path) -> tuple[Path, ...]:
    """Return the file of each request, whether or not it reads; no lock is taken."""
    return tuple(sorted(_file(root, id_) for id_ in _named(root, _REQUEST)))


def waiting(root: Path, id_: str) -> Request | None:
    """Return one request that waits for an answer; None where there is none of that name."""
    return next((held for held in read_requests(root) if held.id == id_), None)


def answered(root: Path, id_: str) -> RequestAnswer | None:
    """Return the answer to one request; None where it has none, or none that is kept."""
    if re.fullmatch(_ID, id_) is None:
        return None
    with project_lock(root):
        return _read(root, _file(root, id_, "answer"), id_, RequestAnswer)


def show_request(root: Path, request: Request) -> bool:
    """Say that a page has read a request as its last call left it; return whether that is news.

    It is no answer: the request goes on waiting.

    Raises
    ------
    InvalidValueError, OSError, ProjectBusyError
        As :func:`leave_request` does.
    """
    with project_lock(root):
        if waiting(root, request.id) is None or shown_call(root, request.id) == request.call:
            return False
        shown = _Shown(id=request.id, at=_now(), call=request.call)
        _write(_file(root, request.id, "shown"), shown)
        return True


def shown_call(root: Path, id_: str) -> str | None:
    """Return the :attr:`Request.call` that a page last read of a request; None for none."""
    with project_lock(root):
        shown = _read(root, _file(root, id_, "shown"), id_, _Shown)
    return None if shown is None else shown.call


def withdraw_request(root: Path, id_: str) -> Request:
    """Take away a request that waits, and return it.

    Raises
    ------
    RequestError
        If the user has answered it, or no such request waits.
    """
    with project_lock(root):
        request = _still_waiting(root, id_)
        _remove(root, id_)
    return request


def answer_request(
    root: Path, id_: str, state: Literal["declined", "queued"], message: str | None = None
) -> RequestAnswer:
    """Write the user's answer to a request that waits, which then waits no more.

    Of two answers at once the second is refused.

    Raises
    ------
    RequestError
        If the request was answered or withdrawn.
    InvalidValueError, OSError, ProjectBusyError
        As :func:`leave_request` does.
    """
    with project_lock(root):
        request = _still_waiting(root, id_)
        answer = RequestAnswer(
            id=id_,
            at=_now(),
            actor=request.actor,
            study=request.study,
            what=request.what,
            state=state,
            run=request.run,
            message=None if message is None else sendable(message),
        )
        # First, so that a program that dies here leaves a request that is answered.
        _write(_file(root, id_, "answer"), answer)
        _remove(root, id_)
        _forget_oldest(root)
        return answer


def move_answer(
    root: Path,
    id_: str,
    state: AnswerState,
    *,
    run: str | None = None,
    sweep: str | None = None,
    message: str | None = None,
) -> RequestAnswer | None:
    """Say how the solve of an approved request stands now; None where its answer is gone.

    Parameters
    ----------
    run, sweep
        What it wrote, by its path in the project; None leaves what the answer names.
    """
    with project_lock(root):
        held = answered(root, id_)
        if held is None:
            return None
        moved = held.model_copy(
            update={
                "at": _now(),
                "state": state,
                "run": held.run if run is None else run,
                "sweep": held.sweep if sweep is None else sweep,
                # It may name a file whose name is not UTF-8, which the file cannot hold.
                "message": None if message is None else sendable(message),
            }
        )
        _write(_file(root, id_, "answer"), moved)
        _forget_oldest(root)
        return moved


def settle_answers(root: Path) -> None:
    """End each answer whose workbench is gone, as a workbench opens the project.

    A solve of the workbench's ends with it, and only a workbench that still runs holds the
    budget.
    """
    with project_lock(root):
        budget = read_budget(root)
        hold = None if budget is None else budget.hold
        if hold is not None and hold.live and hold.program == "workbench":
            return
        for held in read_answers(root):
            if held.state not in ENDED:
                gone = "The workbench was closed before the solve finished."
                move_answer(root, held.id, "stopped", message=gone)


def _still_waiting(root: Path, id_: str) -> Request:
    request = waiting(root, id_)
    if request is not None:
        return request
    held = answered(root, id_)
    if held is None:
        raise RequestError(f"No request {id_} waits for the user's answer.")
    if held.state in ENDED:
        raise RequestError(f"The request {id_} was answered, and has ended: {held.state}.")
    raise RequestError(
        f"The user approved the request {id_} in a workbench, and it is {held.state} there. The "
        "user can stop it in the workbench's queue."
    )


def _forget_oldest(root: Path) -> None:
    ended = [held for held in read_answers(root) if held.state in ENDED]
    for held in ended[:-ANSWERS_KEPT]:
        # A program that died as it answered may have left the request, which would wait again.
        _remove(root, held.id)
        _file(root, held.id, "answer").unlink(missing_ok=True)


def _remove(root: Path, id_: str) -> None:
    _file(root, id_).unlink(missing_ok=True)
    _file(root, id_, "shown").unlink(missing_ok=True)


def _document(
    held: Request | RequestAnswer,
    state: str,
    run: str | None,
    sweep: str | None,
    message: str | None,
) -> dict[str, Canonicalisable]:
    return {
        "solve": held.id,
        "study": held.study,
        "what": held.what,
        "state": state,
        "at": held.at.isoformat(timespec="seconds"),
        "actor": held.actor,
        "run": run,
        "sweep": sweep,
        "message": message,
    }


def _now() -> datetime:
    return datetime.now(UTC)


def _file(root: Path, id_: str, part: Literal["answer", "shown"] | None = None) -> Path:
    return root / REQUESTS_FOLDER / (f"{id_}.json" if part is None else f"{id_}.{part}.json")


def _named(root: Path, pattern: re.Pattern[str]) -> Iterator[str]:
    try:
        names = [path.name for path in (root / REQUESTS_FOLDER).iterdir()]
    except (FileNotFoundError, NotADirectoryError):
        return
    except OSError as error:
        logger.warning("The requests of %s do not read: %s", root, error)
        return
    for name in names:
        if (found := pattern.fullmatch(name)) is not None:
            yield found[1]


def _link(root: Path, file: Path) -> Path | None:
    # A project from someone else could name any file of the user's through one.
    folder = root / REQUESTS_FOLDER
    places = (folder.parent, folder, file)
    return next((place for place in places if place.is_symlink() or place.is_junction()), None)


def _read[T: _File](root: Path, file: Path, id_: str, kind: type[T]) -> T | None:
    if (link := _link(root, file)) is not None:
        logger.warning("%s is passed over, because %s is a link.", file, link)
        return None
    try:
        held = kind.model_validate_json(file.read_bytes())
    except FileNotFoundError:
        return None
    except (OSError, ValidationError) as error:
        logger.warning("%s does not read, and is passed over: %s", file, error)
        return None
    if held.id != id_:
        logger.warning("%s names the request %s, and is passed over.", file, held.id)
        return None
    return held


def _write(file: Path, held: _File) -> None:
    folder = file.parent
    if (link := _link(folder.parents[1], file)) is not None:
        raise InvalidValueError(
            "The requests of a project are not kept behind a link.", file=str(link)
        )
    folder.mkdir(parents=True, exist_ok=True)
    text = held.model_dump_json(by_alias=True, exclude_none=True, indent=2)
    atomic_write_bytes(file, text.encode("utf-8") + b"\n")
