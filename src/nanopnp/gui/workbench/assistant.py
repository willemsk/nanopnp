"""The assistant's hands in the workbench: its turns, its edits as steps, and what waits for a yes.

A turn runs in a thread of its own, because the queue's slots are for solves and an answer may take
minutes. An edit is made as an outside program's is, on the files and under the follower's lock,
inside the workbench's history, so that Undo takes it back.
"""

from __future__ import annotations

import logging
import secrets
import threading
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import ValidationError

from nanopnp.agent.actions import ACTIONS, Call, Outcome, begin, own_value, perform
from nanopnp.agent.chat import service as services
from nanopnp.agent.chat.conversation import (
    Conversation,
    Deletion,
    Done,
    Edit,
    Solve,
    Turn,
    forget_conversation,
    leave_conversations,
    listed_conversations,
)
from nanopnp.agent.chat.key import Keys
from nanopnp.agent.chat.numbers import RESULTS, results_value
from nanopnp.agent.chat.offered import NOT_IN_PAGE, OFFERED
from nanopnp.agent.chat.outgoing import Outgoing
from nanopnp.agent.chat.requesting import PageSolves, request
from nanopnp.agent.chat.service import Service, read_service
from nanopnp.agent.record import json_ready
from nanopnp.api.project import ModelKind, Project, split_reference
from nanopnp.core.errors import InvalidValueError, NanopnpError, listed
from nanopnp.gui.web.turn import TURN
from nanopnp.gui.workbench.held import disown_runs, refuse_busy
from nanopnp.gui.workbench.interface import Context, Host

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project.runs import DeletedStudy
    from nanopnp.gui.workbench.history import Standing, Step
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.requests import SolveView

__all__ = [
    "BY",
    "CONVERSATION_TOPIC",
    "PLUGIN",
    "STATE_TOPIC",
    "STOP_WAIT_S",
    "Assistant",
    "Waiting",
    "asked_by",
]

logger = logging.getLogger(__name__)

PLUGIN = "assistant"
"""The name of the plugin through which the page reaches the assistant."""

STATE_TOPIC = f"{PLUGIN}:state"
"""The topic named when the service, its switch, or what runs or waits changes."""

CONVERSATION_TOPIC = f"{PLUGIN}:conversation"
"""The topic named when the conversation changes."""

BY = "Assistant"
"""Whose edit a step of the history is, before the step's name."""

STOP_WAIT_S = 2.0
"""How long the workbench's end waits for an edit that is being made, in seconds."""

_DECLINED = "The user declined. Nothing was deleted. Do not ask again until the user wants it."
_LEFT = "The turn ended before this was done. Nothing was changed."


@dataclass
class Waiting:
    """A deletion that waits for the user's press.

    Parameters
    ----------
    items
        What it deletes, each as ``<kind>/<name>``.
    runs, sweeps
        How many runs and sweeps of a study stay; None for models, which have none.
    """

    action: str
    items: tuple[str, ...]
    runs: int | None = None
    sweeps: int | None = None
    id: str = field(default_factory=lambda: secrets.token_hex(8))
    at: datetime = field(default_factory=lambda: datetime.now(UTC))
    yes: bool = False
    settled: threading.Event = field(default_factory=threading.Event, repr=False)


@dataclass(frozen=True)
class _Running:
    turn: Turn
    hands: _Hands
    thread: threading.Thread


