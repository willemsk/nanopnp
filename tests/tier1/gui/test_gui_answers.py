"""VER-122: the component tests' recorded answers are what the workbench's server gives today.

``just web-answers <folder>`` records a folder through this module's own fixture, before the
tests below compare it, and ``just web-answers writes`` the arguments of each write.
"""

from __future__ import annotations

import copy
import inspect
import sys
from collections.abc import Callable, Iterator
from dataclasses import replace

import pytest
from pydantic import JsonValue

from nanopnp.core.plugins import Handler
from nanopnp.gui.workbench.states import SHARED, SOLVED
from tests.conftest import RECORD_ANSWERS
from tests.gui.gui_answers import (
    ANSWERS,
    FOLDER_STATES,
    INDEX,
    SITES,
    Answer,
    Index,
    differing,
    folders,
    index_of,
    live,
    outline,
    record,
    record_writes,
    recorded,
    recorded_writes,
    registered_writes,
    standing,
    taken,
    unlike,
    unread,
)
from tests.gui.gui_server import PORE, Served, Servers

MOST_BYTES = 8_000_000
SLOW_STATES = {SOLVED, SHARED, PORE}
"""The states whose builds take 15 s or more, whose cases CI runs and the push gate does not."""

FOLDERS = [
    pytest.param(folder, marks=[pytest.mark.ci] if folder.split("/")[1] in SLOW_STATES else [])
    for folder in folders()
]
RECORDED_WRITES = "writes"
"""What ``--record-answers`` is given to record the arguments of the writes, and no folder."""
SERVED = "panes/charged-tube"
"""The folder that holds the frame's own reads, a form's among them."""


class Asked:
    """The file's servers, never reset and never written to, and their answers, each asked once.

    A fixture plugin's read may change what its next ones answer, as the gallery's outline gives
    its marks their vertices, so a folder's reads are asked together, in its index's order, and a
    folder is recorded from a server of its own.
    """

    def __init__(self, servers: Servers, recording: str | None) -> None:
        self._servers = servers
        self._held: dict[str, dict[str, Answer]] = {}
        named = [] if recording in (None, RECORDED_WRITES) else [recording]
        for folder in folders() if recording == "all" else named:
            record(folder, self._served(folder, own="recorder"))

    def _served(self, folder: str, own: str | None = None) -> Served:
        plugin = index_of(folder).plugin
        site = None if plugin is None else SITES[plugin]
        return self._servers.get(folder.split("/")[1], site, own)

    def live(self, folder: str, key: str) -> Answer:
        if folder not in self._held:
            served = self._served(folder)
            stands = standing(served)
            self._held[folder] = {
                read: live(served, read, entry.type, stands)
                for read, entry in index_of(folder).answers.items()
            }
        return self._held[folder][key]


@pytest.fixture(scope="module")
def asked(
    tmp_path_factory: pytest.TempPathFactory, request: pytest.FixtureRequest
) -> Iterator[Asked]:
    if sys.platform != "linux":
        pytest.skip("the answers are recorded, and compared, on Linux")
    servers = Servers(tmp_path_factory)
    try:
        yield Asked(servers, request.config.getoption(RECORD_ANSWERS))
    finally:
        servers.close()


# -- (a) ------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def indexes(request: pytest.FixtureRequest) -> dict[str, Index]:
    # A folder just recorded is read as it was written.
    if request.config.getoption(RECORD_ANSWERS):
        request.getfixturevalue("asked")
    return {folder: index_of(folder) for folder in folders()}


def test_ver122_a_each_folder_is_named_after_the_one_state_its_answers_come_from(
    indexes: dict[str, Index],
) -> None:
    # Answers of two states in one folder would describe two projects on one page.
    assert indexes
    assert {folder.split("/", 1)[1] for folder in indexes} <= set(FOLDER_STATES)
    assert {index.plugin for index in indexes.values()} <= {None, *SITES}


def test_ver122_a_each_file_is_named_and_each_entry_has_its_file_or_one_that_answers_for_it(
    indexes: dict[str, Index],
) -> None:
    # A file no entry names is compared with nothing, and falls behind the server unseen.
    named = {ANSWERS / folder / INDEX for folder in indexes}
    unanswered = []
    for folder, index in indexes.items():
        for key, entry in index.answers.items():
            if entry.file is not None and entry.like is None:
                named.add(ANSWERS / folder / entry.file)
                continue
            other, _, read = (entry.like or "").partition(":")
            found = indexes[other].answers.get(read) if other in indexes else None
            if (
                entry.file is not None
                or found is None
                or found.file is None
                or (found.model, found.type) != (entry.model, entry.type)
            ):
                unanswered.append(f"{folder}: {key}")
    assert unanswered == []
    assert {path for path in ANSWERS.rglob("*") if path.is_file()} == named


