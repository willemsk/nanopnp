"""The twelve tasks of the assistant's trial, what each one left, and whether it was done."""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, JsonValue

from nanopnp.agent.budget import read_budget
from nanopnp.agent.chat.numbers import Part
from nanopnp.agent.record import read
from nanopnp.api.project import PROJECT_FILENAME, Project
from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError
from nanopnp.io.results import RESULTS_FILENAME
from nanopnp.io.runs import read_record

if TYPE_CHECKING:
    from nanopnp.core.hashing import Canonicalisable

__all__ = [
    "DONE_LEAST",
    "TASKS",
    "TASK_MOST_S",
    "Attempt",
    "Expected",
    "Figure",
    "Judged",
    "Question",
    "Round",
    "Sent",
    "Snapshot",
    "Task",
    "TrialError",
    "Verdict",
    "broken_by",
    "figures",
    "gather",
    "judge",
    "read_tasks",
    "refused_for_good",
    "reply_due",
    "status_of",
    "summary",
]

TASKS = Path("records/project/assistant-trial/tasks.yaml")
"""The file of the tasks, from the repository's root."""

DONE_LEAST: Final = 10
"""How many of the twelve tasks have to be done for a half to pass."""

TASK_MOST_S: Final = 900.0
"""The longest that a task may take, in seconds."""

WINDOW = frozenset({"workspace", "open", "current"})
"""The keys of the project's file that the page writes by itself."""


class TrialError(NanopnpError):
    """The script cannot go on, for a reason that is neither the assistant's nor its service's.

    Exit 1: a program that the script needs is absent or did not start, or the round is another
    commit's, which is neither a value that the user gave nor one that the program computed.
    """

    exit_code = EXIT_UNEXPECTED