class Assistant:
    """The assistant of the projects that a workbench opens, one turn at a time for each.

    Its lock is taken by a write of the page, which may hold the follower's, and by no turn.

    Attributes
    ----------
    keys
        The keys that the workbench holds until it stops.
    """

    def __init__(self, opened: Opened, keys: Keys | None = None) -> None:
        self.keys = Keys() if keys is None else keys
        self._opened = opened
        self._lock = threading.RLock()
        self._running: dict[Path, _Running] = {}
        # None where the user began a new conversation, which has no words yet.
        self._current: dict[Path, Conversation | None] = {}
        # The complete address that a project's assistant was on for before its service changed.
        self._before: dict[Path, str] = {}

    # What the page asks for.

    def send(self, project: Project, text: str) -> None:
        """Begin a turn with the user's words, in the current conversation or a new one.

        Raises
        ------
        InvalidValueError
            If the assistant is off for the project or still at work, or the words may not be
            sent.
        OSError
            If the conversation cannot be written. Nothing is sent then.
        """
        root = project.root
        service = read_service(root)
        if service is None or not service.on:
            raise InvalidValueError(
                "The assistant is off for this project, so nothing was sent. Set its service and "
                "switch it on first.",
                rule=("FR-57",),
            )
        with self._lock:
            if self.running(root):
                raise InvalidValueError(
                    "The assistant is still at work on your last message. Wait for its answer, or "
                    "stop it."
                )
            conversation = self._continued(root, service)
            hands = _Hands(self._opened, root, f"the assistant in the workbench, {service.model}")
            turn = Turn(
                conversation,
                hands,
                keys=self.keys,
                outgoing=Outgoing.of(project),
                now=hands.now,
                changed=hands.told,
            )
            hands.turn = turn
            turn.say(text)
            self._current[root] = conversation
            thread = threading.Thread(target=turn.run, name=f"assistant {root.name}", daemon=True)
            self._running[root] = _Running(turn, hands, thread)
            thread.start()

    def running(self, root: Path) -> bool:
        """Return whether a turn of a project's assistant runs."""
        with self._lock:
            held = self._running.get(root)
            return held is not None and not held.turn.over

    def waiting(self, root: Path) -> Waiting | None:
        """Return the deletion that waits for the user's press, or None."""
        with self._lock:
            held = self._running.get(root)
            found = None if held is None or held.turn.over else held.hands.waiting
            return None if found is None or found.settled.is_set() else found

    def answer(self, root: Path, id_: str, yes: bool) -> None:
        """Give the user's yes or no to the deletion that waits.

        Raises
        ------
        InvalidValueError
            If another deletion waits by now, or none.
        """
        with self._lock:
            waiting = self.waiting(root)
            if waiting is None or waiting.id != id_:
                raise InvalidValueError(
                    "This deletion no longer waits for an answer. Nothing was deleted."
                )
            waiting.yes = yes
            waiting.settled.set()

    def end(self, root: Path, words: str) -> None:
        """End the turn that runs in a project, if any, without waiting for its thread.

        Parameters
        ----------
        words
            Why, for the user.
        """
        with self._lock:
            held = self._running.get(root)
            if held is not None:
                self._ended(held, words)

    def new(self, root: Path) -> None:
        """Leave the current conversation, which is kept, so that the next words begin another."""
        with self._lock:
            self.end(root, "You began a new conversation.")
            self._leave(root)
        self._told()

    def forget(self, root: Path, id_: str) -> None:
        """Delete a kept conversation; the turn that runs in it ends and writes nothing more.

        Raises
        ------
        OSError
            If its file cannot be deleted.
        """
        try:
            with self._lock:
                held = self._running.get(root)
                if held is not None and held.turn.conversation.id == id_:
                    self._ended(held, "You deleted the conversation.", forget=True)
                forget_conversation(root, id_)
                current = self._current.get(root)
                if current is not None and current.id == id_:
                    self._leave(root)
        finally:
            self._told()

    def conversation(self, root: Path) -> Conversation | None:
        """Return the conversation that the user's next words go on with, or None for a new one."""
        # Before the lock, since the file may wait for another program.
        service = read_service(root)
        with self._lock:
            return None if service is None else self._found(root, service)

    def kept(self, root: Path, id_: str) -> Conversation | None:
        """Return a kept conversation, the one that a turn runs in as it stands; None for none."""
        with self._lock:
            held = self._running.get(root)
            if held is not None and not held.turn.over and held.turn.conversation.id == id_:
                return held.turn.conversation
            current = self._current.get(root)
            if current is not None and current.id == id_:
                return current
            return Conversation.load(root, id_)

    def switched_on_before(self, root: Path) -> str | None:
        """Return the complete address that a changed service took the switch from, if any did."""
        with self._lock:
            return self._before.get(root)

    def set_service(self, root: Path, *, address: str, format: str, model: str) -> Service:
        """Set a project's service, and end the turn that runs with another one.

        Raises
        ------
        InvalidValueError, OSError
            As :func:`~nanopnp.agent.chat.service.set_service` does.
        """
        stood = read_service(root)
        made = services.set_service(root, address=address, format=format, model=model)
        with self._lock:
            if stood is not None and stood.on and not made.on:
                self._before[root] = stood.endpoint
            held = self._running.get(root)
            if held is not None and not held.turn.conversation.with_service(made):
                self._ended(held, "The assistant's service was changed.")
        self._told()
        return made

    def switch_on(self, root: Path, endpoint: str) -> None:
        """Let a project's requests go to the complete address that the user was shown.

        Raises
        ------
        InvalidValueError, OSError
            As :func:`~nanopnp.agent.chat.service.switch_on` does.
        """
        services.switch_on(root, endpoint)
        with self._lock:
            self._before.pop(root, None)
        self._told()

    def switch_off(self, root: Path) -> None:
        """Let no request of a project go out, and end the turn that runs.

        Raises
        ------
        OSError
            If the service's file cannot be written. The turn has ended also then.
        """
        words = "You switched the assistant off."
        # Before the file, which may wait for another program, and again for a turn begun since.
        self.end(root, words)
        try:
            services.switch_off(root)
        finally:
            with self._lock:
                self._before.pop(root, None)
                self.end(root, words)
            self._told()

    def undo(self, context: Context, step: str) -> Step | None:
        """Take back one edit of the assistant's, where it is the last step of the history.

        Raises
        ------
        InvalidValueError
            If it is not the last, or as :meth:`~nanopnp.gui.workbench.history.History.undo` does.
        """
        history = self._opened.history()
        if history is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        try:
            return history.undo(self._opened, context, expected=step)
        finally:
            context.changed(CONVERSATION_TOPIC)

    def stands(self, root: Path, step: str) -> Standing:
        """Return how an edit's step stands in the history of its project."""
        history = self._opened.histories.get(root)
        return "gone" if history is None else history.stands(step)

    def solves(
        self, context: Context, conversation: Conversation | None = None
    ) -> dict[str, SolveView]:
        """Return how each solve that a conversation asked for stands, by its request's id.

        The conversation is the current one where none is given.
        """
        if conversation is None and context.project is not None:
            conversation = self.conversation(context.project.root)
        if conversation is None:
            return {}
        return self._opened.requests.stands(context, asked_by(conversation))

    # What the workbench calls.

    def leave(self, root: Path) -> None:
        """End the turn of every project but the one at ``root``, which is the one open now."""
        with self._lock:
            for each in tuple(self._running):
                if each != root:
                    self.end(each, "Another project was opened.")

    def replaced(self, root: Path) -> None:
        """Forget what is held for a folder in which another project is made, and switch it off.

        The user switched the assistant on for the earlier project, and the service's file knows
        a project by its folder alone.
        """
        self.end(root, "Another project was made in this folder.")
        with self._lock:
            self._running.pop(root, None)
            self._before.pop(root, None)
            self._leave(root)
        try:
            services.switch_off(root)
        except (OSError, NanopnpError) as error:
            logger.warning("The assistant of %s cannot be switched off: %s", root, error)

    def stop(self) -> None:
        """End every turn as the workbench stops, and wait a moment for what is being written."""
        with self._lock:
            held = tuple(self._running.values())
            for each in held:
                self._ended(each, "The workbench was closed.")
        until = time.monotonic() + STOP_WAIT_S
        for each in held:
            each.thread.join(max(0.0, until - time.monotonic()))

    def _ended(self, held: _Running, words: str, *, forget: bool = False) -> None:
        try:
            held.turn.end(words, forget=forget)
        finally:
            # After the turn's end, so that a thread that wakes finds it over, and also where the
            # conversation's file cannot be deleted.
            waiting = held.hands.waiting
            if waiting is not None:
                waiting.settled.set()

    def _leave(self, root: Path) -> None:
        # With the lock held. The next words begin a new conversation, also after a restart.
        self._current[root] = None
        try:
            leave_conversations(root)
        except OSError as error:
            logger.warning("A conversation of %s cannot be marked as left: %s", root, error)

    def _continued(self, root: Path, service: Service) -> Conversation:
        found = self._found(root, service)
        # Read again, since the user may have deleted it from the disk, or gone on with it in
        # another workbench.
        kept = None if found is None else Conversation.load(root, found.id)
        return Conversation.begin(root, service) if kept is None else kept

    def _found(self, root: Path, service: Service) -> Conversation | None:
        # With the lock held.
        if root not in self._current:
            newest = next(iter(listed_conversations(root)), None)
            self._current[root] = None if newest is None else Conversation.load(root, newest.id)
        found = self._current[root]
        if found is None or found.left or not found.with_service(service):
            return None
        return found

    def _told(self) -> None:
        _publish(self._opened, (STATE_TOPIC, CONVERSATION_TOPIC))


