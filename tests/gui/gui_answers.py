"""The recorded answers of the workbench's component tests: read, recorded and compared.

A folder of ``web/tests/answers/``, ``<suite>/<state>/``, holds what the workbench's server
answers on one fixture state, and its ``index.json`` names each answer by its read. The recorder
and the guard of ``tests/tier1/gui/test_gui_answers.py`` share these helpers, so that an answer
is recorded by the same steps as the live one it is compared with.
``web/tests/writes.json`` holds the arguments of each write, from the handlers registered.
``python -m tests.gui.gui_answers <folder>`` lays a folder's JSON out as it is recorded, with no
server: after a rebase, take one side's files and run it.
"""

from __future__ import annotations

import inspect
import json
import re
import struct
import sys
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from typing import Any, Literal
from urllib.parse import quote, urlencode

from pydantic import BaseModel, ConfigDict, Field, JsonValue, TypeAdapter

from nanopnp.core.plugins import WORKBENCH_PLUGINS, Handler, workbench_plugins
from nanopnp.core.public import __version__
from nanopnp.gui.web.study import NOT_KNOWN
from nanopnp.gui.workbench import frame
from nanopnp.gui.workbench.app import PACKAGE, _unbound, register_own
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import SHARED, SOLVED, STATES, Workbench
from nanopnp.gui.workbench.suites import SIDES
from nanopnp.gui.workbench.suites.study import TIME_UNKNOWN
from nanopnp.pipeline.registrar import Registrar
from tests import REPOSITORY
from tests.gui.gui_frame import PANES_SITE
from tests.gui.gui_server import (
    ASKED,
    ASSISTED,
    EMPTY_PROJECT,
    GALLERY_SITE,
    PORE,
    Served,
    Site,
    fetched,
    script,
    until,
)

ANSWERS = REPOSITORY / "web" / "tests" / "answers"
INDEX = "index.json"
WRITES = REPOSITORY / "web" / "tests" / "writes.json"
"""The arguments of each write, by which the component tests refuse one the server would."""
SITES: dict[str, Site] = {site.name: site for site in (GALLERY_SITE, PANES_SITE)}
"""The fixture plugins. A component test sends the writes of these and of the workbench alone."""
FOLDER_STATES = (*STATES, SOLVED, SHARED, PORE, ASKED, ASSISTED, EMPTY_PROJECT)
"""The states a folder may be named after."""

ROOT = "/project"
"""The open project's folder in every recorded answer."""
VERSION = "0.0.0"
"""The package's version in every recorded answer."""
WIDTH = 120
"""The longest line, less its indent, that an object or an array holding others is kept on."""
UNFINISHED = tuple(each.encode() for each in (NOT_KNOWN, TIME_UNKNOWN, '"working":true'))
"""What *Points* and Sweep's form say of a sweep whose plan is not known yet, and what a request of
an assistant holds while it is worked out."""
_RUN_ID = re.compile(r"\b[0-9a-f]{12}\b")
"""What names a run's folder, which differs from build to build."""

type Media = Literal["json", "arrays", "file"]


class Entry(BaseModel):
    """One answer of an index: its file, or the entry of another folder that answers for it."""

    model_config = ConfigDict(extra="forbid")

    file: str | None = None
    like: str | None = None
    type: Media
    model: str | None = None
    media: str | None = None


class Index(BaseModel):
    """A folder's index: the fixture plugin its server holds, and its answers by their reads."""

    model_config = ConfigDict(extra="forbid")

    plugin: str | None
    answers: dict[str, Entry] = Field(min_length=1)


@dataclass(frozen=True)
class Answer:
    """An answer: its JSON value or its arrays' head, its arrays' dtypes, its media type, its body.

    ``value`` is None for a file, and ``dtypes`` empty for anything but arrays.
    """

    type: Media
    value: JsonValue
    dtypes: dict[str, str]
    media: str
    body: bytes


def folders() -> list[str]:
    """Return each folder of answers, ``<suite>/<state>``, by name."""
    return sorted(path.parent.relative_to(ANSWERS).as_posix() for path in ANSWERS.rglob(INDEX))


def index_of(folder: str) -> Index:
    """Return the index of ``folder``."""
    return Index.model_validate_json((ANSWERS / folder / INDEX).read_text(encoding="utf-8"))