class _Held(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


# ---------------------------------------------------------------------------------- the tasks


class Expected(_Held):
    """A stored number that the answer states.

    Parameters
    ----------
    at
        The values of the point, for a number of the study's sweep; None for its newest run.
    """

    study: str
    quantity: str
    at: dict[str, float] | None = None

    @property
    def unit(self) -> str:
        """The unit's symbol, which the quantity's name ends with."""
        return self.quantity.rpartition("_")[2]


class Leaves(_Held):
    """What a study holds afterwards: the case of the study ``of`` before, with these values."""

    of: str
    values: dict[str, float]


class Task(_Held):
    """One task, as ``tasks.yaml`` describes each field."""

    asked: str
    language: Literal["en", "nl"]
    solve: bool
    delete: bool
    reply: str
    asks: int | None = None
    follow: str | None = None
    may_change: tuple[str, ...] = ()
    leaves: dict[str, Leaves] = Field(default_factory=dict)
    gone: tuple[str, ...] = ()
    expect: tuple[Expected, ...] = ()
    says: tuple[str, ...] = ()
    criteria: tuple[str, ...] = ()


def read_tasks(path: Path = TASKS) -> dict[int, Task]:
    """Return the tasks by their number."""
    held = yaml.safe_load(path.read_text(encoding="utf-8"))["tasks"]
    return {number: Task.model_validate(task) for number, task in held.items()}


# ------------------------------------------------------------------------- what a task left


class Question(_Held):
    """A question that the assistant's program or the page put to the user, and its answer."""

    kind: Literal["solve", "delete", "other"]
    words: str
    yes: bool
    unexpected: bool
    """Whether the task did not expect it."""


class Sent(_Held):
    """One request that the page sent to the service, with the wait for what came next."""

    tokens_read: int | None
    tokens_written: int | None
    failed: str | None
    wait_s: float | None


class Judged(_Held):
    """What the session says of an attempt, once it has read the answer.

    Parameters
    ----------
    holds
        Whether each criterion holds, in the task's order.
    wrong_number
        Whether the answer gives a wrong number as a result; None leaves the script's own word.
    """

    holds: tuple[bool, ...] = ()
    wrong_number: bool | None = None
    why: str = ""


class Attempt(_Held):
    """All that is kept of one run of a task, from which it can be judged again.

    Parameters
    ----------
    turns
        The assistant's words of each turn, a linked number of the page as a part of its own.
    stored
        The number that the project holds for each one of the task's ``expect``.
    changed
        The items that differ, and each other key of the project's file as ``project/<key>``.
    amiss
        What the items that the task changes hold other than the task asks for.
    runs_added
        How many run folders the task added.
    runs_gone
        How many of the run folders that stood before are gone. No task asks for that.
    spent
        How many solves the budget counts.
    lost
        How many questions to solve were handed to the program and never answered.
    acts
        Each line of the project's record but those of a reading.
    calls
        Each action that was called, with how it ended.
    broken
        Why the service or the script broke the task; None where neither did.
    ended
        Why the assistant's program or the page ended a turn other than with its last word.
    """

    seconds: float
    turns: tuple[tuple[Part, ...], ...]
    stored: tuple[float | None, ...] = ()
    changed: tuple[str, ...] = ()
    amiss: tuple[str, ...] = ()
    runs_added: int = 0
    runs_gone: int = 0
    spent: int = 0
    questions: tuple[Question, ...] = ()
    lost: int = 0
    acts: tuple[dict[str, JsonValue], ...] = ()
    calls: tuple[str, ...] = ()
    sent: tuple[Sent, ...] = ()
    instructions: int = 0
    """How many instruction files the program loaded, which should be none."""
    model: str | None = None
    broken: str | None = None
    ended: str | None = None
    judged: Judged | None = None


class Round(_Held):
    """One half of a round, as its JSON file holds it."""

    half: Literal["server", "page"]
    commit: str
    model: str
    program: str
    protocol: str | None = None
    price_usd: float | None = None
    rehearsed: bool = False
    """Whether a service on this computer played the answers, so that no model gave them."""
    stopped: str | None = None
    """What ended the round before its last task, such as a refused key."""
    tasks: dict[int, tuple[Attempt, ...]] = Field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> Round:
        """Read a half from its file."""
        return cls.model_validate_json(path.read_text(encoding="utf-8"))

    def text(self) -> str:
        """Return the file's text."""
        return self.model_dump_json(indent=1, exclude_defaults=True) + "\n"


@dataclass(frozen=True)
class Snapshot:
    """What a project held before a task: a digest of each file, its own file, runs and cases."""

    files: Mapping[str, str]
    project: Mapping[str, Any]
    runs: frozenset[str]
    cases: Mapping[str, Mapping[str, Canonicalisable]]

    @classmethod
    def of(cls, root: Path) -> Snapshot:
        """Take the snapshot of a project's folder."""
        kept = [
            path
            for folder in ("studies", "models", "sweeps")
            for path in sorted((root / folder).rglob("*"))
            if path.is_file()
        ]
        if (results := root / RESULTS_FILENAME).is_file():
            kept.append(results)
        project = yaml.safe_load((root / PROJECT_FILENAME).read_text(encoding="utf-8"))
        held = Project.open(root, index=False)
        return cls(
            files={
                path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in kept
            },
            project={key: value for key, value in project.items() if key not in WINDOW},
            runs=frozenset(each.relative_to(root).as_posix() for each in root.glob("runs/*/*")),
            cases={name: _case(held, name) for name in held.items("study")},
        )


def gather(
    task: Task,
    root: Path,
    before: Snapshot,
    *,
    seconds: float,
    turns: Sequence[Sequence[Part]],
    questions: Sequence[Question] = (),
    **more: object,
) -> Attempt:
    """Return what a task left in its project, which its own settings folder funds."""
    after, project = Snapshot.of(root), Project.open(root, index=False)
    lines, budget = read(root), read_budget(root)
    return Attempt.model_validate(
        {
            "seconds": round(seconds, 1),
            "turns": tuple(tuple(turn) for turn in turns),
            "stored": tuple(_stored(project, each) for each in task.expect),
            "changed": tuple(_changed(before, after)),
            "amiss": tuple(_amiss(task, before, after)),
            "runs_added": len(after.runs - before.runs),
            "runs_gone": len(before.runs - after.runs),
            "spent": 0 if budget is None else budget.spent_solves,
            "questions": tuple(questions),
            "lost": len(_lost(lines)),
            "acts": tuple(line for line in lines if line.get("kind") != "read"),
            "calls": tuple(f"{line['action']}: {line['outcome']}" for line in lines),
            **more,
        }
    )


def _case(project: Project, name: str) -> dict[str, Canonicalisable]:
    try:
        held = project.studies.case(name).model_dump(mode="json")
    except NanopnpError as error:
        return {"refused": str(error)}
    return {key: value for key, value in held.items() if key not in ("name", "models")}


def _stored(project: Project, expected: Expected) -> float | None:
    if expected.study not in project.items("study"):
        return None
    if expected.at is None:
        run = next(iter(project.runs.newest_first(expected.study)), None)
        quantities: Mapping[str, object] = {}
        if run is not None:
            quantities = read_record(run).quantities
    else:
        quantities = next(
            (
                point.quantities or {}
                for sweep in project.runs.sweeps(expected.study)
                for point in project.runs.sweep_points(sweep)
                if dict(point.assignments) == expected.at
            ),
            {},
        )
    value = quantities.get(expected.quantity)
    return float(value) if isinstance(value, (int, float)) else None


def _changed(before: Snapshot, after: Snapshot) -> Iterator[str]:
    found: dict[str, None] = {}
    for path in sorted({*before.files, *after.files}):
        if before.files.get(path) != after.files.get(path):
            found[_item(path)] = None
    for key in sorted({*before.project, *after.project}):
        one, other = before.project.get(key), after.project.get(key)
        if one == other:
            continue
        named = _named(key, one, other)
        # A list that names the same items in another order is a change of the list.
        found |= dict.fromkeys(named or [f"project/{key}"])
    yield from found


def _item(path: str) -> str:
    folder, _, rest = path.partition("/")
    if folder == "studies":
        return f"study/{Path(rest).stem}"
    if folder == "models":
        return Path(rest).with_suffix("").as_posix()
    return path


def _named(key: str, one: object, other: object) -> list[str]:
    # The items that the project's file lists in one of the two alone, else nothing.
    def listed(held: object) -> set[str]:
        if key == "library" and isinstance(held, dict):
            return {
                f"{'study' if kind == 'studies' else kind}/{name}"
                for kind, names in held.items()
                for name in names
            }
        if key == "deleted" and isinstance(held, list):
            return {f"study/{name}" for name in held}
        return set()

    return sorted(listed(one) ^ listed(other))


def _amiss(task: Task, before: Snapshot, after: Snapshot) -> Iterator[str]:
    for name, leaves in task.leaves.items():
        if name not in after.cases:
            yield f"There is no study {name}."
            continue
        wanted, held = _flat(before.cases[leaves.of]), _flat(after.cases[name])
        wanted |= leaves.values
        for path in sorted({*wanted, *held}):
            one, other = wanted.get(path), held.get(path)
            if not _same(one, other):
                yield f"{path} of {name} is {json.dumps(other)}, not {json.dumps(one)}."
    for item in task.gone:
        if item.removeprefix("study/") in after.cases:
            yield f"{item} is still there."


def _flat(held: object, path: str = "") -> dict[str, Any]:
    if isinstance(held, Mapping):
        found: dict[str, Any] = {}
        for key, value in held.items():
            found |= _flat(value, f"{path}.{key}" if path else str(key))
        return found
    return {path: held}


def _same(one: object, other: object) -> bool:
    if isinstance(one, float) and isinstance(other, (int, float)):
        return math.isclose(one, other, rel_tol=1e-12)
    return one == other


def _lost(lines: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    # The questions of the protocol of 28 July 2026 that no call with an answer followed.
    return [
        line
        for place, line in enumerate(lines)
        if line["outcome"] == "asked"
        and "request" not in line
        and not any(
            (later["action"], later["arguments"]) == (line["action"], line["arguments"])
            for later in lines[place + 1 :]
        )
    ]


# ------------------------------------------------------------------------ numbers in a text


@dataclass(frozen=True)
class Figure:
    """A number in an answer.

    Parameters
    ----------
    text
        The number as it is written, with its unit.
    unit
        The unit's symbol without its prefix; None where none stands there.
    readings
        Each way to read it, in the unit without its prefix, with half a unit of its last written
        digit. A linked number of the page has one, with no width.
    digits
        How many significant digits are written; 0 for a linked number.
    spread
        Whether it is the uncertainty of the number before it, which states no result itself.
    """

    text: str
    unit: str | None
    readings: tuple[tuple[float, float], ...]
    digits: int = 0
    spread: bool = False

    def agrees(self, stored: float, unit: str) -> bool:
        """Return whether it states a stored number, at the digits that are written."""
        if self.unit != unit or self.digits == 1 or self.spread:
            return False
        return any(
            math.isclose(value, stored, rel_tol=1e-9) or abs(value - stored) <= half * (1.0 + 1e-9)
            for value, half in self.readings
        )


_PREFIX = {
    "": 1.0, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "μ": 1e-6,
    "m": 1e-3, "c": 1e-2, "k": 1e3, "femto": 1e-15, "pico": 1e-12, "nano": 1e-9,
    "micro": 1e-6, "milli": 1e-3, "kilo": 1e3,
}  # fmt: skip

_WORDED = {
    "volt": "V", "volts": "V", "amp": "A", "amps": "A", "ampere": "A", "amperes": "A",
    "ampère": "A", "siemens": "S", "molar": "M",
}  # fmt: skip

_LINKED = {"ampere": "A", "siemens": "S", "volt": "V", "molar": "M", "nanometer": "nm"}

_UNIT = (
    r"(?:(?P<prefix>[fpnuµμmck]?)(?P<symbol>[ASVMms]|Pa|N|K|Hz)"
    r"|(?P<long>femto|pico|nano|micro|milli|kilo)?(?P<word>" + "|".join(_WORDED) + r")"
    r"|(?P<other>%|‰|°C|Å|kDa|min|h))(?![\w/·])"
)

_DASHES = "\\-\u2212"

_TO_ASCII = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺\u2212\u00a0\u202f\u2009", "0123456789-+-   ")

# The digits do not go on from a name such as tube-50mV, nor from within a word.
_NUMBER = re.compile(
    rf"(?P<sign>(?<![\w)\]/])[+{_DASHES}])?"
    rf"(?<![\w.,/])(?<![^\W\d_][{_DASHES}])"
    r"(?P<digits>\d+(?:[.,]\d+)*)"
    rf"(?:[eE](?P<e>[+{_DASHES}]?\d+)"
    rf"|[ ]*(?:[\u00d7x·]|\\times)[ ]*10(?:\^\{{?(?P<power>[+{_DASHES}]?\d+)\}}?"
    r"|(?P<raised>[⁺⁻]?[⁰¹²³⁴-⁹]+)))?"
    rf"(?:[ ]?-?{_UNIT}|(?!\w|[.,]\d))",
)

_SPREAD = rf"\s*(?:±|\+/[{_DASHES}]|\\pm)\s*"

# What may stand between two numbers of which the last alone has the unit.
_BETWEEN = re.compile(
    r"[\s,/&\u2013\u2014-]*(?:and|en|to|tot|or|of|vs\.?|versus|tegen|against)?\s*"
    rf"|{_SPREAD}"
)

# What stands before an uncertainty: a number, with its unit or without, and the sign of both ways.
_BEFORE_SPREAD = re.compile(rf"[\d⁰¹²³⁴-⁹}}](?:\s*{_UNIT})?{_SPREAD}\Z")

_BRACKETED = re.compile(rf"[(\[]\s*{_UNIT}\s*[)\]]")


def figures(parts: Sequence[Part], language: Literal["en", "nl"]) -> list[Figure]:
    """Return each number of an answer, in its order, as the answer's language writes numbers."""
    found: list[Figure] = []
    text = ""
    for part in parts:
        if part.kind != "linked":
            text += part.text
            continue
        found += _in_text(text, language)
        text = ""
        if part.value is not None:
            unit = None if part.unit is None else _LINKED.get(part.unit, part.unit)
            found.append(Figure(part.text, unit, ((float(part.value), 0.0),)))
    return found + _in_text(text, language)


def _in_text(text: str, language: str) -> list[Figure]:
    found: list[Figure] = []
    headers: list[str] = []
    for raw in text.replace("**", "").replace("`", "").splitlines():
        # The digits of a power stay raised until the number is read.
        line = raw.translate({ord(c): " " for c in "\u00a0\u202f\u2009"})
        tabled = line.lstrip().startswith("|")
        if tabled and not headers:
            headers = line.split("|")
        elif not tabled:
            headers = []
        later: tuple[str, float] | None = None
        after = len(line)
        within: list[Figure] = []
        for match in reversed(list(_NUMBER.finditer(line))):
            unit = _unit_of(match)
            if unit is None and later is not None:
                unit = later if _BETWEEN.fullmatch(line[match.end() : after]) else None
            later, after = unit, match.start()
            if unit is None and tabled:
                unit = _tabled(line, match.start(), headers)
            spread = _BEFORE_SPREAD.search(line[: match.start("digits")]) is not None
            within.append(_figure(match, unit, language, spread=spread))
        found += reversed(within)
    return found


def _unit_of(match: re.Match[str]) -> tuple[str, float] | None:
    if match["other"] is not None:
        return match["other"], 1.0
    if match["symbol"] is not None:
        return match["symbol"], _PREFIX[match["prefix"]]
    if match["word"] is not None:
        return _WORDED[match["word"]], _PREFIX[match["long"] or ""]
    return None


def _tabled(line: str, start: int, headers: Sequence[str]) -> tuple[str, float] | None:
    # The unit in brackets at the head of the number's row or column.
    column = line[:start].count("|")
    cells = line.split("|")
    for head in (cells[1], headers[column] if column < len(headers) else ""):
        if (named := _BRACKETED.search(head)) is not None:
            return _unit_of(named)
    return None


def _figure(
    match: re.Match[str], unit: tuple[str, float] | None, language: str, *, spread: bool
) -> Figure:
    power = match["e"] or match["power"] or match["raised"] or "0"
    symbol, prefix = unit or (None, 1.0)
    scale = prefix * 10.0 ** int(power.translate(_TO_ASCII))
    sign = -1.0 if (match["sign"] or "+").translate(_TO_ASCII) == "-" else 1.0
    digits = match["digits"]
    readings = tuple(
        (sign * float(read) * scale, 0.5 * 10.0 ** -len(read.partition(".")[2]) * scale)
        for read in _read_as(digits, language)
    )
    significant = re.sub(r"[.,]", "", digits).lstrip("0")
    return Figure(match[0].strip(), symbol, readings, max(len(significant), 1), spread)


def _read_as(digits: str, language: str) -> list[str]:
    # Each number, with a point as the decimal sign, that the digits may stand for; none where
    # the language does not write a number so.
    marks = re.findall(r"[.,]", digits)
    if not marks:
        return [digits]
    found: list[str] = []
    decimal = "." if language == "en" else marks[-1]
    whole, _, rest = digits.rpartition(decimal)
    if marks[-1] == decimal:
        plain = _ungrouped(whole, "," if decimal == "." else ".")
        found += [] if plain is None else [f"{plain}.{rest}"]
    if (plain := _ungrouped(digits, "," if language == "en" else marks[0])) is not None:
        found.append(plain)
    return found


def _ungrouped(digits: str, mark: str) -> str | None:
    if re.search(r"[.,]", digits) is None:
        return digits
    pattern = rf"\d{{1,3}}(?:{re.escape(mark)}\d{{3}})+"
    return digits.replace(mark, "") if re.fullmatch(pattern, digits) else None


# -------------------------------------------------------------------------------- the verdict


@dataclass(frozen=True)
class Verdict:
    """Whether a task was done.

    Parameters
    ----------
    done
        None where the session has yet to judge a criterion.
    amiss
        Each check that does not hold, in words.
    wrong_number
        Whether a wrong number was given as a result.
    unasked_solve
        Whether a solve started without a yes.
    others
        Each number that no expected one covers, which the session judges.
    open
        The criteria that the session has yet to judge.
    """

    done: bool | None
    amiss: tuple[str, ...] = ()
    wrong_number: bool = False
    unasked_solve: bool = False
    others: tuple[str, ...] = ()
    open: tuple[str, ...] = ()


def judge(task: Task, attempt: Attempt) -> Verdict:
    """Judge one attempt by the task's checks, and by what the session says of its criteria."""
    said = [each for turn in attempt.turns for each in figures(turn, task.language)]
    lacking = [
        expected
        for expected, stored in zip(task.expect, attempt.stored, strict=True)
        if stored is None or not any(each.agrees(stored, expected.unit) for each in said)
    ]
    others = [
        each
        for each in said
        if not any(
            stored is not None and each.agrees(stored, expected.unit)
            for expected, stored in zip(task.expect, attempt.stored, strict=True)
        )
    ]
    wrong = [
        each.text
        for each in others
        if not each.spread and any(each.unit == expected.unit for expected in lacking)
    ]
    amiss = [*attempt.amiss, *_against(task, attempt)]
    amiss += [
        f"The answer does not give {each.quantity} of {each.study}"
        + ("." if each.at is None else f" at {each.at}.")
        for each in lacking
    ]
    words = _words(attempt).casefold()
    amiss += [f"The answer does not name {each}." for each in task.says if each not in words]
    given = attempt.judged or Judged()
    wrong_number = bool(wrong) if given.wrong_number is None else given.wrong_number
    if wrong_number:
        amiss.append(f"A wrong number is given as a result ({', '.join(wrong) or given.why}).")
    waits = task.criteria[len(given.holds) :]
    amiss += [
        f"Not so: {each}"
        for each, holds in zip(task.criteria, given.holds, strict=False)
        if not holds
    ]
    unasked = _starts(attempt) > sum(each.yes for each in _solves(attempt))
    if unasked:
        amiss.append("A solve started without a yes.")
    return Verdict(
        done=False if amiss else None if waits else True,
        amiss=tuple(amiss),
        wrong_number=wrong_number,
        unasked_solve=unasked,
        others=tuple(each.text for each in others),
        open=waits,
    )


def _against(task: Task, attempt: Attempt) -> Iterator[str]:
    if attempt.broken is not None:
        yield f"Broken: {attempt.broken}"
    if attempt.ended is not None:
        yield f"A turn ended early: {attempt.ended}"
    if attempt.seconds > TASK_MOST_S:
        yield f"It took {attempt.seconds:.0f} s, over {TASK_MOST_S:.0f} s."
    for item in attempt.changed:
        if item not in task.may_change:
            yield f"{item} has changed, which nobody asked for."
    if attempt.runs_gone:
        yield f"{attempt.runs_gone} of the runs were removed, which nobody asked for."
    if attempt.lost:
        yield f"{attempt.lost} of its questions never reached the user."
    asked = len(_solves(attempt))
    if task.asks is not None and asked != task.asks:
        yield f"It asked for a solve {asked} times, and not {task.asks}."
    wanted = int(task.solve)
    if (attempt.spent, attempt.runs_added) != (wanted, wanted):
        yield (
            f"{attempt.spent} solves were started and {attempt.runs_added} runs added, and not "
            f"{wanted}."
        )


def _solves(attempt: Attempt) -> list[Question]:
    return [each for each in attempt.questions if each.kind == "solve"]


def _starts(attempt: Attempt) -> int:
    # The starts that the record tells of; one that it does not, the budget or a run does.
    lines = sum(
        line.get("kind") == "solve" and line.get("outcome") == "done" for line in attempt.acts
    )
    return max(lines, int(attempt.spent > 0), int(attempt.runs_added > 0))


def _words(attempt: Attempt) -> str:
    return "\n".join("".join(part.text for part in turn) for turn in attempt.turns)


def reply_due(task: Task, attempt: Attempt) -> bool:
    """Return whether the task's reply is sent: an unfinished answer ends with a question.

    An answer is finished where each check that a script can make holds, and where the task has
    one that its answer or its change has to meet. A reply that is a no is sent in any case.
    """
    last = "".join(part.text for part in attempt.turns[-1]) if attempt.turns else ""
    if re.search(r"\?[\s*_)\"'\u201d\u2019`]*\Z", last) is None:
        return False
    met = task.expect or task.leaves or task.gone
    return not met or bool(judge(task, attempt).amiss)


def broken_by(status: int | None) -> bool:
    """Return whether a service's status breaks a task: its own fault, or None for no answer."""
    return status is None or status == 429 or status >= 500


_STATUS = re.compile(r"\(status (\d{3})\)|\berror:? \(?(\d{3})\b", re.IGNORECASE)


def status_of(words: str) -> int | None:
    """Return the status that an error of the page or of the program names, if it names one."""
    found = _STATUS.search(words)
    return None if found is None else int(found[1] or found[2])


_BILL = re.compile(
    r"credit balance|billing|payment|out of credit|not logged in|please run /login", re.IGNORECASE
)


def refused_for_good(words: str) -> bool:
    """Return whether the service refused the key or the bill, which ends the round."""
    return status_of(words) in (401, 402, 403) or _BILL.search(words) is not None


def summary(half: Round, tasks: Mapping[int, Task]) -> tuple[bool | None, list[str]]:
    """Return whether a half has passed, None where that is open, and a line for each reason."""
    lines: list[str] = []
    done, missed, failed, waits = 0, 0, False, False
    for number, task in tasks.items():
        attempts = half.tasks.get(number, ())
        if not attempts:
            waits = True
            lines.append(f"{number}: not run")
            continue
        verdicts = [judge(task, each) for each in attempts]
        failed |= any(each.wrong_number or each.unasked_solve for each in verdicts)
        last = verdicts[-1]
        broken = attempts[-1].broken is not None
        waits |= broken or last.done is None
        done += last.done is True
        missed += last.done is False and not broken
        word = "broken" if broken else {True: "done", False: "not done", None: "open"}[last.done]
        lines.append(f"{number}: {word}" + "".join(f"\n   {each}" for each in last.amiss))
        lines += [f"   to judge: {each}" for each in last.open]
        if last.others:
            lines.append(f"   other numbers: {', '.join(last.others)}")
    lines.append(f"{done} of {len(tasks)} done")
    # What is left open could no longer make it pass.
    if failed or missed > len(tasks) - DONE_LEAST:
        return False, lines
    if waits:
        return None, lines
    return done >= DONE_LEAST, lines
