"""The rebuilt workbench's server side: its page, its plugins' files and the one channel to them."""

from __future__ import annotations

import inspect
import json
import logging
from collections.abc import AsyncIterator, Callable, Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.sse import EventSourceResponse, ServerSentEvent
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import FormData, UploadFile
from starlette.exceptions import HTTPException

from nanopnp.core.errors import InvalidValueError, MissingFileError, NanopnpError
from nanopnp.core.plugins import (
    WORKBENCH_PLUGINS,
    Handler,
    PluginHolder,
    WorkbenchPlugin,
    workbench_plugins,
)
from nanopnp.core.public import __version__
from nanopnp.gui.web import settings
from nanopnp.gui.web.fields import plain
from nanopnp.gui.web.turn import TURN
from nanopnp.gui.workbench import assistant, console, frame
from nanopnp.gui.workbench.events import Events, Message
from nanopnp.gui.workbench.history import TOPIC as HISTORY_TOPIC
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import (
    ARRAYS_MEDIA_TYPE,
    Arrays,
    Context,
    Host,
    Text,
    Upload,
)
from nanopnp.gui.workbench.suites import OWN, SIDES
from nanopnp.gui.workbench.suites.served import ANOTHER_PROJECT
from nanopnp.io.project import ITEM_KINDS

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import os
    from os import PathLike

    from starlette.types import Scope

    from nanopnp.gui.workbench.history import Recording
    from nanopnp.gui.workbench.opened import Opened

__all__ = [
    "HELD_HEADER",
    "INTERFACE",
    "PACKAGE",
    "STATIC",
    "TAB_HEADER",
    "KindEntry",
    "Listing",
    "PluginEntry",
    "SuiteEntry",
    "built",
    "hold_plugins",
    "install",
    "listing",
    "register_own",
    "require_built",
]

logger = logging.getLogger(__name__)

STATIC = Path(__file__).resolve().parent / "static"
"""The built front end, which ``uv run just web`` writes and the wheel carries."""

INTERFACE = 0
"""The plugin interface version the built host serves, ``WorkbenchApi.version``."""

PACKAGE = "nanopnp"
"""The package the project's own plugins are listed under."""

TAB_HEADER = "X-Nanopnp-Tab"
"""The header a page sends its tab's id in with each read and write (``Context.tab``)."""
MADE_HEADER = "X-Nanopnp-Made"
"""The header a page names the project it laid out in with each write, by the mark of
``Opened.made``, or by ``none`` for a project which this server only opened."""
TAB_MOST = 64
"""The longest tab id taken; a longer one is cut, as a page sends a 36-character UUID."""

HELD_HEADER = "X-Nanopnp-Held"
"""The header a page names the arrays it holds in, their keys joined by commas (``Arrays``)."""

Kind = Literal["reads", "writes"]


class PluginEntry(BaseModel):
    """One plugin as the page reads it; ``error`` says why its folder or module is missing."""

    name: str
    title: str
    package: str
    version: str
    base: str
    api: int
    module: str
    styles: list[str]
    error: str | None


class SuiteEntry(BaseModel):
    """One suite of the bar as the page reads it: its plugin, words, group, icon and kind."""

    id: str
    plugin: str
    title: str
    group: Literal["library", "build", "use"]
    icon: str
    kind: str | None


class KindEntry(BaseModel):
    """One kind of item as the page reads it: its plugin, branch, words, icon, suite and +."""

    kind: str
    plugin: str
    title: str
    one: str
    more: str
    icon: str
    suite: str
    add: str | None
    managed: bool


class Listing(BaseModel):
    """The plugins, the project's own first by name, then the installed by package and name.

    ``suites`` and ``kinds`` are in the suite bar's order: the own in the order they are
    drawn, then the installed plugins', by package and name.
    """

    interface: int
    plugins: list[PluginEntry]
    suites: list[SuiteEntry]
    kinds: list[KindEntry]


def built(static: Path = STATIC) -> bool:
    """Whether the front end is built: its page is in ``static``."""
    return (static / "index.html").is_file()


def require_built(static: Path = STATIC) -> None:
    """Refuse a workbench whose front end is not built, naming the command that builds it."""
    if not built(static):
        raise MissingFileError(
            f"The workbench's front end is not built: {static / 'index.html'} is missing. Build "
            "it with `uv run just web`, which needs Node 22.12 or later. A release's wheel "
            "carries it built."
        )


