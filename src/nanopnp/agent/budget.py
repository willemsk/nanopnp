"""The budget of an assistant's solves in a project: the user's two limits, and what is spent."""

from __future__ import annotations

import hashlib
import logging
import math
import os
import re
import secrets
import sys
from collections.abc import Mapping
from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Final, Literal

import yaml
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, FiniteFloat, ValidationError

from nanopnp.api.project import atomic_write_bytes, project_lock
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import EXIT_GATE, InvalidValueError, NanopnpError
from nanopnp.core.paths import config_root

if sys.platform == "darwin":
    import fcntl

__all__ = [
    "BUDGETS_FOLDER",
    "BUDGET_SCHEMA",
    "HOLD_S",
    "Budget",
    "BudgetError",
    "Hold",
    "HoldLostError",
    "Holding",
    "Program",
    "budget_file",
    "clear_budget",
    "read_budget",
    "ready_budget",
    "seconds_of",
    "set_budget",
    "take",
    "time_words",
]

logger = logging.getLogger(__name__)

BUDGET_SCHEMA: Final = "nanopnp/budget/v0.11"
"""The schema that a budget's file names."""

BUDGETS_FOLDER = "agent-budgets"
"""The folder of the budgets, in the user's own settings folder and never in a project."""

HOLD_S = 30.0
"""How long a program that has written nothing still holds a budget, in seconds."""

Program = Literal["server", "workbench"]
"""What may solve on a budget: an assistant's server, or the workbench."""

_HOLDERS: Mapping[Program, str] = {"server": "An assistant's server", "workbench": "The workbench"}

_SECONDS = {"s": 1.0, "min": 60.0, "h": 3600.0}

_TIME = re.compile(r"(\d+(?:\.\d*)?|\.\d+)\s*(s|min|h)")

_Spent = Annotated[FiniteFloat, Field(ge=0.0)]


def _now() -> datetime:
    return datetime.now(UTC)


class BudgetError(NanopnpError):
    """The budget lets no solve start: there is none, it is used up, or it is held."""

    exit_code = EXIT_GATE
    rule = ("FR-56",)


class HoldLostError(BudgetError):
    """The budget was cleared, or another program holds it, so this one's solves have to stop."""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Holding(_Strict):
    """The program that solves on a budget now, as the budget's file names it."""

    id: str
    program: Program
    at: AwareDatetime
    beat: AwareDatetime
    """When the program last wrote the time that it has spent."""

    @property
    def live(self) -> bool:
        """Whether the program wrote within the last :data:`HOLD_S`, by its clock or by ours."""
        return abs((_now() - self.beat).total_seconds()) <= HOLD_S


class Budget(_Strict):
    """The two limits that the user set for a project, and what is spent of each."""

    schema_: Literal["nanopnp/budget/v0.11"] = Field(default=BUDGET_SCHEMA, alias="schema")
    project: str
    """The project's folder, so that a budget holds for no other project."""
    time_limit_s: Annotated[FiniteFloat, Field(gt=0.0)]
    solves: Annotated[int, Field(ge=1)]
    set_at: AwareDatetime
    spent_s: _Spent = 0.0
    spent_solves: Annotated[int, Field(ge=0)] = 0
    hold: Holding | None = None

    @property
    def left_s(self) -> float:
        """The time that is left, in seconds, never under 0."""
        return max(self.time_limit_s - self.spent_s, 0.0)

    @property
    def left_solves(self) -> int:
        """The number of solves that is left, never under 0."""
        return max(self.solves - self.spent_solves, 0)


