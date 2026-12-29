"""Comment Mode's bundles: a session's folder of captures, ``session.json`` and ``REPORT.md``."""

from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

from nanopnp.core.errors import InvalidValueError

if TYPE_CHECKING:
    from nanopnp.gui.workbench.interface import Upload

FEEDBACK = "NANOPNP_FEEDBACK"
"""The variable naming the bundles' folder in place of ``.nanopnp/feedback/``."""

SCHEMA = "nanopnp/feedback/v1"
"""The schema ``session.json`` declares."""

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
"""A session's title as its folder ends: lower-case letters, digits and hyphens."""

SESSION = re.compile(r"^\d{8}-\d{6}-[a-z0-9][a-z0-9-]{0,63}$")
"""A session's id and its folder's name: ``<YYYYMMDD-HHMMSS>-<slug>``."""

PNG = b"\x89PNG\r\n\x1a\n"
"""The first bytes of every PNG file."""

PICTURE_MOST_BYTES = 64 * 1024 * 1024
"""The largest picture a capture keeps."""

CAPTURES = "captures"
"""The folder of a session's pictures, ``NN-raw.png`` and ``NN-annotated.png``."""

Tag = Literal["bug", "physics", "ux", "polish"]
Status = Literal["pending", "acknowledged", "resolved", "dismissed"]

CLOSED: frozenset[str] = frozenset({"resolved", "dismissed"})
"""The statuses of a comment nobody has to act on."""

# One write at a time adds a capture: two tabs saving into one session must not number alike.
_WRITING = threading.Lock()


class Annotation(BaseModel):
    """One comment on a frozen picture: a point, a region or a whole view, and what is wrong."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["point", "region", "view"]
    tag: Tag
    status: Status = "pending"
    text: str = Field(max_length=20_000)
    box: tuple[float, float, float, float]
    """Its box in the window, ``x, y, width, height`` in CSS pixels; a point's is empty."""
    anchor: dict[str, JsonValue]
    """What it points at, in the workbench's own terms: the view, the field's case path, r and z."""
    note: str = Field(default="", max_length=20_000)
    """What became of it: the commit that fixed it, or why nobody will."""


class Capture(BaseModel):
    """One frozen picture of the window, its comments and the page's telemetry at the freeze."""

    model_config = ConfigDict(extra="forbid")

    number: int = 0
    taken: str = Field(max_length=64)
    viewport: tuple[int, int]
    dpr: float = Field(gt=0)
    annotations: list[Annotation] = Field(min_length=1)
    telemetry: dict[str, JsonValue]


class Session(BaseModel):
    """A session's ``session.json``: its title and every capture saved into it, in order."""

    model_config = ConfigDict(extra="forbid")

    schema_: str = Field(default=SCHEMA, alias="schema")
    session: str
    title: str
    captures: list[Capture] = Field(default_factory=list)


def root() -> Path:
    """Return the bundles' folder: ``$NANOPNP_FEEDBACK``, else ``.nanopnp/feedback/`` here."""
    named = os.environ.get(FEEDBACK)
    return Path(named).expanduser() if named else Path.cwd() / ".nanopnp" / "feedback"


def slug(title: str) -> str:
    """Return a title as a session folder ends it, refused where nothing of it is left."""
    made = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:64].strip("-")
    if SLUG.fullmatch(made) is None:
        raise InvalidValueError(
            "The title needs a letter or a digit, as in Map key overlaps the plot."
        )
    return made


def folder(session: str, base: Path | None = None) -> Path:
    """Return a session's folder, refused where its id is malformed or it leads outside the root."""
    if SESSION.fullmatch(session) is None:
        raise InvalidValueError(
            "A session's id is its folder's name, the date, the time and the title's words, "
            "as 20261221-143000-map-key."
        )
    top = (base or root()).resolve()
    found = (top / session).resolve()
    if not found.is_relative_to(top) or found == top:
        raise InvalidValueError("A session's folder stays inside the comments' folder.")
    return found


def _atomic(path: Path, data: bytes) -> None:
    # Written beside, then moved over: a reader sees the old file or the new, never half of one.
    part = path.with_name(f".{path.name}.part")
    part.write_bytes(data)
    part.replace(path)


def _picture(upload: Upload, what: str) -> bytes:
    if upload.size > PICTURE_MOST_BYTES:
        raise InvalidValueError(f"The {what} picture is over {PICTURE_MOST_BYTES >> 20} MB.")
    data = upload.open().read()
    if not data.startswith(PNG):
        raise InvalidValueError(f"The {what} picture is not a PNG file.")
    return data


def _new_session(title: str, base: Path, now: datetime) -> str:
    made = slug(title)
    stamp = now.strftime("%Y%m%d-%H%M%S")
    session = f"{stamp}-{made}"
    count = 2
    # Two saves in one second under one title: the second takes a number.
    while (base / session).exists():
        session = f"{stamp}-{made[:60].rstrip('-')}-{count}"
        count += 1
    return session


def read_session(found: Path) -> Session:
    """Read a session's ``session.json``."""
    path = found / "session.json"
    try:
        return Session.model_validate_json(path.read_bytes())
    except (OSError, ValidationError) as error:
        raise InvalidValueError(
            f"The session {found.name} cannot be read: {problem(error)}"
        ) from None