def register_own(static: Path = STATIC, opened: Opened | None = None) -> None:
    """Register the project's own plugins, one per folder of ``static/plugins`` with a manifest.

    A folder named in :data:`~nanopnp.gui.workbench.suites.SIDES` gets its Python side over
    ``opened``, built again at each call; with no ``opened`` it gets none.
    """
    workbench_plugins()
    folder = static / "plugins"
    for each in sorted(folder.iterdir()) if folder.is_dir() else ():
        manifest = each / "plugin.json"
        if not manifest.is_file():
            continue
        found = WORKBENCH_PLUGINS.find(each.name)
        side = SIDES.get(each.name)
        if found is not None and found.package == PACKAGE:
            if side is None or opened is None:
                continue
            WORKBENCH_PLUGINS.remove(each.name)
        elif found is not None:
            raise InvalidValueError(
                f"The workbench plugin {each.name} of {found.package} {found.version} takes the "
                "name of one of the workbench's own."
            )
        described = json.loads(manifest.read_text(encoding="utf-8"))
        served = None if side is None or opened is None else side(opened)
        suites, kinds = OWN.get(each.name, ((), ()))
        for kind in kinds:
            if kind.kind not in ITEM_KINDS:
                raise InvalidValueError(
                    f"The workbench's own plugin {each.name} declares the kind {kind.kind}, "
                    f"which is none of the library's: {', '.join(ITEM_KINDS)}."
                )
        WORKBENCH_PLUGINS.register(
            each.name,
            WorkbenchPlugin(
                name=each.name,
                package=PACKAGE,
                version=__version__,
                folder=each,
                api=int(described["api"]),
                module=str(described.get("module", "index.js")),
                styles=tuple(str(sheet) for sheet in described.get("styles", ())),
                reads={} if served is None else served.reads(),
                writes={} if served is None else served.writes(),
                title=each.name.capitalize(),
                suites=suites,
                kinds=kinds,
            ),
        )


def hold_plugins(opened: Opened) -> None:
    """Hand each registered plugin's holders to ``opened``, each as ``<plugin>:<holder>``.

    A holder that raises is logged and passed over, so that every write and undo still runs.
    """
    for plugin in workbench_plugins():
        for holder in plugin.holders:
            name = f"{plugin.name}:{holder.name}"
            opened.hold(name, Holder(holder.title, holder.kind, *_guarded(name, holder)))


def _guarded(
    name: str, holder: PluginHolder
) -> tuple[
    Callable[[Path], dict[str, object]], Callable[[Path, Mapping[str, object | None]], None]
]:
    # The history reads every holder around every write, Molecular's and Continuum's too: a
    # plugin's holder that fails holds nothing then, rather than failing the write.
    def held(root: Path) -> dict[str, object]:
        try:
            return dict(holder.held(root))
        except Exception:
            logger.exception("The holder %s failed to say what it holds.", name)
            return {}

    def hold(root: Path, values: Mapping[str, object | None]) -> None:
        try:
            holder.hold(root, values)
        except Exception:
            logger.exception("The holder %s failed to set what it holds.", name)

    return held, hold


def _missing(plugin: WorkbenchPlugin) -> str | None:
    if not plugin.folder.is_dir():
        return f"its folder {plugin.folder} is missing"
    if not (plugin.folder / plugin.module).is_file():
        return f"its module {plugin.module} is missing from {plugin.folder}"
    return None


def listing() -> Listing:
    """Return every registered plugin as the page reads it, but an own one with no module."""
    every = tuple(each for each in workbench_plugins() if each.module or each.package != PACKAGE)
    own = sorted((each for each in every if each.package == PACKAGE), key=lambda p: p.name)
    installed = sorted(
        (each for each in every if each.package != PACKAGE), key=lambda p: (p.package, p.name)
    )
    order = list(OWN)
    drawn = sorted(own, key=lambda p: order.index(p.name) if p.name in order else len(order))
    return Listing(
        interface=INTERFACE,
        plugins=[
            PluginEntry(
                name=each.name,
                title=each.title,
                package=each.package,
                version=each.version,
                base=f"plugins/{each.name}/",
                api=each.api,
                module=each.module,
                styles=list(each.styles),
                error=_missing(each),
            )
            for each in (*own, *installed)
        ],
        suites=[
            SuiteEntry(
                id=suite.id,
                plugin=each.name,
                title=suite.title,
                group=suite.group,
                icon=suite.icon,
                kind=suite.kind,
            )
            for each in (*drawn, *installed)
            for suite in each.suites
        ],
        kinds=[
            KindEntry(
                kind=kind.kind,
                plugin=each.name,
                title=kind.title,
                one=kind.one,
                more=kind.more,
                icon=kind.icon,
                suite=kind.suite,
                add=kind.add,
                managed=kind.managed,
            )
            for each in (*drawn, *installed)
            for kind in each.kinds
        ],
    )


