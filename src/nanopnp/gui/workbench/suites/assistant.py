"""The assistant's Python side: its service and switch, its key, its conversations and its turn."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

from nanopnp.agent.chat.conversation import (
    Conversation,
    Deletion,
    Edit,
    Ended,
    Refusal,
    Solve,
    Spoken,
    Step,
    Words,
    listed_conversations,
)
from nanopnp.agent.chat.named import done, item_words, named
from nanopnp.agent.chat.numbers import named_by
from nanopnp.agent.chat.outgoing import FOLDER, LEFT_OUT, PROJECT, SHORT
from nanopnp.agent.chat.service import read_service
from nanopnp.agent.record import sendable
from nanopnp.api.project import split_reference
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.paths import without_root
from nanopnp.core.quantities import ion_label
from nanopnp.gui.web.analysis import recorded_name
from nanopnp.gui.web.fields import label_of, plain
from nanopnp.gui.web.library import value_words
from nanopnp.gui.web.numbers import known, typeset, with_unit
from nanopnp.gui.workbench.assistant import BY, PLUGIN, STATE_TOPIC, asked_by
from nanopnp.gui.workbench.suites.served import project_of, refused
from nanopnp.io.variables import unit_symbol

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pathlib import Path

    from nanopnp.agent.chat.conversation import Entry
    from nanopnp.agent.chat.numbers import Had, Part
    from nanopnp.api.project import Project
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.assistant import Assistant, Waiting
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.requests import SolveView

__all__ = ["NAME", "AssistantSide"]

NAME = PLUGIN
"""The plugin the page reaches the assistant through."""

_COUNTED = re.compile(r".*\b\d+ problems? in the case document")

_NOT_ONE = re.compile(
    r"(?P<path>\S+) '[^']*' is not a registered [^.]*\. Use one of: (?P<options>[^.]*)\."
)
"""The checks' sentence on a value that its setting does not take, with the values that it does."""

_VALUE_MOST = 200
"""The most characters of a value that a card shows; a model may have sent a longer one."""