def recorded(folder: str, entry: Entry) -> Answer:
    """Return the answer ``entry`` of ``folder`` names, read from its file."""
    assert entry.file is not None, "an entry with no file of its own holds no answer"
    return _answer(entry.type, entry.media or "", (ANSWERS / folder / entry.file).read_bytes())


def _answer(kind: Media, media: str, body: bytes) -> Answer:
    if kind == "file":
        return Answer(kind, None, {}, media, body)
    if kind == "json":
        return Answer(kind, json.loads(body), {}, media, body)
    lead, _ = _parted(body)
    dtypes = {each["name"]: each["dtype"] for each in lead["arrays"]}
    return Answer(kind, lead["head"], dtypes, media, body)


# -- What stands for what each build changes -------------------------------------------------------


@dataclass(frozen=True)
class Standing:
    """The pairs of what each build changes and what stands for it, in the order they apply."""

    pairs: tuple[tuple[str, str], ...]

    def put(self, value: JsonValue) -> JsonValue:
        """Return ``value`` with each string, a key among them, as it is recorded."""
        return _each_text(value, self._put)

    def back(self, text: str) -> str:
        """Return ``text``, a value of a recorded read's query, as the live server is asked it."""
        for live, stands in self.pairs:
            text = text.replace(stands, live)
        return text

    def _put(self, text: str) -> str:
        for live, stands in self.pairs:
            text = text.replace(live, stands)
        return text


def _each_text(value: JsonValue, change: Callable[[str], str]) -> JsonValue:
    if isinstance(value, str):
        return change(value)
    if isinstance(value, list):
        return [_each_text(each, change) for each in value]
    if isinstance(value, dict):
        return {change(key): _each_text(each, change) for key, each in value.items()}
    return value


def standing(served: Served) -> Standing:
    """Return what stands, in ``served``'s recorded answers, for what its build made."""
    pairs = [(str(served.root), ROOT)] if served.root is not None else []
    status, _, body = fetched(served, "GET", "/api/read/analysis/tree")
    runs = _RUN_ID.findall(body.decode("utf-8")) if status == 200 else []
    pairs += [(run, f"{k:012d}") for k, run in enumerate(dict.fromkeys(runs), start=1)]
    pairs += [(key, f"{k:064d}") for k, key in enumerate(_agreed(served), start=1)]
    return Standing((*pairs, (__version__, VERSION)))


def _agreed(served: Served) -> list[str]:
    # The key of each request, once it is worked out: a hash that the scan for secrets would take
    # for one.
    body = b""

    def whole() -> bool:
        nonlocal body
        _, _, body = fetched(served, "GET", "/api/read/frame/requests")
        return not any(each in body for each in UNFINISHED)

    until(whole, "what the requests build")
    return [each["key"] for each in json.loads(body)["value"]["requests"] if each["key"]]


# -- The live answer and its record ----------------------------------------------------------------


def _address(key: str, stands: Standing) -> str:
    # The listing and a plugin's file are asked for as they are; any other key is a read, and what
    # stands for a build's own is put back in its values alone: `/project` ends a read's name too.
    if key.startswith(("api/", "plugins/")):
        return f"/{quote(key)}"
    name, _, query = key.partition("?")
    pairs = [each.partition("=")[::2] for each in query.split("&")] if query else []
    assert pairs == sorted(pairs), f"the read {key} has its query out of order: sort it by name"
    asked = [(name, stands.back(value)) for name, value in pairs]
    return f"/api/read/{name}" + (f"?{urlencode(asked)}" if asked else "")


def live(served: Served, key: str, kind: Media, stands: Standing) -> Answer:
    """Return what ``served`` answers now to ``key``, a recorded read, as it would be recorded.

    A plan or a request that is still being worked out is asked for until it is known.
    """
    status, media, body = fetched(served, "GET", _address(key, stands))
    if kind == "json" and any(each in body for each in UNFINISHED):

        def whole() -> bool:
            nonlocal status, media, body
            status, media, body = fetched(served, "GET", _address(key, stands))
            return not any(each in body for each in UNFINISHED)

        until(whole, f"the plan behind {key}")
    assert status == 200, f"the read {key} answered {status}: {body[:400]!r}"
    if kind == "file":
        return _answer(kind, media, body)
    if kind == "json":
        value = json.loads(body)
        value = stands.put(value if key.startswith("api/") else value["value"])
        return _answer(kind, media, laid_out(value).encode("utf-8"))
    lead, blocks = _parted(body)
    head = json.dumps(stands.put(lead), ensure_ascii=False).encode("utf-8")
    start = struct.pack("<I", len(head)) + head
    return _answer(kind, media, start + b"\0" * (-len(start) % 8) + blocks)