def _tab(request: Request) -> str:
    return request.headers.get(TAB_HEADER, "")[:TAB_MOST]


def _replaced(opened: Opened, values: dict[str, object], mark: str | None) -> bool:
    # Whether the page laid out an earlier project of the folder that its write names. A write
    # that sends no mark, as a script's, names the project by its folder alone; a folder where this
    # server made no project holds the one that every page laid out.
    project = opened.project
    if mark is None or project is None or values.get("root") != str(project.root):
        return False
    return opened.made.get(project.root, mark) != mark


def _held(request: Request) -> frozenset[str]:
    return frozenset(filter(None, request.headers.get(HELD_HEADER, "").split(",")))


def _refusal(message: str, status: int) -> JSONResponse:
    return JSONResponse({"refusal": message}, status_code=status)


_NOT_VALUES = "A write's body is one JSON object of its values."

UPLOADS_MOST = 16
"""How many files one write may take."""


async def _body(request: Request) -> tuple[dict[str, object], FormData | None] | str:
    # A write's values: its JSON body, or a multipart body's `values` part with each file part
    # handed over as an `Upload`, its bytes spooled to disk as they arrive. A refusal in words.
    form: FormData | None = None
    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        try:
            form = await request.form(max_files=UPLOADS_MOST, max_fields=1)
        except HTTPException as error:
            return (
                f"The files of a write were not read: {error.detail}. A write takes one part "
                f"named values, its JSON object, and at most {UPLOADS_MOST} files."
            )
        text = form.get("values")
        raw = text if isinstance(text, str) else ""
    else:
        raw = (await request.body()).decode("utf-8", errors="replace")
    try:
        values = json.loads(raw) if raw.strip() else {}
    except ValueError:
        values = None
    if not isinstance(values, dict):
        if form is not None:
            await form.close()
        return _NOT_VALUES
    for key, part in form.multi_items() if form is not None else ():
        if isinstance(part, UploadFile):
            values[key] = Upload(part.filename or key, part.size or 0, part.file)
    return values, form


# A handler whose signature Python cannot read is called as it is.
def _unbound(handler: Handler, context: Context, parameters: dict[str, object]) -> str | None:
    try:
        signature = inspect.signature(handler)
    except (TypeError, ValueError):
        return None
    try:
        signature.bind(context, **parameters)
    except TypeError as error:
        return str(error)
    return None


def _call(
    kind: Kind,
    plugin: str,
    name: str,
    context: Context,
    parameters: dict[str, object],
    recording: Recording | None = None,
    held: frozenset[str] = frozenset(),
) -> Response:
    found = WORKBENCH_PLUGINS.find(plugin)
    handler = None if found is None else getattr(found, kind).get(name)
    noun = "read" if kind == "reads" else "write"
    if handler is None:
        return _refusal(f"The workbench plugin {plugin} has no {noun} {name}.", 404)
    unbound = _unbound(handler, context, parameters)
    if unbound is not None:
        return _refusal(f"The {noun} {plugin}/{name} cannot take these values: {unbound}.", 422)
    try:
        if recording is None:
            value = handler(context, **parameters)
        else:
            # Around the handler alone, in the worker's thread: the step's topic is named
            # before the answer is built, and the lock never blocks the server's loop.
            with recording:
                value = handler(context, **parameters)
        if isinstance(value, Arrays):
            return Response(value.encode(held), media_type=ARRAYS_MEDIA_TYPE)
        if isinstance(value, Text):
            return Response(value.text, media_type=value.media_type)
        if kind == "writes":
            # The topics the write changed: the page reads again only those its form does not.
            return JSONResponse({"value": value, "topics": list(context.topics)})
        return JSONResponse({"value": value})
    except NanopnpError as error:
        # A refusal is read at its field: the specification's identifiers mean nothing there.
        return _refusal(plain(str(error), context.look, error.case_paths), 422)
    except Exception as error:
        logger.exception("The %s %s/%s failed.", kind[:-1], plugin, name)
        return JSONResponse({"error": type(error).__name__}, status_code=500)