def problem(error: OSError | ValidationError) -> str:
    """Return what a read or a validation found wrong as a sentence, without its raw values."""
    if isinstance(error, OSError):
        return f"{error.strerror or 'the file cannot be opened'}."
    first = error.errors()[0]
    where = ".".join(str(part) for part in first["loc"])
    words = str(first["msg"]).rstrip(".")
    return f"{where}: {words}." if where else f"{words}."


def save(
    title: str,
    session: str,
    capture: Capture,
    raw: Upload,
    annotated: Upload,
    *,
    base: Path | None = None,
    now: datetime | None = None,
) -> tuple[Session, int]:
    """Add a capture to a session, a new one where ``session`` is empty or its folder is gone.

    Return the session and the capture's number. The pictures, ``session.json`` and ``REPORT.md``
    are each written whole, then moved into place.
    """
    pictures = (_picture(raw, "frozen"), _picture(annotated, "annotated"))
    top = (base or root()).resolve()
    with _WRITING:
        top.mkdir(parents=True, exist_ok=True)
        found = folder(session, top) if session else top
        if session and found.is_dir():
            kept = read_session(found)
        else:
            # A new session, or one whose folder the clean-up removed while the tab kept its id.
            made = _new_session(title, top, now or datetime.now().astimezone())
            found = folder(made, top)
            kept = Session(session=made, title=" ".join(title.split()))
        number = len(kept.captures) + 1
        (found / CAPTURES).mkdir(parents=True, exist_ok=True)
        _atomic(found / CAPTURES / f"{number:02d}-raw.png", pictures[0])
        _atomic(found / CAPTURES / f"{number:02d}-annotated.png", pictures[1])
        kept.captures.append(capture.model_copy(update={"number": number}))
        _atomic(found / "session.json", dumped(kept).encode())
        _atomic(found / "REPORT.md", report(kept).encode())
    return kept, number


def close(
    session: str, capture: int, comment: int, status: Status, note: str, *, base: Path | None = None
) -> Path:
    """Set a comment's status and what became of it, and write ``REPORT.md`` again."""
    found = folder(session, (base or root()).resolve())
    kept = read_session(found)
    try:
        if min(capture, comment) < 1:
            raise IndexError
        chosen = kept.captures[capture - 1].annotations[comment - 1]
    except IndexError:
        raise InvalidValueError(f"{session} has no comment {capture}.{comment}.") from None
    chosen.status, chosen.note = status, note
    _atomic(found / "session.json", dumped(kept).encode())
    _atomic(found / "REPORT.md", report(kept).encode())
    return found / "REPORT.md"


def dumped(session: Session) -> str:
    """Return ``session.json``'s text: keys in order, two spaces, one newline at the end."""
    data = session.model_dump(mode="json", by_alias=True)
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _where(anchor: dict[str, JsonValue]) -> str:
    parts: list[str] = []
    view = anchor.get("view")
    if isinstance(view, dict):
        parts.append(f"view `{view.get('kind')}` (`{view.get('id')}`)")
    field = anchor.get("field")
    if isinstance(field, str):
        parts.append(f"field `{field}`")
    row = anchor.get("toolRow")
    if isinstance(row, str):
        parts.append(f"tool row `{row}`")
    point = anchor.get("map")
    if isinstance(point, dict):
        parts.append(f"r = {point.get('r_nm')} nm, z = {point.get('z_nm')} nm")
    element = anchor.get("element")
    if isinstance(element, dict) and element.get("label"):
        parts.append(f"on “{element.get('label')}”")
    return "; ".join(parts) or "the window"


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def _said(state: dict[str, JsonValue], key: str) -> str:
    value = state.get(key)
    return "none" if value is None else f"`{value}`"


def report(session: Session) -> str:
    """Return ``REPORT.md``: the same session gives the same text, whenever it is written."""
    lines = [
        f"# Comments: {session.title}",
        "",
        f"Session `{session.session}`, {_count(len(session.captures), 'capture')}. "
        "The anchors and the telemetry in full are in `session.json`.",
    ]
    for capture in session.captures:
        number = f"{capture.number:02d}"
        state = capture.telemetry.get("state")
        shown = state if isinstance(state, dict) else {}
        width, height = capture.viewport
        lines += [
            "",
            f"## Capture {number}",
            "",
            f"![The window as frozen, with the comments drawn](captures/{number}-annotated.png)",
            "",
            f"Taken {capture.taken}, a window {width} by {height} CSS pixels at "
            f"{capture.dpr:g} device {'pixel' if capture.dpr == 1 else 'pixels'} per CSS pixel; "
            f"project {_said(shown, 'project')}, "
            f"suite {_said(shown, 'suite')}, tool {_said(shown, 'tool')}, "
            f"selection {_said(shown, 'selection')}.",
            "",
        ]
        for index, each in enumerate(capture.annotations, start=1):
            text = " ".join(each.text.split()) or "(no words)"
            lines.append(f"{index}. **{each.tag}**, {each.status}, a {each.kind}: {text}")
            lines.append(f"   Where: {_where(each.anchor)}.")
            if each.note:
                lines.append(f"   Since: {' '.join(each.note.split())}")
    return "\n".join(lines) + "\n"