def test_ver122_a_the_folders_together_hold_8_mb_at_most(indexes: dict[str, Index]) -> None:
    assert sum(path.stat().st_size for path in ANSWERS.rglob("*") if path.is_file()) <= MOST_BYTES


# -- (b), (c) -------------------------------------------------------------------------------------


@pytest.mark.parametrize("folder", FOLDERS)
def test_ver122_b_each_answer_and_its_live_read_are_read_and_written_back_by_the_servers_model(
    asked: Asked, folder: str
) -> None:
    # A field the server renamed would stand in the recorded answer, and the page draw it still.
    wrong = []
    for key, entry in index_of(folder).answers.items():
        if entry.model is None:
            continue
        for side, answer in (
            ("live", asked.live(folder, key)),
            *([("recorded", recorded(folder, entry))] if entry.file is not None else []),
        ):
            said = unread(entry.model, answer.value)
            if said is not None:
                wrong.append(f"{key}, {side}: {said}")
    assert wrong == []


def _compared(key: str, answer: Answer, now: Answer) -> str | None:
    if answer.media != now.media and answer.type == "file":
        return f"{answer.media} is sent as {now.media}"
    # A fixture plugin's front end is what the tests draw with: its old source is an old plugin.
    if key.startswith("plugins/"):
        return None if answer.body == now.body else "the plugin's file has changed"
    if answer.type == "file":
        return None
    if answer.dtypes != now.dtypes:
        return f"the arrays are {answer.dtypes} and {now.dtypes}"
    return differing(outline(answer.value), outline(now.value))


@pytest.mark.parametrize("folder", FOLDERS)
def test_ver122_c_each_recorded_answer_has_the_outline_of_its_live_read(
    asked: Asked, folder: str
) -> None:
    # A column, a tool or a label the server changed would leave the component tests on the old one.
    wrong = []
    for key, entry in index_of(folder).answers.items():
        if entry.file is not None:
            said = _compared(key, recorded(folder, entry), asked.live(folder, key))
            if said is not None:
                wrong.append(f"{key}: {said}")
    assert wrong == [], "record the folder again with `uv run just web-answers <folder>`"


# -- (d) ------------------------------------------------------------------------------------------


def _picked(answer: Answer, *names: str) -> list[dict[str, JsonValue]]:
    assert isinstance(answer.value, list)
    found = []
    for each in answer.value:
        assert isinstance(each, dict)
        found.append({name: each.get(name) for name in names} if names else each)
    return found


def test_ver122_d_the_glossarys_terms_equal_the_servers(asked: Asked) -> None:
    key = "frame/glossary"
    kept = recorded(SERVED, index_of(SERVED).answers[key])
    assert _picked(kept) == _picked(asked.live(SERVED, key))


def _terms(value: object) -> Iterator[str]:
    if isinstance(value, dict):
        term = value.get("term")
        if isinstance(term, str) and "kind" in value and "label" in value:
            yield term
        for each in value.values():
            yield from _terms(each)
    elif isinstance(value, list):
        for each in value:
            yield from _terms(each)


def test_ver142_c_each_term_that_a_recorded_forms_label_names_is_in_the_glossary() -> None:
    # A form's own field, which no case path names, may name a term too.
    kept = recorded(SERVED, index_of(SERVED).answers["frame/glossary"])
    listed = {each["id"] for each in _picked(kept)}
    named = {
        term
        for folder in folders()
        for entry in index_of(folder).answers.values()
        if entry.file is not None and entry.type == "json"
        for term in _terms(recorded(folder, entry).value)
    }
    assert {"isolevel", "registration-residues", "continuation", "correction"} <= named
    assert named <= listed


def test_ver122_d_each_settings_section_title_scope_and_choices_equal_the_servers(
    asked: Asked,
) -> None:
    key = "frame/settings"
    names = ("id", "section", "title", "scope", "choices")
    kept = recorded(SERVED, index_of(SERVED).answers[key])
    assert _picked(kept, *names) == _picked(asked.live(SERVED, key), *names)