# A map's marks, which show a click where it was made: one click asks for some eight reads at once.
_FIRST = frozenset(
    {(suite, "marks") for suite in ("analysis", "continuum", "meso", "physics")}
    | {("analysis", "pair_marks"), ("analysis", "difference_marks")}
)
# The reads of a whole project, which a selection asks for beside the views it changes, and the
# molecule beside Meso's map: Mol* holds the page as it draws, and a map answered after it waits.
_LAST = frozenset(
    {("frame", name) for name in ("project", "problems", "changes", "tree", "marks")}
    | {("analysis", "tree"), ("meso", "scene")}
)


def _read(
    opened: Opened,
    plugin: str,
    name: str,
    context: Context,
    parameters: dict[str, object],
    held: frozenset[str],
) -> Response:
    # What the read writes itself, the results file and a run's fields among them, is taken
    # silently by the follower.
    called = (plugin, name)
    with TURN.taken(first=called in _FIRST, last=called in _LAST), opened.follow.reading(opened):
        return _call("reads", plugin, name, context, parameters, held=held)


def _recording(
    opened: Opened, called: tuple[str, str], context: Context, values: dict[str, object]
) -> Recording | None:
    # Over the history of the project open when the write arrives.
    history = None if called in frame.UNRECORDED else opened.history()
    return None if history is None else history.recording(context, values)


# The writes that wait on no other write, beside the console's: a press that ends the assistant's
# turn has to end it while another write downloads a structure. None writes a file of a project.
_AT_ONCE = frozenset({(assistant.PLUGIN, name) for name in ("stop", "disable", "forget-key")})


def _write_followed(
    opened: Opened,
    events: Events,
    called: tuple[str, str],
    context: Context,
    values: dict[str, object],
    recording: Recording | None,
    mark: str | None,
) -> Response:
    # A change another process made is named before the write, so that the step holds the
    # write's alone; what the write wrote is then taken silently.
    if called[0] == console.PLUGIN or called in _AT_ONCE:
        # The console's writes write none of the project's files, and an interrupt waits on no
        # other write: its source's changes are another process's, which the follower finds.
        if _replaced(opened, values, mark):
            return _refusal(ANOTHER_PROJECT, 422)
        # Its stamps taken first, so that a source run before the pump's first poll is found.
        opened.follow.seen(opened)
        return _call("writes", *called, context, values, recording)
    follow = opened.follow
    # The two looks at the project's files take the turn, as a read does; the handler does not,
    # since it may wait on another process.
    with follow.lock:
        # Asked under the lock, so that no project is made between the question and the write.
        if _replaced(opened, values, mark):
            return _refusal(ANOTHER_PROJECT, 422)
        with TURN.taken():
            caught = follow.catch_up(opened)
        if caught:
            events.publish(caught)
        try:
            with TURN.beside():
                return _call("writes", *called, context, values, recording)
        finally:
            with TURN.taken():
                follow.settle(opened, context.topics)


# A file keeps its address across a rebuild of the front end and an upgrade of a plugin, so the
# browser asks again for each, answered 304 where unchanged, rather than reuse one it guessed fresh.
_REVALIDATE = "no-cache"


class _Revalidated(StaticFiles):
    def file_response(
        self,
        full_path: PathLike[str] | str,
        stat_result: os.stat_result,
        scope: Scope,
        status_code: int = 200,
    ) -> Response:
        response = super().file_response(full_path, stat_result, scope, status_code)
        response.headers["Cache-Control"] = _REVALIDATE
        return response


def _sent(message: Message, events: Events) -> list[ServerSentEvent]:
    if message.channel:
        return [
            ServerSentEvent(event="stream", data={"channel": message.channel, "data": message.data})
        ]
    if message.topics:
        return [ServerSentEvent(event="changed", data={"topics": list(message.topics)})]
    if message.built is not None:
        return [ServerSentEvent(event="built", data={"built": list(message.built)})]
    return [
        ServerSentEvent(comment="listening"),
        ServerSentEvent(event="boot", data={"boot": events.boot, "builds": events.builds}),
    ]