# An arrays body's JSON lead and its arrays' bytes, as `interface.Arrays.encode` laid them out.
def _parted(body: bytes) -> tuple[dict[str, Any], bytes]:
    (length,) = struct.unpack_from("<I", body)
    end = 4 + length
    lead: dict[str, Any] = json.loads(body[4:end])
    return lead, body[end + (-end % 8) :]


def record(folder: str, served: Served) -> None:
    """Write each answer ``folder``'s index names a file for, as ``served`` gives it now.

    A file no entry names any more is deleted, and the index is written again, each file's media
    type in its entry.
    """
    index, stands = index_of(folder), standing(served)
    at = ANSWERS / folder
    for key, entry in index.answers.items():
        if entry.file is None:
            continue
        answer = live(served, key, entry.type, stands)
        (at / entry.file).write_bytes(answer.body)
        entry.media = answer.media if entry.type == "file" else None
    named = {INDEX, *(entry.file for entry in index.answers.values())}
    for path in at.iterdir():
        if path.name not in named:
            path.unlink()
    (at / INDEX).write_text(laid_out(_written(index)), encoding="utf-8", newline="\n")


# An entry as it is written by hand: `model` always, any other key where it is set.
def _written(index: Index) -> dict[str, JsonValue]:
    return {
        "plugin": index.plugin,
        "answers": {
            key: {
                name: value
                for name, value in entry.model_dump().items()
                if value is not None or name == "model"
            }
            for key, entry in index.answers.items()
        },
    }


# -- What each write takes -------------------------------------------------------------------------


class Takes(BaseModel):
    """The arguments of a write, by name: those it must be sent, and those it may be.

    ``others`` says that its handler takes an argument of any other name too.
    """

    model_config = ConfigDict(extra="forbid")

    required: list[str]
    optional: list[str]
    others: bool


def registered_writes(folder: Path) -> dict[str, Handler]:
    """Return the handler of each write by ``<plugin>/<name>``, registered as the server does.

    They are the workbench's own and those of the fixture plugins, which are written into
    ``folder``. No front end need be built, and the registry is left as it was.
    """
    # Loaded outside the block, which would forget what an installed extension registers.
    workbench_plugins()
    with WORKBENCH_PLUGINS.scoped():
        opened = Opened(Workbench("writes"))
        # What the front end's build writes of each own plugin, as far as its writes need it.
        for name in SIDES:
            (folder / "plugins" / name).mkdir(parents=True)
            (folder / "plugins" / name / "plugin.json").write_text('{"api": 0}', encoding="utf-8")
        register_own(folder, opened)
        frame.register(opened, folder, stop=lambda: None)
        for name, site in SITES.items():
            site.write(folder / name)
            (source,) = (folder / name).glob("*.py")
            registrar = Registrar(name, "1.0", source.stem, record=lambda _: None)
            script(source, f"{source.stem}_writes").register(registrar)
        return {
            f"{name}/{write}": handler
            for name, plugin in WORKBENCH_PLUGINS.items()
            if plugin.package == PACKAGE or name in SITES
            for write, handler in plugin.writes.items()
        }


def takes(handler: Handler) -> Takes:
    """Return what ``handler`` takes, each argument asked of the server's own check of a write."""

    def refused(*names: str) -> bool:
        return _unbound(handler, Context(), dict.fromkeys(names)) is not None

    _, *parameters = inspect.signature(handler).parameters.values()
    named = [
        each.name for each in parameters if each.kind not in (each.VAR_POSITIONAL, each.VAR_KEYWORD)
    ]
    assert not refused(*named), f"{handler} takes an argument that no write can name"
    # The component tests refuse this name by itself, of a handler that takes others too.
    assert refused(*named, "context"), f"{handler} takes a value named context"
    required = [name for name in named if refused(*(each for each in named if each != name))]
    return Takes(
        required=required,
        optional=[name for name in named if name not in required],
        others=not refused(*named, "an argument of no handler"),
    )