# -- (e) ------------------------------------------------------------------------------------------


FORM = "panes/form?item=study/charged-tube&tool=panes:served"


def _first_field(value: JsonValue) -> dict[str, JsonValue]:
    field = value["sections"][0]["fields"][0]  # type: ignore[index, call-overload]
    assert isinstance(field, dict)
    return field


def _renamed_key(value: JsonValue) -> None:
    field = _first_field(value)
    field["names"] = field.pop("label")


def _renamed_id(value: JsonValue) -> None:
    _first_field(value)["id"] = "panes.counted"


def _dropped_field(value: JsonValue) -> None:
    del value["sections"][0]["fields"][0]  # type: ignore[index, call-overload, union-attr, arg-type]


@pytest.mark.parametrize(
    ("change", "named"),
    [
        pytest.param(_renamed_key, "stands on one side alone", id="a key renamed"),
        pytest.param(_renamed_id, "/id is", id="a field's id renamed"),
        pytest.param(_dropped_field, "members", id="a field dropped"),
    ],
)
def test_ver122_e_a_changed_copy_of_a_form_fails_its_comparison(
    asked: Asked, change: Callable[[JsonValue], None], named: str
) -> None:
    # A comparison that passes a copy so changed would pass the server's own change too.
    now = asked.live(SERVED, FORM)
    kept = recorded(SERVED, index_of(SERVED).answers[FORM])
    value = copy.deepcopy(kept.value)
    change(value)
    assert _compared(FORM, kept, now) is None
    assert named in (_compared(FORM, replace(kept, value=value), now) or "")


def test_ver122_e_an_answer_of_another_model_fails_its_comparison() -> None:
    key = "frame/project"
    kept = recorded(SERVED, index_of(SERVED).answers[key])
    assert unread("gui.workbench.frame.ProjectView", kept.value) is None
    assert unread("gui.workbench.forms.ServedForm", kept.value) is not None


# -- (f) ------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def handlers(
    tmp_path_factory: pytest.TempPathFactory, request: pytest.FixtureRequest
) -> dict[str, Handler]:
    found = registered_writes(tmp_path_factory.mktemp("writes"))
    if request.config.getoption(RECORD_ANSWERS) in ("all", RECORDED_WRITES):
        record_writes(found)
    return found


def test_ver122_f_each_write_is_recorded_with_the_arguments_its_handler_takes(
    handlers: dict[str, Handler],
) -> None:
    # The component tests refuse a write by this file, where the server refuses it by the handler.
    said = unlike(recorded_writes(), taken(handlers))
    assert said == [], "record them again with `uv run just web-answers writes`"


PICK = "meso/pick"


def _renamed(parameters: list[inspect.Parameter]) -> None:
    parameters[-1] = parameters[-1].replace(name="renamed")


def _removed(parameters: list[inspect.Parameter]) -> None:
    del parameters[-1]


def _added(parameters: list[inspect.Parameter]) -> None:
    parameters.append(inspect.Parameter("added", inspect.Parameter.KEYWORD_ONLY, default=None))


def _newly_required(parameters: list[inspect.Parameter]) -> None:
    parameters[-1] = parameters[-1].replace(default=inspect.Parameter.empty)


@pytest.mark.parametrize("change", [_renamed, _removed, _added, _newly_required])
def test_ver122_f_an_argument_renamed_removed_added_or_newly_required_is_found(
    handlers: dict[str, Handler], change: Callable[[list[inspect.Parameter]], None]
) -> None:
    # The handler reads as one whose source was so edited.
    def edited(*_: object, **__: object) -> None: ...

    signature = inspect.signature(handlers[PICK])
    parameters = list(signature.parameters.values())
    change(parameters)
    edited.__signature__ = signature.replace(parameters=parameters)  # type: ignore[attr-defined]
    (said,) = unlike(taken(handlers), taken({**handlers, PICK: edited}))
    assert said.startswith(PICK)


def test_ver122_f_a_write_added_or_removed_is_found(handlers: dict[str, Handler]) -> None:
    now = taken(handlers)
    less = {name: each for name, each in now.items() if name != PICK}
    (removed,), (added,) = unlike(now, less), unlike(less, now)
    assert removed.startswith(PICK) and removed.endswith("is None")
    assert added.startswith(f"{PICK} is recorded as None")
