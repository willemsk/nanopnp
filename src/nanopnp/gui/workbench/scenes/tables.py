"""A chart, a molecule, a list of equations and a table, as scenes."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.chart import Axis, Chart, Series
from nanopnp.gui.workbench.forms import Action
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes.models import (
    Cell,
    EquationBlock,
    EquationsScene,
    EquationTerm,
    MoleculeScene,
    PlotScene,
    TableScene,
    TermOffer,
)
from nanopnp.gui.workbench.scenes.scales import _checked

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.physics.terms import Written


_HEX = re.compile(r"#[0-9a-fA-F]{6}")


def _finite(value: object, where: str) -> None:
    # The chart's own fields pass through the scene unchecked: a number in them that is not
    # finite is refused here, as a head's is.
    if isinstance(value, float) and not math.isfinite(value):
        raise InvalidValueError(f"The scene's {where} must be a finite number.")
    if isinstance(value, Mapping):
        for key, each in value.items():
            _finite(each, f"{where}.{key}")
    elif isinstance(value, list | tuple):
        for index, each in enumerate(value):
            _finite(each, f"{where}.{index}")


def _rows(chart: Chart, look: Look) -> tuple[list[str], list[list[Cell]]]:
    def cell(value: float | None, axis: Axis, *, computed: bool = False) -> Cell:
        if value is None or not math.isfinite(value):
            return Cell(value=None, text="")
        return Cell(value=value, text=look.text(value, "", exact=axis.exact and not computed))

    def kept(each: Series) -> int:
        # A stepped series' last x only closes its last interval: the table has a row per interval.
        return len(each.x) - 1 if each.steps else len(each.x)

    series = chart.series
    shared = bool(series) and all(
        each.x == series[0].x and each.steps == series[0].steps for each in series
    )
    if shared:
        columns = [chart.panels[series[0].panel].x.label, *(each.label for each in series)]
        rows = [
            [
                cell(x, chart.panels[series[0].panel].x, computed=series[0].computed),
                *(cell(each.y[k], chart.panels[each.panel].y) for each in series),
            ]
            for k, x in enumerate(series[0].x[: kept(series[0])])
        ]
        return columns, rows
    columns = ["Series", "x", "y"]
    rows = [
        [
            Cell(value=None, text=each.label),
            cell(x, panel.x, computed=each.computed),
            cell(y, panel.y),
        ]
        for each in series
        for panel in (chart.panels[each.panel],)
        for x, y in zip(each.x[: kept(each)], each.y[: kept(each)], strict=True)
    ]
    return columns, rows


def plot(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    chart: Chart,
    *,
    look: Look,
    topics: Sequence[str] = (),
    follows: tuple[str, str] | None = None,
    picks: Mapping[str, Sequence[str | None]] | None = None,
    pick: str | None = None,
    context: Mapping[str, str] | None = None,
    pace_ms: int | None = None,
    leads_to: Action | None = None,
) -> dict[str, Any]:
    """Return a chart as the plot's scene, with its table of values in the server's text.

    The table has a column per series beside the shared x where every series shares one x, and
    otherwise a row per sample. ``follows`` is ``(cut, parameter)``: the cut the plot draws along,
    and the parameter of its read that places it. ``picks`` gives, by a series' id, a key per
    point of it, None for one that picks nothing: a point clicked sends ``pick`` its key with
    ``context``. ``pace_ms``, where given, is the least time between two reads that ``topics``
    ask for. ``leads_to`` is the button shown where the chart draws nothing.

    Raises
    ------
    InvalidValueError
        A value is not finite, or ``picks`` names a series the chart lacks or gives it another
        count of keys than its points.
    """
    columns, rows = _rows(chart, look)
    drawn = chart.json()
    for key, value in drawn.items():
        _finite(value, key)
    points = {each.id: len(each.x) for each in chart.series}
    for series, keys in (picks or {}).items():
        if series not in points:
            raise InvalidValueError(f"The plot selects along {series}, which is no series of it.")
        if len(keys) != points[series]:
            raise InvalidValueError(
                f"The series {series} holds {points[series]} points and {len(keys)} keys to select."
            )
    scene = _checked(
        PlotScene,
        **drawn,
        topics=list(topics),
        follows=None if follows is None else {"cut": follows[0], "parameter": follows[1]},
        picks=None if picks is None else {series: list(keys) for series, keys in picks.items()},
        writes={"pick": pick},
        context=dict(context or {}),
        pace_ms=pace_ms,
        next=None if chart.series else leads_to,
        table={
            "columns": columns,
            "rows": [[each.model_dump(mode="json") for each in row] for row in rows],
        },
    )
    return scene.model_dump(mode="json")


def molecule(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    document: Mapping[str, Any],
    files: Mapping[str, str],
    *,
    background: str,
    topics: Sequence[str] = (),
    picked: Sequence[str] = (),
    bar: Mapping[str, Any] | None = None,
    pick: str | None = None,
    context: Mapping[str, str] | None = None,
    switches: Iterable[Mapping[str, object]] | None = None,
    keys: Iterable[Mapping[str, str]] | None = None,
    switch: str | None = None,
    framing: str | None = None,
    axis: tuple[float, float] | None = None,
    empty: str | None = None,
    leads_to: Action | None = None,
    drop: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a MolViewSpec document as the molecule's scene.

    ``files`` gives each address the document names by the address, relative to the page, the
    view reads it from; the view swaps each for the file it read. ``pick`` names the write a
    residue clicked is sent to, with ``context`` and its key. ``switches`` are the strip's
    toggle buttons, each ``{id, label, on, icon}``, whose press is sent to ``switch`` with
    ``context``, its id and its new state; ``keys`` the key beside the bar, each ``{text, colour}``.
    The view keeps its camera while ``framing`` and the document's ``camera`` node are unchanged;
    ``axis`` gives the structure's ends along z in Å, cis the high, and ``empty`` the sentence
    shown where there is no structure, with the button ``leads_to`` under it; ``drop``,
    ``{write, context, accepts}``, makes that place take a file dropped on it, sent to ``write``
    with ``context`` as the part ``file``.
    """
    if background != "theme" and _HEX.fullmatch(background) is None:
        raise InvalidValueError(
            f"A molecule's background is a colour as #rrggbb or theme, not {background}."
        )
    return _checked(
        MoleculeScene,
        document=dict(document),
        files=dict(files),
        background=background,
        topics=list(topics),
        picked=list(picked),
        bar=None if bar is None else dict(bar),
        switches=None if switches is None else [dict(each) for each in switches],
        keys=None if keys is None else [dict(each) for each in keys],
        writes={"pick": pick, "switch": switch},
        context=dict(context or {}),
        framing=framing,
        axis=axis,
        empty=empty,
        next=None if empty is None else leads_to,
        drop=None if drop is None else dict(drop),
    ).model_dump(mode="json")


