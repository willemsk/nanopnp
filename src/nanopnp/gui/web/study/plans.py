"""A sweep's plan, its forecast and a study's pre-flight, each kept while its files stand."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Hashable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, cast

import yaml

from nanopnp.api.project.studies import Preflight
from nanopnp.core import paths
from nanopnp.core.documents import load_yaml
from nanopnp.core.paths import without_root
from nanopnp.core.stages import STAGE_WORDS
from nanopnp.gui.web.behind import Behind, SupersededError
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.runs import sweep_file, sweep_label
from nanopnp.gui.web.study.model import StudyModel, record_of
from nanopnp.gui.web.study.runs import _sweep_stamp, _written
from nanopnp.gui.web.study.sweeps import (
    _linked_stamps,
    axis_symbol,
    is_number,
    named_file,
    read_sweep,
    scaled,
    text_of,
)
from nanopnp.io.case_paths import input_paths
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.stamps import stamp_of
from nanopnp.sweep.document import load_sweep
from nanopnp.sweep.estimate import Estimate, StageTimes, estimate
from nanopnp.sweep.forecast import Forecast, forecast
from nanopnp.sweep.plan import Outline, Point, SweepPlan, outline_plan

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look
    from nanopnp.gui.web.queue import Queue


@dataclass(frozen=True)
class Planned:
    """A sweep's plan, its forecast, and why it does not plan; each None where it does not apply.

    ``outline`` holds the points while what is made of them is not known yet: with no ``plan``
    they are still being checked, and with one the ``forecast`` is still being worked out.
    """

    plan: SweepPlan | None
    forecast: Forecast | None
    refusal: str | None
    outline: Outline | None = None

    @property
    def points(self) -> tuple[Point, ...]:
        """The sweep's points, checked or not; none where it does not plan."""
        if self.plan is not None:
            return self.plan.points
        return () if self.outline is None else self.outline.points

    @property
    def checking(self) -> bool:
        """Whether the points are still being checked, so that no run may start from them."""
        return self.outline is not None and self.plan is None

    @property
    def forecasting(self) -> bool:
        """Whether what each point builds is not known yet."""
        return self.outline is not None


# What was worked out of a study, kept while the signature of what it was read from stands.
class _Kept[T]:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._making: dict[tuple[str, str], threading.Lock] = {}
        self._kept: dict[tuple[str, str], tuple[Hashable, T]] = {}

    def __call__(self, model: StudyModel, signature: Hashable, make: Callable[[], T]) -> T:
        key = (str(model.project.root), model.name)
        with self._lock:
            found = self._kept.get(key)
            making = self._making.setdefault(key, threading.Lock())
        if found is not None and found[0] == signature:
            return found[1]
        # A view, its form and the state of its tool ask for one thing at once: the first works
        # it out for them all.
        with making:
            with self._lock:
                found = self._kept.get(key)
            if found is not None and found[0] == signature:
                return found[1]
            made = make()
            with self._lock:
                self._kept[key] = (signature, made)
        return made

    def drop(self, model: StudyModel) -> None:
        with self._lock:
            self._kept.pop((str(model.project.root), model.name), None)


WAIT_S = 1.0
"""How long a read of a sweep of few points waits for its plan and forecast, in seconds."""

WAITED_POINTS = 200
"""The most points of a sweep that a read waits for; both take about 0.9 s for as many.

A read of a larger sweep answers without them at once, since the wait would end before they do.
"""

_OUTLINES: _Kept[Planned] = _Kept()
_PLANS: Behind[Planned] = Behind()
_FORECASTS: Behind[Planned] = Behind()
_PREFLIGHTS: _Kept[Preflight | str] = _Kept()
_TIMES: _Kept[StageTimes] = _Kept()