def asked_by(conversation: Conversation) -> tuple[str, ...]:
    """Return the id of each request to solve that a conversation left, in order."""
    asked = [each.request for each in conversation.shown if isinstance(each, Solve)]
    return tuple(dict.fromkeys(asked))


class _Hands:
    # What one turn does to its project, in the turn's thread.

    def __init__(self, opened: Opened, root: Path, actor: str) -> None:
        self.turn: Turn | None = None
        self.waiting: Waiting | None = None
        self._opened = opened
        self._root = root
        self._actor = actor

    def told(self) -> None:
        _publish(self._opened, (STATE_TOPIC, CONVERSATION_TOPIC))

    def perform(self, name: str, arguments: Mapping[str, Any]) -> Done:
        call = begin(self._root, name, arguments, actor=self._actor)
        if isinstance(call, Outcome):
            return Done(call)
        if name not in OFFERED:
            # Not performed, though the library would carry some of them out.
            reason = NOT_IN_PAGE.get(name)
            return _refused(
                call,
                f"There is no action {name}."
                if reason is None
                else f"The assistant in the workbench does not have the action {name}. {reason}",
            )
        kind = ACTIONS[name].kind
        if kind == "change":
            return self._changed(call)
        if kind == "delete":
            return self._deleted(call)
        if kind == "solve":
            return self._asked(call)
        with TURN.beside():
            return Done(call.perform(PageSolves()))

    def now(self, item: str, path: str, field: str) -> object:
        """Return what the project's files hold for a number of an earlier answer."""
        if item == RESULTS:
            read = self._read("read_results", {})
            return None if read is None else results_value(read["results"], path)
        read = self._read("read_item", {"item": item, "path": path})
        if read is None:
            return None
        if path.startswith("variables."):
            return read["variables"][path.removeprefix("variables.")].get(field)
        rows = read["values"] if "values" in read else read["changes"]
        return rows[0].get(field) if rows else None

    def _read(self, name: str, arguments: Mapping[str, object]) -> dict[str, Any] | None:
        with TURN.beside():
            outcome = perform(self._root, name, arguments, actor=self._actor, record=False)
        return None if outcome.payload is None else json_ready(outcome.payload)

    @property
    def _left(self) -> bool:
        project = self._opened.project
        return self.turn is None or self.turn.over or project is None or project.root != self._root

    def _changed(self, call: Call) -> Done:
        opened, follow = self._opened, self._opened.follow
        # As a write of the page: what another program changed before is no part of the step.
        with follow.lock:
            history = opened.history()
            if self._left or history is None:
                return _refused(call, _LEFT)
            if ACTIONS[call.name].kind == "delete":
                try:
                    self._refuse_busy(_deletes(call))
                except InvalidValueError as error:
                    return _refused(call, str(error))
            with TURN.beside():
                _publish(opened, follow.catch_up(opened))
                context = Context(project=opened.project, host=Host(opened, PLUGIN, opened.events))
                with history.recording(context, _field_of(call), by=BY) as recording:
                    outcome = call.perform(PageSolves())
                    # The action opened the project for itself, so the server's own learns of it as
                    # of another program's, and the step keeps the topics for its undo.
                    for topic in follow.catch_up(opened):
                        context.changed(topic)
            step = recording.kept
            if call.name in ("new_study", "clone_study") and step is not None and step.item:
                # An earlier study's runs that failed are not the new one's.
                disown_runs(opened.queues_for(self._root), split_reference(step.item)[1])
            _publish(opened, context.topics)
            return self._done(call, outcome, step)

    def _done(self, call: Call, outcome: Outcome, step: Step | None) -> Done:
        answer = outcome.answer
        if step is None and (outcome.status != "done" or answer is None):
            return Done(outcome)
        # A change may stand though its call failed, such as one whose line was not recorded.
        failed = None if outcome.status == "done" else outcome.message
        if ACTIONS[call.name].kind == "delete":
            label = f"{BY}: Deletion" if step is None else step.label
            items = _deletes(call)
            deleted = Deletion(
                action=call.name,
                label=label,
                items=items,
                step=None if step is None else step.id,
                message=failed,
            )
            return Done(outcome, deleted)
        before = None if answer is None or answer.before is None else dict(answer.before)
        if step is None and before is None:
            return Done(outcome)
        problems = None if answer is None else answer.payload.get("problems")
        made = None if answer is None else answer.item
        path = (call.arguments or {}).get("path")
        edit = Edit(
            action=call.name,
            label=f"{BY}: No change" if step is None else step.label,
            step=None if step is None else step.id,
            item=made or (None if step is None else step.item),
            path=path if isinstance(path, str) else None,
            # In JSON's own forms, since a file of a project may hold a date.
            before=None if before is None else json_ready(before),
            after=self._after(made, before),
            problems=tuple(
                str(each["message"])
                for each in (problems if isinstance(problems, list) else [])
                if isinstance(each, dict)
            ),
            message=failed,
        )
        return Done(outcome, edit)

    def _after(
        self, item: str | None, before: Mapping[str, object] | None
    ) -> dict[str, Any] | None:
        project = self._opened.project
        if item is None or before is None or project is None:
            return None
        kind, name = split_reference(item)
        return json_ready({path: own_value(project, kind, name, path) for path in before})

    def _deleted(self, call: Call) -> Done:
        try:
            ACTIONS[call.name].arguments.model_validate(dict(call.arguments or {}))
        except ValidationError:
            # Which the action refuses in its own words, before it looks at the project.
            return Done(call.perform())
        items = _deletes(call)
        stays: DeletedStudy | None = None
        try:
            project = Project.open(self._root, index=False)
            missing = [each for each in items if not _holds(project, each)]
            if not missing:
                self._refuse_busy(items)
                stays = _check_deletion(call.name, project, items)
        except (NanopnpError, OSError, ValueError) as error:
            return _refused(call, str(error))
        if missing:
            return _refused(call, f"The project holds no {listed(missing, 'or')}.")
        waiting = Waiting(call.name, items)
        if stays is not None:
            waiting.runs, waiting.sweeps = len(stays.runs), len(stays.sweeps)
        self.waiting = waiting
        if self._left:
            # The turn ended before what waits could be seen from outside.
            waiting.settled.set()
        self.told()
        # No lock is held, so that the user goes on working meanwhile.
        waiting.settled.wait()
        self.waiting = None
        self.told()
        if not waiting.yes:
            return _refused(call, _LEFT if self._left else _DECLINED)
        return self._changed(call)

    def _refuse_busy(self, items: Sequence[str]) -> None:
        # As the page's own deletions are refused, since the library knows nothing of the queue.
        for each in items:
            refuse_busy(self._opened.queues_for(self._root), each, "delete")

    def _asked(self, call: Call) -> Done:
        # What it would build takes seconds to work out, so the page's writes go on meanwhile.
        with TURN.beside():
            found = call.propose(funded=False)
        if isinstance(found, Outcome):
            return Done(call.end(found))
        with self._opened.follow.lock:
            if self._left:
                return _refused(call, _LEFT)
            outcome, left = request(call, *found)
            _publish(self._opened, self._opened.follow.catch_up(self._opened))
        if left is None:
            return Done(outcome)
        waits = Solve(
            action=call.name, request=left.id, study=left.study, what=left.what, run=left.run
        )
        return Done(outcome, waits)