class AssistantSide:
    """The assistant's reads and writes, for the project open.

    No answer holds the key. A conversation is read whether the assistant is on or off, so that
    the user can see later what was sent.
    """

    def __init__(self, opened: Opened) -> None:
        """Keep what the workbench has open, as every suite's side does."""
        self.opened = opened

    @property
    def _assistant(self) -> Assistant:
        return self.opened.assistant

    # The reads.

    def state(self, context: Context) -> object:
        """Return the service, whether it is on, where the key comes from, and what runs or waits.

        ``address`` is the complete one that a request goes to, or would go to, and ``before`` the
        one that the assistant was on for until the service changed. ``entries`` counts what the
        current conversation shows, and ``solves`` holds the ids of its requests to solve.
        """
        project = context.project
        if project is None:
            return {"root": None, "service": None, "on": False}
        with _worded(project, context.look):
            service = read_service(project.root)
            found = self._assistant.conversation(project.root)
        waiting = self._assistant.waiting(project.root)
        before = self._assistant.switched_on_before(project.root)
        return _clean(
            {
                "root": str(project.root),
                "service": None
                if service is None
                else {"address": service.address, "format": service.format, "model": service.model},
                "address": None if service is None else service.endpoint,
                "on": service is not None and service.on,
                "before": None if service is None or before == service.endpoint else before,
                "key": None if service is None else self._assistant.keys.source(service.endpoint),
                "running": self._assistant.running(project.root),
                "waiting": None
                if waiting is None
                else {
                    "id": waiting.id,
                    "action": waiting.action,
                    "items": list(waiting.items),
                    "at": waiting.at.isoformat(),
                    **_question(waiting),
                },
                "conversation": None if found is None else found.id,
                "entries": 0 if found is None else len(found.shown),
                "solves": [] if found is None else list(asked_by(found)),
            }
        )

    def conversation(self, context: Context, id: object = "") -> object:
        """Return what the page draws of a conversation: the current one, or a kept one by its id.

        A linked number has its text in ``shown``, in ``stored`` with all its figures, and the
        quantity's or the setting's ``name``. An edit
        and a deletion say how their step ``stands``, and a solve how its request does. A step
        has its words in ``said``, and a comparison the folders of its two ``runs``. ``sent``
        counts the requests that went to the service.
        """
        project = context.project
        if project is None:
            return {"root": None, "id": None, "entries": []}
        with _worded(project, context.look):
            found = self._one(project, id)
            entries = [] if found is None else self._entries(context, project, found)
        return _clean(
            {
                "root": str(project.root),
                "id": None if found is None else found.id,
                "address": None if found is None else found.endpoint,
                "model": None if found is None else found.model,
                "sent": 0 if found is None else len(found.sent),
                "entries": entries,
            }
        )

    def conversations(self, context: Context) -> object:
        """Return the kept conversations, the newest first, each with its first words."""
        project = context.project
        if project is None:
            return {"root": None, "conversations": []}
        with _worded(project, context.look):
            current = self._assistant.conversation(project.root)
            listed = listed_conversations(project.root)
        return _clean(
            {
                "root": str(project.root),
                "conversations": [
                    {
                        "id": each.id,
                        "at": each.at,
                        "words": each.words,
                        "address": each.endpoint,
                        "format": each.format,
                        "model": each.model,
                        "current": current is not None and current.id == each.id,
                    }
                    for each in listed
                ],
            }
        )

    def sent(self, context: Context, id: object = "") -> object:
        """Return each request of a conversation that went to its service, in order.

        ``model`` and the user's first ``words`` say which conversation it is.
        """
        project = context.project
        if project is None:
            return {"root": None, "id": None, "requests": []}
        with _worded(project, context.look):
            found = self._one(project, id)
        return _clean(
            {
                "root": str(project.root),
                "id": None if found is None else found.id,
                "address": None if found is None else found.endpoint,
                "model": None if found is None else found.model,
                "words": ""
                if found is None
                else next((each.text for each in found.shown if isinstance(each, Words)), ""),
                "requests": []
                if found is None
                else [each.model_dump(mode="json") for each in found.sent],
            }
        )

    def sent_body(self, context: Context, id: object, request: object) -> object:
        """Return the exact text of one request, counted from 0, and the pieces it is made of.

        ``instead`` holds the words that stand in the place of what was left out. ``names`` holds
        the plain name of each of a piece's ``actions``, or its raw one where the page has none.
        """
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        with _worded(project, context.look):
            found = self._one(project, id)
            many = 0 if found is None else len(found.sent)
            place = _whole(request)
            if found is None or place is None or place >= many:
                raise InvalidValueError(
                    "This request is not in the conversation. Open the list of sent data again."
                )
            text, pieces = found.body(place).decode("utf-8"), found.pieces(place)
        return {
            "root": str(project.root),
            "id": found.id,
            "text": text,
            "pieces": [
                {
                    "who": each.who,
                    "actions": list(each.actions),
                    "names": [named(action) for action in each.actions],
                    "characters": len(each.text),
                    "text": sendable(each.text),
                }
                for each in pieces
            ],
            "instead": [PROJECT, FOLDER, SHORT, LEFT_OUT],
        }

    # The writes.

    def service(
        self, context: Context, root: str, address: object, format: object, model: object
    ) -> object:
        """Set the project's service, which is off until the user has seen a new address."""
        given = {
            "address": _text("The address", address),
            "format": _text("The format", format),
            "model": _text("The model's name", model),
        }
        with self._written(context, root) as project:
            if any(self._assistant.keys.held(each) for each in given.values()):
                raise InvalidValueError(
                    "The address, the format or the model's name contains the key of the "
                    "service, which is never saved to a file. Remove it."
                )
            self._assistant.set_service(project.root, **given)
        return self.state(context)

    def enable(self, context: Context, root: str, address: object) -> object:
        """Switch the assistant on for the complete ``address`` that the page showed."""
        with self._written(context, root) as project:
            self._assistant.switch_on(project.root, _text("The address", address))
        return self.state(context)

    def disable(self, context: Context, root: str) -> object:
        """Switch the assistant off, which ends a turn that runs."""
        with self._written(context, root) as project:
            self._assistant.switch_off(project.root)
        return self.state(context)

    def key(self, context: Context, root: str, address: object, key: object) -> object:
        """Hold a pasted key in memory for the complete ``address`` that the page showed."""
        with self._written(context, root) as project:
            service = read_service(project.root)
            if service is None or service.endpoint != address:
                raise InvalidValueError(
                    "The service's address has changed, so the key was not accepted. Check the "
                    "address and paste the key again."
                )
            self._assistant.keys.paste(service.endpoint, _text("The key", key))
            context.changed(STATE_TOPIC)
        return self.state(context)

    def forget_key(self, context: Context, root: str) -> object:
        """Drop every key, the environment variable's too, so that none goes with a request."""
        with self._written(context, root):
            self._assistant.keys.forget()
            context.changed(STATE_TOPIC)
        return self.state(context)

    def send(self, context: Context, root: str, text: object) -> object:
        """Send the user's words, and let the assistant work until it has answered."""
        with self._written(context, root) as project:
            self._assistant.send(project, _text("The message", text))
        return self.state(context)

    def stop(self, context: Context, root: str) -> object:
        """End the turn that runs, if any."""
        with self._written(context, root) as project:
            self._assistant.end(project.root, "You stopped the assistant.")
        return self.state(context)

    def answer(self, context: Context, root: str, id: object, yes: object) -> object:
        """Give the user's yes or no to the deletion that waits."""
        with self._written(context, root) as project:
            # Any text would count as a yes otherwise, the word no among them.
            if not isinstance(yes, bool):
                raise InvalidValueError("The answer to a deletion is yes or no.")
            self._assistant.answer(project.root, _text("The deletion", id), yes)
            context.changed(STATE_TOPIC)
        return self.state(context)

    def undo(self, context: Context, root: str, step: object) -> object:
        """Take back one edit of the assistant's, where it is the last step of the history."""
        with self._written(context, root):
            undone = self._assistant.undo(context, _text("The edit", step))
        return {"label": None if undone is None else undone.label}

    def new(self, context: Context, root: str) -> object:
        """Leave the current conversation, which is kept, so that the next words begin another."""
        with self._written(context, root) as project:
            self._assistant.new(project.root)
        return self.state(context)

    def forget(self, context: Context, root: str, conversation: object) -> object:
        """Delete a kept conversation and its list of what was sent."""
        with self._written(context, root) as project:
            self._assistant.forget(project.root, _text("The conversation", conversation))
        return self.conversations(context)

    @contextmanager
    def _written(self, context: Context, root: str) -> Iterator[Project]:
        project = project_of(context, root)
        with _worded(project, context.look):
            yield project

    def _one(self, project: Project, id_: object) -> Conversation | None:
        # The current conversation for no id, None where the next words begin a new one.
        if id_ == "":
            return self._assistant.conversation(project.root)
        found = self._assistant.kept(project.root, str(id_))
        if found is None:
            raise InvalidValueError("This conversation was deleted or cannot be read.")
        return found

    def _entries(
        self, context: Context, project: Project, conversation: Conversation
    ) -> list[dict[str, Any]]:
        root, look = project.root, context.look
        solves = self._assistant.solves(context, conversation)
        had = conversation.answers()
        return [self._entry(each, root, look, solves, had) for each in conversation.shown]

    def _entry(
        self,
        entry: Entry,
        root: Path,
        look: Look,
        solves: dict[str, SolveView],
        had: dict[str, Had],
    ) -> dict[str, Any]:
        drawn = entry.model_dump(mode="json")
        if isinstance(entry, Spoken):
            drawn["parts"] = [_part(each, look, had) for each in entry.parts]
        elif isinstance(entry, Step):
            drawn["said"] = done(entry.action, entry.items)
            compared = entry.action == "compare_runs" and len(entry.items) == 2
            drawn["runs"] = list(entry.items) if compared else None
        elif isinstance(entry, Solve):
            stands = solves.get(entry.request)
            drawn["stands"] = None if stands is None else stands.model_dump(mode="json")
        elif isinstance(entry, Refusal):
            drawn["message"] = _said(_options(_problems(entry.message), entry.path), root, look)
            drawn["label"] = None if entry.path is None else label_of(entry.path)
            drawn["value"] = _value(look, entry.path or "", entry.value)
        elif isinstance(entry, Ended):
            drawn["text"] = _said(entry.text, root, look)
        elif isinstance(entry, Edit | Deletion):
            drawn["title"] = entry.label.removeprefix(f"{BY}: ")
            drawn["stands"] = (
                None if entry.step is None else self._assistant.stands(root, entry.step)
            )
            drawn["message"] = None if entry.message is None else _said(entry.message, root, look)
        if isinstance(entry, Edit):
            drawn["problems"] = [_said(each, root, look) for each in entry.problems]
            before, after = drawn.pop("before") or {}, drawn.pop("after") or {}
            drawn["values"] = [
                {
                    "path": path,
                    "label": label_of(path),
                    "before": _value(look, path, before[path]),
                    "after": _value(look, path, after.get(path)),
                }
                for path in before
            ]
        return drawn

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "state": self.state,
            "conversation": self.conversation,
            "conversations": self.conversations,
            "sent": self.sent,
            "sent-body": self.sent_body,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "service": self.service,
            "enable": self.enable,
            "disable": self.disable,
            "key": self.key,
            "forget-key": self.forget_key,
            "send": self.send,
            "stop": self.stop,
            "undo": self.undo,
            "answer": self.answer,
            "new": self.new,
            "forget": self.forget,
        }