@dataclass(frozen=True)
class Hold:
    """One program's hold of a project's budget, which :func:`take` gives.

    Parameters
    ----------
    root
        The project's folder.
    id
        What tells this hold from any other in the budget's file.
    """

    root: Path
    id: str

    def count(self, solves: int) -> None:
        """Count further solves on the budget, before they start.

        Raises
        ------
        HoldLostError
            If the budget is no longer held by this hold.
        BudgetError
            If no time is left, or fewer solves than these.
        """
        with project_lock(self.root):
            held = self._held()
            _check_left(held, solves)
            _write(self.root, held, spent_solves=held.spent_solves + solves)

    def give_back(self, solves: int) -> None:
        """Take solves that never started off what is counted; nothing where the hold is lost.

        A budget that was set again meanwhile has nothing spent, and keeps that.
        """
        with project_lock(self.root):
            try:
                held = self._held()
            except HoldLostError:
                return
            _write(self.root, held, spent_solves=max(held.spent_solves - solves, 0))

    def spend(self, seconds: float) -> float:
        """Add solving time to what is spent, and return the seconds that are left.

        It also says that this program still solves, so it is called well within :data:`HOLD_S`
        of the last time, with 0 s where there is nothing to add.

        Raises
        ------
        HoldLostError
            If the budget is no longer held by this hold. The time is then not added.
        """
        with project_lock(self.root):
            held = self._held()
            assert held.hold is not None
            beat = held.hold.model_copy(update={"beat": _now()})
            return _write(self.root, held, spent_s=held.spent_s + seconds, hold=beat).left_s

    def close(self) -> None:
        """Let the budget go; nothing where this hold no longer has it."""
        with project_lock(self.root):
            try:
                held = self._held()
            except HoldLostError:
                return
            _write(self.root, held, hold=None)

    def _held(self) -> Budget:
        # A read that fails for a moment, which raises here, is no budget that was cleared.
        budget = _read(self.root)
        if budget is None:
            raise HoldLostError(
                "The budget for an assistant's solves was cleared, so the solve stops."
            )
        if budget.hold is None or budget.hold.id != self.id:
            raise HoldLostError(
                "Another program took the budget for an assistant's solves, or the user cleared it "
                "and set it again, so this solve stops."
            )
        return budget


def budget_file(root: str | Path) -> Path:
    """Return the file of a project's budget, whether or not there is one.

    It is named by the project's path, so a project that is moved or copied has no budget.
    """
    digest = hashlib.sha256(_named(root).encode("utf-8", "surrogateescape")).hexdigest()
    return config_root() / BUDGETS_FOLDER / f"{digest[:16]}.yaml"


def read_budget(root: str | Path) -> Budget | None:
    """Return a project's budget; None where none is set, or where its file does not read."""
    try:
        return _read(root)
    except OSError as error:
        logger.warning(
            "The budget in %s does not read, so none is set: %s", budget_file(root), error
        )
        return None


def _read(root: str | Path) -> Budget | None:
    file = budget_file(root)
    with project_lock(root):
        try:
            text = file.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except UnicodeDecodeError as error:
            logger.warning("The budget in %s does not read, so none is set: %s", file, error)
            return None
    try:
        budget = Budget.model_validate(load_yaml(text))
    except ValidationError as error:
        places = {".".join(map(str, each["loc"])) for each in error.errors()}
        logger.warning(
            "The budget in %s does not read, so none is set. Look at: %s",
            file,
            ", ".join(sorted(places)) or "the whole file",
        )
        return None
    except (yaml.YAMLError, InvalidValueError) as error:
        logger.warning("The budget in %s does not read, so none is set: %s", file, error)
        return None
    if budget.project != _named(root):
        logger.warning(
            "The budget in %s is for the project in %s, so none is set.", file, budget.project
        )
        return None
    return budget


def set_budget(root: str | Path, *, time_limit_s: float, solves: int) -> Budget:
    """Set both limits of a project's budget, with nothing spent, and return it.

    A solve of an assistant's server that runs meanwhile is stopped once the new time is spent,
    and no later than at the time that was left as it started.

    Raises
    ------
    InvalidValueError
        If a limit is not over 0, or the time has no end.
    OSError
        If the file cannot be written.
    """
    if not (time_limit_s > 0.0 and math.isfinite(time_limit_s)):
        raise InvalidValueError(f"The time limit is {time_limit_s:g} s. It must be over 0 s.")
    if solves < 1:
        raise InvalidValueError(f"The number of solves is {solves}. It must be 1 or more.")
    with project_lock(root):
        stood = read_budget(root)
        hold = stood.hold if stood is not None else None
        made = Budget(
            project=_named(root),
            time_limit_s=time_limit_s,
            solves=solves,
            set_at=_now(),
            hold=hold if hold is not None and hold.live else None,
        )
        return _write(root, made)