def _texts(model: StudyModel) -> tuple[str, ...]:
    # What a plan reads: the sweep's file, the study's, its three models' and those of the models
    # that these follow.
    def text(path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ""

    texts = [
        text(sweep_file(model.project, model.name)),
        text(model.project.path("study", model.name)),
    ]
    for file in (named_file(model, kind) for kind in MODEL_KINDS):
        if file is None:
            continue
        texts.append(text(file))
        followed = _followed(texts[-1])
        if followed is not None:
            texts.append(text(file.parent / followed))
    return tuple(texts)


def _followed(text: str) -> str | None:
    # The file of the model that a model's file follows, beside it; None where it follows none.
    if "variant_of" not in text:
        return None
    try:
        body = load_yaml(text)
    except yaml.YAMLError:
        return None
    variant = body.get("variant_of") if isinstance(body, dict) else None
    named = variant.get("model") if isinstance(variant, dict) else None
    return named if isinstance(named, str) else None


def planned(model: StudyModel, ended: int = 0, cleaned: int = 0) -> Planned:
    """Return the study's sweep planned, with its forecast, built once while nothing it reads moves.

    The plan is kept by project and study while the texts of the sweep's file, the study's and
    its three models' and the stamps of the input files the case names, of the installed
    correction files and of the CSVs the sweep names stand. Its forecast is kept with it while
    ``ended``, the count of the queue's ended entries, which may have filled the store the
    forecast reads, and ``cleaned``, how often that store was cleaned, stand too. It takes as long
    as the sweep is large: :func:`planned_so_far` does not.
    """
    return _planned(model, ended, cleaned)


def planned_so_far(
    model: StudyModel, ended: int, cleaned: int, *, told: Callable[[], None]
) -> Planned:
    """Return what :func:`planned` does, or what of it is known by now.

    A sweep of up to :data:`WAITED_POINTS` points is waited for, for at most :data:`WAIT_S`. One
    not planned by then has its ``outline``, its points in their order, and the rest is worked
    out behind the call, which calls ``told``, once or more, where there is more to know:
    ask again then. While only ``ended`` moved, the last forecast of the same points stands until
    the next is known.
    """
    return _planned(model, ended, cleaned, told=told)


def _planned(
    model: StudyModel, ended: int, cleaned: int, *, told: Callable[[], None] | None = None
) -> Planned:
    key = (str(model.project.root), model.name)
    started = time.monotonic()

    def left(points: int) -> float | None:
        if told is None:
            return None
        return max(started + WAIT_S - time.monotonic(), 0.0) if points <= WAITED_POINTS else 0.0

    asked = model
    while True:
        basis = plan_basis(asked)
        try:
            outlining = _unmoved(model, basis, None, _outlined)
            listed = _OUTLINES(model, basis, lambda: outlining(_no_step))  # noqa: B023 - called now
            outline = listed.outline
            if outline is None:
                return listed
            count = len(outline.points)
            work = _unmoved(model, basis, outline, _checked)
            found = _PLANS.ask(key, basis, work, wait_s=left(count), told=told)
            if found is None:
                return listed
            if found.plan is None:
                return found
            whole = _FORECASTS.ask(
                key,
                (basis, cleaned),
                _unmoved(model, basis, found, _forecasted),
                stamp=ended,
                wait_s=left(count),
                told=told,
            )
        except SupersededError:
            # A file moved, or the plan was forgotten: read the study again, past what the call's
            # own model holds of it.
            asked = _anew(model)
            continue
        return replace(found, outline=outline) if whole is None else whole


def _anew(model: StudyModel) -> StudyModel:
    return StudyModel(model.project, model.name, model.queue)


def _no_step() -> None:
    pass


# What a sweep's plan is made of. An input file, a mesh or a profile among them, is read as each
# point's case is keyed.
def plan_basis(model: StudyModel) -> Hashable:
    """Return what a plan of a study, or of its sweep, is made of: its files as they are now."""
    linked = _linked_stamps(sweep_file(model.project, model.name))
    return _texts(model), linked, _input_stamps(model)


def _input_stamps(model: StudyModel) -> tuple[Hashable, ...]:
    case = model.case()
    base = model.project.root if case is None or case.source.base is None else case.source.base
    named = [base / file for file in input_paths(case or {}).values()]
    # Every installed correction file, since the case names one by its name and a sweep may vary it.
    installed = sorted(paths.CORRECTIONS_DIR.glob("*.yaml"))
    return tuple((file, stamp_of(file)) for file in (*named, *installed))


# The work that ``make`` does of ``given``, given up where the files it read moved meanwhile: its
# answer would stand for files it was not made of. It is handed a model of its own, since a call's
# holds what that call read of the study.
def _unmoved[G](
    model: StudyModel,
    basis: Hashable,
    given: G,
    make: Callable[[StudyModel, G, Callable[[], None]], Planned],
) -> Callable[[Callable[[], None]], Planned]:
    def work(step: Callable[[], None]) -> Planned:
        made = make(_anew(model), given, step)
        if plan_basis(_anew(model)) != basis:
            raise SupersededError("A file of the study changed while its sweep was planned.")
        return made

    return work


def sweep_estimate(
    model: StudyModel, found: Planned, *, workers: int, ended: int = 0, cold: bool = False
) -> Estimate | None:
    """Return how long the study's planned sweep will take at ``workers`` solves at once.

    None where it does not plan. The times are those of the study's own runs and its sweeps'
    points, read again only where one is written. With ``cold``, every solve is counted at the
    time of a full ladder where one is recorded, as a point runs whose neighbour failed.
    """
    if found.plan is None or found.forecast is None:
        return None
    runs = model.project.runs
    folders = runs.sweeps(model.name)
    signature = (
        _written(model.project, model.name),
        tuple((folder.name, _sweep_stamp(folder)) for folder in folders),
        ended,
    )
    times = _TIMES(model, signature, lambda: runs.stage_times(model.name, read=record_of))
    if cold and times.cold:
        times = replace(times, warm=())
    return estimate(found.plan, found.forecast, times, workers=workers)


def preflight(model: StudyModel, ended: int = 0, cleaned: int = 0) -> Preflight | str:
    """Return what the study's run would do, or why a stage refuses it, in words.

    It is kept as :func:`planned` keeps a plan, and while no input file the case names and no
    record of the study's runs is written, whoever runs it, and the store is not cleaned,
    ``cleaned`` counting how often it was.
    """
    written = _written(model.project, model.name)
    signature = (_texts(model), _input_stamps(model), written, ended, cleaned)
    return _PREFLIGHTS(model, signature, lambda: _preflight(model))


def forget(model: StudyModel) -> None:
    """Drop the study's kept plan and what its run would do, so that each is worked out again.

    The caller names a topic on which every read of the plan is made again.
    """
    _OUTLINES.drop(model)
    for behind in (_PLANS, _FORECASTS):
        behind.drop((str(model.project.root), model.name))
    _PREFLIGHTS.drop(model)


def look_again(model: StudyModel) -> None:
    """Have the study's plan and what its run would do worked out again when next asked for.

    A change that no signature holds is then noticed. A plan of the same files stands until the
    next is known, so that a large sweep's table does not empty each time its tool is shown.
    """
    _OUTLINES.drop(model)
    for behind in (_PLANS, _FORECASTS):
        behind.renew((str(model.project.root), model.name))
    _PREFLIGHTS.drop(model)


def _preflight(model: StudyModel) -> Preflight | str:
    try:
        return model.project.studies.preflight(model.name, read=record_of)
    except (*REFUSED, TypeError) as error:
        return without_root(str(error), model.project.root)


def _refused(model: StudyModel, error: Exception) -> Planned:
    return Planned(None, None, without_root(str(error), model.project.root))


def _outlined(model: StudyModel, _given: None, _step: Callable[[], None]) -> Planned:
    read = read_sweep(model)
    if read.refusal is not None or not read.axes:
        return Planned(None, None, read.refusal)
    source = sweep_file(model.project, model.name)
    try:
        return Planned(None, None, None, outline_plan(load_sweep(source), source=source))
    except (*REFUSED, TypeError) as error:
        return _refused(model, error)


def _checked(model: StudyModel, outline: Outline, step: Callable[[], None]) -> Planned:
    try:
        return Planned(outline.checked(check_meshes=False, between=step), None, None)
    except SupersededError:
        raise
    except (*REFUSED, TypeError) as error:
        return _refused(model, error)


def _forecasted(model: StudyModel, found: Planned, step: Callable[[], None]) -> Planned:
    assert found.plan is not None, "a sweep that does not plan has no forecast"
    try:
        store = model.project.session().store
        return replace(found, forecast=forecast(found.plan, store=store, between=step))
    except SupersededError:
        raise
    except (*REFUSED, TypeError) as error:
        return _refused(model, error)


NOT_KNOWN = "not known yet"
"""What a table says a point builds until its forecast is worked out."""
NOTHING_NEW = "nothing new"
"""What a table says of a point whose stages are all stored."""


def point_states(model: StudyModel, queue: Queue, total: int) -> list[str]:
    """Return each point's state: the last queue entry that ran it, else not queued."""
    latest = {entry.label: entry for entry in queue.snapshot() if entry.study == model.name}
    return [
        latest[label].state() if label in latest else "\u25cb not queued"
        for label in (sweep_label(model.name, index, total) for index in range(total))
    ]


def point_values(model: StudyModel, found: Planned, look: Look) -> list[tuple[float | None, ...]]:
    """Return the numbers of :func:`point_rows`' cells, in the units its heads name.

    A column that holds a word in any row holds no number: its cells are texts.
    """
    points = found.points
    if not points:
        return []
    numbers = {
        name: [scaled(look, symbol, point.assignments.get(name)) for point in points]
        for name in points[0].assignments
        for symbol in (axis_symbol(model, name),)
    }
    numeric = {name for name, column in numbers.items() if all(is_number(each) for each in column)}
    return [
        (
            float(point.index + 1),
            *(
                float(cast("float", column[at])) if name in numeric else None
                for name, column in numbers.items()
            ),
            float(point.wave + 1),
            None,
            None,
            None,
        )
        for at, point in enumerate(points)
    ]


def point_rows(
    model: StudyModel,
    found: Planned,
    states: Sequence[str],
    labels: Mapping[str, str],
    look: Look,
) -> tuple[tuple[str, ...], list[tuple[str, ...]]]:
    """Return the table of a sweep's points: its heads, and a row a point, its values in words.

    A value's head holds its unit in brackets, a charge's in aC under SI.
    """
    points = found.points
    if not points:
        return (), []
    names = {name: axis_symbol(model, name) for name in points[0].assignments}
    built = found.forecast.points if found.forecast is not None else ()
    head = (
        "Point",
        *(
            f"{labels.get(name, name)} ({unit})" if unit else labels.get(name, name)
            for name, symbol in names.items()
            for unit in (look.unit(symbol)[0],)
        ),
        "Wave",
        "Start",
        "Builds",
        "State",
    )
    rows = [
        (
            str(point.index + 1),
            *(
                text_of(scaled(look, symbol, point.assignments.get(name)))
                for name, symbol in names.items()
            ),
            str(point.wave + 1),
            "from scratch" if point.parent is None else f"from point {point.parent + 1}",
            ", ".join(STAGE_WORDS.get(stage, stage) for stage in built[point.index]) or NOTHING_NEW
            if point.index < len(built)
            else NOT_KNOWN,
            states[point.index],
        )
        for point in points
    ]
    return head, rows