def taken(handlers: Mapping[str, Handler]) -> dict[str, Takes]:
    """Return what each write of ``handlers`` takes, by name, in the order ``WRITES`` has them."""
    return {name: takes(handlers[name]) for name in sorted(handlers)}


def record_writes(handlers: Mapping[str, Handler]) -> None:
    """Write what each write of ``handlers`` takes to ``WRITES``."""
    value: JsonValue = {name: each.model_dump() for name, each in taken(handlers).items()}
    WRITES.write_text(laid_out(value), encoding="utf-8", newline="\n")


def recorded_writes() -> dict[str, Takes]:
    """Return what each write takes by ``WRITES``."""
    return TypeAdapter(dict[str, Takes]).validate_json(WRITES.read_text(encoding="utf-8"))


def unlike(kept: Mapping[str, Takes], now: Mapping[str, Takes]) -> list[str]:
    """Say of each write that ``kept`` and ``now`` have differently what each says of it."""
    return [
        f"{name} is recorded as {kept.get(name)} and is {now.get(name)}"
        for name in sorted({*kept, *now})
        if kept.get(name) != now.get(name)
    ]


# -- How its JSON is laid out ----------------------------------------------------------------------


def laid_out(value: JsonValue) -> str:
    """Return ``value`` as the JSON text of an answer's file, a table's row to a line.

    An array or object stands on one line where it holds plain values alone, where it is a row of
    them or of cells, or where it fits in ``WIDTH``; any other, and the file's own, has a line for
    each member, so that a changed value shows as a changed row.
    """
    return f"{_laid(value, 0, row=False)}\n"


def _laid(value: JsonValue, depth: int, *, row: bool) -> str:
    line = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, dict | list) or not value:
        return line
    if depth and (_plain(value) or len(line) <= WIDTH or (row and _cells(value))):
        return line
    if isinstance(value, dict):
        members = [
            f"{json.dumps(key, ensure_ascii=False)}: {_laid(each, depth + 1, row=False)}"
            for key, each in value.items()
        ]
    else:
        members = [_laid(each, depth + 1, row=True) for each in value]
    start = "\n" + " " * (depth + 1)
    body = f",{start}".join(members)
    return f"{line[0]}{start}{body}\n{' ' * depth}{line[-1]}"


def _plain(value: JsonValue) -> bool:
    if not isinstance(value, dict | list):
        return True
    members = value.values() if isinstance(value, dict) else value
    return not any(isinstance(each, dict | list) for each in members)


# A row's cells are plain values, or objects of them. An array of points is no row.
def _cells(value: JsonValue) -> bool:
    return isinstance(value, list) and all(
        not isinstance(each, list) and _plain(each) for each in value
    )


def lay_out(folder: str) -> None:
    """Write ``folder``'s index and JSON answers again as ``laid_out`` gives them, values kept."""
    at = ANSWERS / folder
    answers = index_of(folder).answers.values()
    for name in {INDEX, *(each.file for each in answers if each.file and each.type == "json")}:
        value = json.loads((at / name).read_text(encoding="utf-8"))
        (at / name).write_text(laid_out(value), encoding="utf-8", newline="\n")


# -- By its model ----------------------------------------------------------------------------------


def unread(name: str, value: JsonValue) -> str | None:
    """Say how the server's model ``name`` differs from ``value`` it read, or None where equal.

    ``name`` is a path under ``nanopnp``, with ``[]`` after it for a list of the model and ``{}``
    for a tool's state by item and tool. A key left out counts as null.
    """
    path = name.removesuffix("[]").removesuffix("{}")
    module, _, attribute = path.rpartition(".")
    model: Any = getattr(import_module(f"nanopnp.{module}"), attribute)
    shape = model
    if name.endswith("[]"):
        shape = list[model]
    elif name.endswith("{}"):
        shape = dict[str, dict[str, model]]
    adapter = TypeAdapter(shape)
    if value is None:
        return None
    try:
        written = adapter.dump_python(adapter.validate_python(value), mode="json")
    except ValueError as error:
        return f"{name} does not read it: {error}"
    return next(_unequal(_pruned(value), _pruned(written)), None)