@contextmanager
def _worded(project: Project, look: Look) -> Iterator[None]:
    # A refusal in short words, and a disk that refuses among them: these files lie outside the
    # project, so that no other part of the workbench says it.
    with refused(project, look):
        try:
            yield
        except OSError as error:
            raise InvalidValueError(
                "The assistant's files in your settings folder cannot be read or written: "
                f"{error.strerror or 'the disk refused it'}."
            ) from error


# The history is in the server's memory, and takes back each deletion of the assistant's.
_UNDONE = "You can undo this until the workbench stops."


def _question(waiting: Waiting) -> dict[str, str]:
    # What the page asks before a deletion, in the words of its own (the page's commands.ts).
    names = [item_words(each) for each in waiting.items]
    title = f"Delete {f'the {names[0]}' if len(names) == 1 else f'{len(names)} models'}?"
    if waiting.runs is not None:
        stays = _stays(waiting.runs, waiting.sweeps or 0)
        said = f"Its file and its sweep's setup are removed. {_UNDONE} {stays}"
    elif len(names) == 1:
        said = (
            f"Its file is removed from the project. {_UNDONE} Nothing in the project uses "
            f"{split_reference(waiting.items[0])[1]}."
        )
    else:
        said = (
            f"Their files are removed from the project: {listed(names)}. {_UNDONE} Nothing that "
            "stays in the project uses them."
        )
    return {"title": title, "said": said}