def install(
    app: FastAPI,
    opened: Opened,
    events: Events,
    static: Path = STATIC,
    *,
    stop: Callable[[], None],
) -> None:
    """Add the page, the plugins' listing and files, their reads and writes, and the events.

    Every address is relative to the page, so the host reaches each from wherever it is served.
    The server keeps no tab's state: a page keeps its own. Each read and write is handed the
    project ``opened`` holds when it is called; each write, but those of
    :data:`~nanopnp.gui.workbench.frame.UNRECORDED`, is recorded in that project's history.
    ``stop`` asks the server to stop, as *Quit* does.
    """
    opened.events = events
    register_own(static, opened)
    frame.register(opened, static / "plugins" / frame.NAME, stop, events)
    hold_plugins(opened)
    # The plugins' settings are declared once they are registered, and the values read again,
    # so that a value the first reading kept unchecked is checked now.
    settings.plugin_settings()
    opened.reload_settings()

    @app.get("/api/plugins")
    def plugins() -> Listing:
        """List the plugins the page loads."""
        return listing()

    plugin_files = _Revalidated(directory=None)

    @app.get("/plugins/{name}/{path:path}")
    def plugin_file(name: str, path: str, request: Request) -> Response:
        """Serve a file of a plugin's folder; anything outside the folder is not found."""
        found = WORKBENCH_PLUGINS.find(name)
        if found is not None:
            folder = found.folder.resolve()
            target = (folder / path).resolve()
            if target.is_relative_to(folder) and target.is_file():
                return plugin_files.file_response(target, target.stat(), request.scope)
        return _refusal(f"The workbench plugin {name} has no file {path}.", 404)

    @app.get("/api/read/{plugin}/{name}")
    async def read(plugin: str, name: str, request: Request) -> Response:
        """Call a plugin's read with the query's parameters."""
        parameters: dict[str, object] = dict(request.query_params)
        parameters.pop("token", None)
        host = Host(opened, plugin, events)
        context = Context(opened.project, look=frame.look(opened), host=host, tab=_tab(request))
        return await run_in_threadpool(
            _read, opened, plugin, name, context, parameters, _held(request)
        )

    @app.post("/api/write/{plugin}/{name}")
    async def write(plugin: str, name: str, request: Request) -> Response:
        """Call a plugin's write with the body's values, then send the topics it named.

        The body is a JSON object of the values, or a multipart body: a ``values`` part, that
        object, and file parts, each handed to the write under its part's name as an
        :class:`~nanopnp.gui.workbench.interface.Upload` of any size.
        """
        read = await _body(request)
        if isinstance(read, str):
            return _refusal(read, 422)
        values, form = read
        try:
            mark = request.headers.get(MADE_HEADER)
            return await _write(plugin, name, values, _tab(request), mark)
        finally:
            # Each file sent is closed, its spooled copy freed, once the write has returned.
            if form is not None:
                await form.close()

    async def _write(
        plugin: str, name: str, values: dict[str, object], tab: str, mark: str | None
    ) -> Response:
        host = Host(opened, plugin, events)
        context = Context(opened.project, look=frame.look(opened), host=host, tab=tab)
        recording = _recording(opened, (plugin, name), context, values)
        answer = await run_in_threadpool(
            _write_followed, opened, events, (plugin, name), context, values, recording, mark
        )
        kept = recording is not None and recording.kept is not None
        # A write refused after it wrote is still a step, and an undo refused after it emptied
        # the history changed it: the topics of either are sent with it.
        changed = kept or HISTORY_TOPIC in context.topics
        if (answer.status_code == 200 or changed) and context.topics:
            events.publish(context.topics)
        return answer

    @app.get("/api/events", response_class=EventSourceResponse)
    async def changes() -> AsyncIterator[ServerSentEvent]:
        """Send each write's topics, each plugin's stream message and each rebuild as an event.

        A comment is sent first, once listening, then a ``boot`` event naming the server's boot and
        how many rebuilds of the front end it has seen. Under ``--dev`` a ``built`` event names
        the front end's parts built again: the page reloads.
        """
        async for message in events.stream():
            for each in _sent(message, events):
                yield each

    app.mount("/", _Revalidated(directory=static, html=True), name="host")