def clear_budget(root: str | Path) -> bool:
    """Remove a project's budget, which also stops what solves on it; return whether one was set.

    Raises
    ------
    OSError
        If the file cannot be removed.
    """
    with project_lock(root):
        try:
            budget_file(root).unlink()
        except FileNotFoundError:
            return False
    return True


def ready_budget(root: str | Path, solves: int) -> Budget:
    """Return a project's budget where it lets solves start now; nothing is counted.

    Raises
    ------
    BudgetError
        As :func:`take` would.
    """
    with project_lock(root):
        budget = read_budget(root)
        if budget is None:
            raise BudgetError(
                "No budget for an assistant's solves is set for this project, so none starts. The "
                "user sets a time and a number of solves with `nanopnp agent budget`, which "
                f"writes them to {budget_file(root)}."
            )
        _check_left(budget, solves)
        if budget.hold is not None and budget.hold.live:
            raise BudgetError(
                f"{_HOLDERS[budget.hold.program]} is solving on this project's budget now. Wait "
                "until it has ended, and ask again. A program that was closed as it solved lets "
                f"the budget go within {time_words(HOLD_S)}."
            )
    return budget


def take(root: str | Path, solves: int, program: Program) -> Hold:
    """Count solves on a project's budget, and hold it for the program that runs them.

    A program that holds the budget and has written nothing for :data:`HOLD_S` is taken for dead,
    and what it last wrote stays spent.

    Raises
    ------
    BudgetError
        If no budget is set, no time is left, fewer solves are left than these, or another
        program holds the budget.
    """
    with project_lock(root):
        budget = ready_budget(root, solves)
        now = _now()
        hold = Holding(id=secrets.token_hex(8), program=program, at=now, beat=now)
        _write(root, budget, spent_solves=budget.spent_solves + solves, hold=hold)
    return Hold(Path(root), hold.id)


def seconds_of(text: str) -> float:
    """Return a time typed as a number with s, min or h, such as ``90s``, in seconds.

    Raises
    ------
    InvalidValueError
        If the text is no such time, or the time is not over 0 s.
    """
    found = _TIME.fullmatch(text.strip())
    if found is None:
        raise InvalidValueError(
            f"“{text}” is not a time. Write a number with s, min or h, such as 90s or 2h."
        )
    number, unit = found.groups()
    seconds = float(number) * _SECONDS[unit]
    if not seconds > 0.0:
        raise InvalidValueError(f"The time limit is {text.strip()}. It must be over 0 s.")
    return seconds


def time_words(seconds: float) -> str:
    """Return a time in words to the second, such as ``1 h 59 min 30 s``."""
    if 0.0 < seconds < 1.0:
        return "under 1 s"
    minutes, rest = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    parts = [(hours, "h"), (minutes, "min"), (rest, "s")]
    return " ".join(f"{number} {unit}" for number, unit in parts if number) or "0 s"


def _named(root: str | Path) -> str:
    folder = str(Path(root).resolve())
    if sys.platform == "darwin":
        # A path there may be typed in any case of its letters, and resolving it keeps them. This
        # gives the path as the disk holds it, and a folder that is gone has none.
        with suppress(OSError):
            opened = os.open(folder, os.O_RDONLY)
            try:
                return os.fsdecode(fcntl.fcntl(opened, fcntl.F_GETPATH, bytes(1024)).rstrip(b"\0"))
            finally:
                os.close(opened)
    return folder


def _check_left(budget: Budget, solves: int) -> None:
    again = "The user sets the limits again with `nanopnp agent budget`."
    if not budget.left_s:
        raise BudgetError(
            f"The time of the budget for an assistant's solves is used up. {again}",
        )
    if not solves <= budget.left_solves:
        asked = "1 solve" if solves == 1 else f"{solves} solves"
        raise BudgetError(
            f"This needs {asked}, and the budget for an assistant's solves has "
            f"{budget.left_solves} left. {again}"
        )


def _write(root: str | Path, budget: Budget, **changes: object) -> Budget:
    made = budget.model_copy(update=changes)
    file = budget_file(root)
    file.parent.mkdir(parents=True, exist_ok=True)
    held = made.model_dump(mode="json", by_alias=True, exclude_none=True)
    atomic_write_bytes(file, yaml.safe_dump(held, sort_keys=False).encode("utf-8"))
    return made