def _stays(runs: int, sweeps: int) -> str:
    where = "in Settings \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} Runs and storage."
    if runs == 0 and sweeps > 0:
        # A sweep whose points were all refused has a record and no run.
        return f"It has no runs. The record of its sweep is kept. You can remove it {where}"
    if runs == 0:
        return "It has no runs."
    if runs == 1:
        return f"Its run is kept. You can remove it {where}"
    return f"Its {runs} runs are kept. You can remove them {where}"


def _text(name: str, value: object) -> str:
    # The value is not repeated, since it may be the key.
    if not isinstance(value, str):
        raise InvalidValueError(f"{name} is a text.")
    return value


def _whole(value: object) -> int | None:
    text = str(value)
    return int(text) if text.isascii() and text.isdigit() and len(text) < 10 else None


def _problems(message: str) -> str:
    # A refused document's problems as sentences, without the line that counts them over its file.
    lines = [line for line in message.splitlines() if _COUNTED.fullmatch(line) is None]
    return " ".join(line.strip().removeprefix("<document>: ") for line in lines) or message


def _options(message: str, path: str | None) -> str:
    # The page says which value was not set, so of the refusal it needs the values to use alone.
    def named(found: re.Match[str]) -> str:
        if found["path"] != path:
            return found[0]
        return f"Use {listed(found['options'].split(', '), 'or')}."

    return _NOT_ONE.sub(named, message)


def _said(words: str, root: Path, look: Look) -> str:
    return plain(without_root(words, root), look)


def _part(part: Part, look: Look, had: Mapping[str, Had]) -> dict[str, Any]:
    drawn = part.model_dump(mode="json")
    if part.kind == "linked" and part.value is not None and part.of is not None:
        # A setting is as the user typed it, with no precision to show; a run's number has one.
        typed = part.of.kind in ("item", "results")
        symbol = "" if part.unit is None else unit_symbol(part.unit)
        # A variable may have any unit, for which only the units library has a symbol.
        unit = part.unit if part.unit is not None and known(part.unit) else symbol
        drawn["shown"] = look.words(part.value, unit, exact=typed)
        drawn["stored"] = with_unit(typeset(repr(part.value)), symbol)
        key = part.of.path if part.of.kind == "item" else named_by(part.text, had)
        drawn["name"] = None if key is None else _quantity(key)
    return drawn


def _quantity(key: str) -> str:
    # A case path by its field's label, a variable by its own name, and a run's quantity as the
    # tables of Analysis name it.
    if key.startswith("variables."):
        return key.removeprefix("variables.")
    group, _, last = key.rpartition(".")
    if group.endswith("currents_A"):
        # Also the part of a current that the stabilisation adds, ``stabilisation_currents_A``.
        return f"{ion_label(last)} {group.removesuffix('currents_A').replace('_', ' ')}current"
    if group:
        return label_of(key)
    words = recorded_name(key)
    return f"{words[:1].upper()}{words[1:]}"


def _value(look: Look, path: str, value: object) -> str | None:
    if value is None:
        return None
    try:
        words = value_words(look, path, value)
    except (ArithmeticError, TypeError, ValueError):
        # A model may have sent any value at all, such as a number beyond a float's range.
        words = str(value)
    return words if len(words) <= _VALUE_MOST else f"{words[:_VALUE_MOST]}…"


def _clean(value: Any) -> Any:  # noqa: ANN401 - any piece of an answer
    # An answer cannot be written with a lone surrogate, which a model or a file name may hold.
    if isinstance(value, dict):
        return {_clean(key): _clean(held) for key, held in value.items()}
    if isinstance(value, list):
        return [_clean(held) for held in value]
    return sendable(value) if isinstance(value, str) else value
