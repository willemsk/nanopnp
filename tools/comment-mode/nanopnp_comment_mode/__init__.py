"""Comment Mode: freeze the workbench's window, pin what is wrong, and save it as a bundle."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError
from nanopnp_comment_mode import bundle

if TYPE_CHECKING:
    from nanopnp import Registrar
    from nanopnp.gui.workbench.interface import Context, Upload

logger = logging.getLogger(__name__)

NAME = "comments"
"""The plugin's name: its writes are ``/api/write/comments/<name>``."""

DEV_TOOLS = "NANOPNP_DEV_TOOLS"
"""The variable that, set to 1, registers the plugin; without it the workbench is as a user's."""

STATIC = Path(__file__).resolve().parent / "static"
"""The plugin's built front end, which ``uv run just web`` writes."""


def save(
    context: Context,
    payload: dict[str, object],
    raw: Upload,
    annotated: Upload,
) -> dict[str, object]:
    """Add the frozen picture, its comments and its telemetry to a session's bundle.

    ``payload`` holds the session's ``title``, its id ``session`` (empty for a new session) and
    the ``capture``; ``raw`` is the frozen picture and ``annotated`` the same with the comments.
    """
    del context
    title = payload.get("title")
    session = payload.get("session", "")
    if not isinstance(title, str) or not isinstance(session, str):
        raise InvalidValueError("A save names the session's title and its id, each a text.")
    try:
        capture = bundle.Capture.model_validate(payload.get("capture"))
    except ValidationError as error:
        raise InvalidValueError(f"The capture cannot be read: {bundle.problem(error)}") from None
    kept, number = bundle.save(title, session, capture, raw, annotated)
    found = bundle.folder(kept.session)
    return {"session": kept.session, "capture": number, "folder": str(found)}


def register(registrar: Registrar) -> None:
    """Register Comment Mode where ``NANOPNP_DEV_TOOLS`` is 1; otherwise register nothing."""
    registrar.written_for(0)
    if os.environ.get(DEV_TOOLS) != "1":
        return
    if not (STATIC / "index.js").is_file():
        # Registered all the same: the workbench lists it as refused, and this says why.
        logger.warning("Comment Mode's front end is not built: run uv run just web.")
    registrar.workbench_plugin(NAME, STATIC, api=0, writes={"save": save}, title="Comment Mode")