def _refused(call: Call, words: str) -> Done:
    return Done(call.end(Outcome("refused", message=words)))


def _field_of(call: Call) -> dict[str, object]:
    # What names the step: the item and the path of a value that is set, under the names that the
    # history reads. Any other action has the history name the step by the files that it changed,
    # among them expose_value, which sets no value at its path.
    given = call.arguments or {}
    path, item = given.get("path"), given.get("item")
    if path is None or call.name not in ("set_value", "reset_value"):
        return {}
    kind, name = given.get("kind"), given.get("name")
    return {"item": f"{kind}/{name}" if item is None else item, "path": path}


def _deletes(call: Call) -> tuple[str, ...]:
    # The items of a deletion whose arguments read.
    given: Mapping[str, Any] = call.arguments or {}
    if call.name == "delete_study":
        return (f"study/{given['study'].removeprefix('study/')}",)
    if call.name == "delete_model":
        return (f"{given['kind']}/{given['name']}",)
    return tuple(dict.fromkeys(given["models"]))


def _check_deletion(name: str, project: Project, items: Sequence[str]) -> DeletedStudy | None:
    # Refuses what the deletion would be refused for, so that the user is not asked for nothing,
    # and returns what stays of a study.
    if name == "delete_study":
        return project.studies.delete(split_reference(items[0])[1], check=True)
    models: list[tuple[ModelKind, str]] = []
    for each in items:
        kind, named = split_reference(each)
        if kind == "study":
            raise InvalidValueError(f"{each} is a study. This action deletes models alone.")
        models.append((kind, named))
    if name == "delete_model":
        project.models.delete(*models[0], check=True)
    else:
        project.models.tidy(models, check=True)
    return None


def _holds(project: Project, item: str) -> bool:
    kind, name = split_reference(item)
    return name in project.items(kind)


def _publish(opened: Opened, topics: Sequence[str]) -> None:
    if topics and opened.events is not None:
        opened.events.publish(topics)