def equations(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    written: Iterable[Written],
    *,
    topics: Sequence[str] = (),
    lists: Sequence[tuple[str, Sequence[str]]] = (),
    tables: Sequence[tuple[str, str, Sequence[str], Sequence[Sequence[str]]]] = (),
    unverified: Mapping[str, Sequence[str]] | None = None,
    terms: Mapping[str, Sequence[EquationTerm]] | None = None,
    unsolved: Sequence[EquationBlock] = (),
    switches: Mapping[str, Sequence[EquationTerm]] | None = None,
    order: Sequence[str] = (),
    offers: Sequence[TermOffer] = (),
    switch: str | None = None,
    context: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Return a model's equations as its terms in force write them, one block each.

    Parameters
    ----------
    unverified
        The names of each block's terms that no analytic case verifies, by the block's id.
    lists
        ``(title, sentences)`` written after the blocks, such as the terms not in force.
    tables
        ``(id, title, columns, rows)`` of sentences written after the lists, such as the symbols.
    terms
        The chips of each block's terms, by the block's id.
    unsolved
        A block, with no equation, for each equation that the model does not solve.
    switches
        The chips of the switches set at each equation, by the block's title.
    order
        The titles of the blocks in the order they are drawn; one it does not name follows.
    offers
        The terms that can be added to the model.
    switch
        The write, ``<plugin>/<name>``, that a chip pressed is sent to, with ``context``.
    """
    blocks = [
        EquationBlock(
            id=each.term.name,
            title=each.declared.name,
            latex=each.equation,
            defines=list(each.defines),
            notes=list(each.notes),
            unverified=list((unverified or {}).get(each.term.name, ())),
            marked=each.marked,
            terms=list((terms or {}).get(each.term.name, ())),
        )
        for each in written
    ]
    set_at = switches or {}
    blocks = [
        each.model_copy(update={"switches": list(set_at.get(each.title, ()))})
        for each in (*blocks, *unsolved)
    ]
    place = {title: k for k, title in enumerate(order)}
    blocks.sort(key=lambda each: place.get(each.title, len(place)))
    return _checked(
        EquationsScene,
        blocks=blocks,
        topics=list(topics),
        lists=[{"title": title, "items": list(items)} for title, items in lists],
        tables=[
            {
                "id": key,
                "title": title,
                "columns": list(columns),
                "rows": [list(row) for row in rows],
            }
            for key, title, columns, rows in tables
        ],
        offers=list(offers),
        writes={"set": switch},
        context=dict(context or {}),
    ).model_dump(mode="json")


def table(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    title: str,
    columns: Sequence[str],
    rows: Iterable[Sequence[str]],
    *,
    notes: Sequence[str] = (),
    topics: Sequence[str] = (),
    keys: Sequence[str | None] | None = None,
    picked: Sequence[str] = (),
    filter: bool = False,
    pick: str | None = None,
    context: Mapping[str, str] | None = None,
    groups: Sequence[str | None] | None = None,
    tips: Sequence[str | None] | None = None,
    values: Sequence[Sequence[float | None]] | None = None,
    edits: Sequence[Sequence[str | None]] | None = None,
    edit: str | None = None,
    paste: str | None = None,
    outdated: Sequence[int | None] | None = None,
    levels: Sequence[int] | None = None,
    opens: Sequence[bool | None] | None = None,
    fold: str | None = None,
    pace_ms: int | None = None,
    fit: bool = False,
    leads_to: Action | None = None,
) -> dict[str, Any]:
    """Return a table alone as ``views:table`` draws it: its cells sentences, every number text.

    A row holds a cell per column. A table with no row draws its first note in its place.
    ``keys``, where given, holds a key per row, which a row picked sends to ``pick`` with
    ``context``; ``groups`` a group per row, drawn as a header over its rows, and ``tips`` a
    tooltip per row's head. ``values``, where given, holds a number per cell of each row, None (or
    a number that is not finite) for a cell that holds none: a column sorts by them. ``edits``,
    where given, holds per cell of each keyed row the field it edits, None for a cell drawn as
    text: the text typed in one is sent to ``edit`` with ``context``, the row's key and the field.
    ``paste``, where given, takes the text pasted on the table, sent with ``context``.
    ``outdated``, where given, holds per row the column whose cell ends in *, out of date*.
    ``levels``, where given, holds 0 or 1 per row: a row of level 1 stands under the nearest row
    of level 0 before it, in its group. ``opens``, where given, holds per row whether its own rows
    are shown, None for a row with no button: its button sends ``fold`` the ``context``, the row's
    key and ``open``, and the next read holds the rows under it or not. ``pace_ms``, where given,
    is the least time between two reads that ``topics`` ask for. ``fit`` shares the view's width
    among the columns, so that all stand in sight, a longer text cut with an ellipsis. ``leads_to``
    is the button shown where the table has no row.
    """
    listed = [list(map(str, row)) for row in rows]
    ragged = next((k for k, row in enumerate(listed) if len(row) != len(columns)), None)
    if ragged is not None:
        raise InvalidValueError(
            f"The table's row {ragged} holds {len(listed[ragged])} cells for "
            f"{len(columns)} columns."
        )
    held = {
        "keys": keys,
        "groups": groups,
        "tips": tips,
        "values": values,
        "outdated": outdated,
        "levels": levels,
        "opens": opens,
    }
    for named, each in held.items():
        if each is not None and len(each) != len(listed):
            raise InvalidValueError(f"The table holds {len(listed)} rows and {len(each)} {named}.")
    numbers = (
        None if values is None else [_row_values(k, row, columns) for k, row in enumerate(values)]
    )
    edited = None if edits is None else _edits(edits, listed, columns, keys, edit)
    _check_levels(levels, opens, groups=groups, keys=keys, fold=fold)
    return _checked(
        TableScene,
        title=title,
        columns=list(columns),
        rows=listed,
        notes=list(notes),
        topics=list(topics),
        keys=None if keys is None else list(keys),
        picked=list(picked),
        filter=filter,
        writes={"pick": pick, "edit": edit, "paste": paste, "fold": fold},
        context=dict(context or {}),
        groups=None if groups is None else list(groups),
        tips=None if tips is None else list(tips),
        values=numbers,
        edits=edited,
        outdated=None if outdated is None else list(outdated),
        levels=None if levels is None else list(levels),
        opens=None if opens is None else list(opens),
        pace_ms=pace_ms,
        fit=fit,
        next=None if listed else leads_to,
    ).model_dump(mode="json")


def _check_levels(
    levels: Sequence[int] | None,
    opens: Sequence[bool | None] | None,
    *,
    groups: Sequence[str | None] | None,
    keys: Sequence[str | None] | None,
    fold: str | None,
) -> None:
    for index, level in enumerate(levels or ()):
        if level not in (0, 1):
            raise InvalidValueError(f"The table's row {index} has the level {level}, not 0 or 1.")
        if level == 1 and index == 0:
            raise InvalidValueError("The table's first row is of level 1 and has no row above it.")
        if level == 1 and groups is not None and groups[index] != groups[index - 1]:
            raise InvalidValueError(
                f"The table's row {index} is of level 1 and not in the group of the row above it."
            )
    for index, mark in enumerate(opens or ()):
        if mark is None:
            continue
        if keys is None or keys[index] is None:
            raise InvalidValueError(f"The table's row {index} opens and has no key.")
        if levels is not None and levels[index] == 1:
            raise InvalidValueError(f"The table's row {index} opens and stands under another row.")
        if fold is None:
            raise InvalidValueError("A table whose rows open names the write they are sent to.")


def _edits(
    edits: Sequence[Sequence[str | None]],
    rows: Sequence[Sequence[str]],
    columns: Sequence[str],
    keys: Sequence[str | None] | None,
    edit: str | None,
) -> list[list[str | None]]:
    if edit is None:
        raise InvalidValueError("A table whose cells are edited names the write they are sent to.")
    if len(edits) != len(rows):
        raise InvalidValueError(f"The table holds {len(rows)} rows and {len(edits)} rows of edits.")
    listed = [list(row) for row in edits]
    for index, row in enumerate(listed):
        if len(row) != len(columns):
            raise InvalidValueError(
                f"The table's row {index} holds {len(row)} edits for {len(columns)} columns."
            )
        if any(field is not None for field in row) and (keys is None or keys[index] is None):
            raise InvalidValueError(f"The table's row {index} edits a cell and has no key.")
    return listed


def _row_values(
    index: int, row: Sequence[float | None], columns: Sequence[str]
) -> list[float | None]:
    if len(row) != len(columns):
        raise InvalidValueError(
            f"The table's row {index} holds {len(row)} values for {len(columns)} columns."
        )
    return [None if v is None or not math.isfinite(v) else float(v) for v in row]