def _pruned(value: JsonValue) -> JsonValue:
    if isinstance(value, dict):
        return {key: _pruned(each) for key, each in value.items() if each is not None}
    return [_pruned(each) for each in value] if isinstance(value, list) else value


def _unequal(a: JsonValue, b: JsonValue, at: str = "") -> Iterator[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        for key in dict.fromkeys((*a, *b)):
            if key not in a or key not in b:
                yield f"{at}/{key} stands on one side alone"
            else:
                yield from _unequal(a[key], b[key], f"{at}/{key}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for k, (one, other) in enumerate(zip(a, b, strict=True)):
            yield from _unequal(one, other, f"{at}/{k}")
    elif a != b:
        yield f"{at or '/'} is {a!r} and is written back {b!r}"


# -- By its outline --------------------------------------------------------------------------------

NAMING = frozenset(
    {
        *("id", "item", "path", "kind", "tool", "suite", "icon", "role", "command"),
        *("title", "label", "columns", "topics", "accepts", "writes"),
    }
)
"""The keys whose texts are compared, their digits left out."""
PLACED = ("id", "item", "path")
"""The keys whose carriers are compared one by one, in their order."""


@dataclass(frozen=True)
class Placed:
    """The outlines of a list whose members each carry a key of ``PLACED``, in their order."""

    members: tuple[object, ...]


def outline(value: JsonValue, naming: bool = False) -> object:
    """Return ``value`` with each number and running text by its kind alone.

    A key and the text of a ``NAMING`` key stay, the text less its digits. A list whose members
    each carry a ``PLACED`` key, or that a ``NAMING`` key holds, keeps its members in order; any
    other holds each outline its members have, once.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        return "a switch"
    if isinstance(value, int | float):
        return "a number"
    if isinstance(value, str):
        return f"the text {re.sub(r'[0-9]', '', value)!r}" if naming else "a text"
    if isinstance(value, dict):
        return {key: outline(each, naming or key in NAMING) for key, each in value.items()}
    members = [outline(each, naming) for each in value]
    placed = all(isinstance(each, dict) and any(key in each for key in PLACED) for each in value)
    if naming or (value and placed):
        return Placed(tuple(members))
    distinct: list[object] = []
    for each in members:
        if each not in distinct:
            distinct.append(each)
    return distinct


def differing(a: object, b: object, at: str = "") -> str | None:
    """Say where the outlines ``a`` and ``b`` first differ, or None; null stands for any kind."""
    if a is None or b is None:
        return None
    if isinstance(a, dict) and isinstance(b, dict):
        for key in dict.fromkeys((*a, *b)):
            if key not in a or key not in b:
                return f"{at}/{key} stands on one side alone"
            found = differing(a[key], b[key], f"{at}/{key}")
            if found is not None:
                return found
        return None
    # An empty list is of any members' kind, and holds none to compare with.
    if a == [] and isinstance(b, Placed):
        a = Placed(())
    if b == [] and isinstance(a, Placed):
        b = Placed(())
    if isinstance(a, Placed) and isinstance(b, Placed):
        if len(a.members) != len(b.members):
            return f"{at} holds {len(a.members)} members and {len(b.members)}"
        pairs = enumerate(zip(a.members, b.members, strict=True))
        return next(
            (found for k, (x, y) in pairs if (found := differing(x, y, f"{at}/{k}")) is not None),
            None,
        )
    if isinstance(a, list) and isinstance(b, list):
        for one, others in ((a, b), (b, a)):
            for each in one:
                tried = [differing(each, other, f"{at}/*") for other in others]
                if None not in tried:
                    return tried[0] if tried else f"{at} holds members on one side alone"
        return None
    return None if a == b else f"{at or '/'} is {_said(a)} and {_said(b)}"


def _said(outlined: object) -> str:
    if isinstance(outlined, dict):
        return "an object"
    return "a list" if isinstance(outlined, list | Placed) else str(outlined)


if __name__ == "__main__":
    for named in sys.argv[1:] or folders():
        lay_out(named)
