"""The package's error base, its general classes, the exit codes and the classifier over them."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import ClassVar, Final, cast

__all__ = [
    "EXIT_CANCELLED",
    "EXIT_CASE",
    "EXIT_CONVERGENCE",
    "EXIT_GATE",
    "EXIT_MEANINGS",
    "EXIT_OK",
    "EXIT_PIPE",
    "EXIT_UNEXPECTED",
    "EXIT_USAGE",
    "FOREIGN_EXIT_CODES",
    "ComputedValueError",
    "InvalidValueError",
    "MissingFileError",
    "NanopnpError",
    "Refusal",
    "RuledValueError",
    "UnknownNameError",
    "classify",
    "listed",
    "numbered",
    "refusal_of",
    "rules_in",
    "worded",
]

EXIT_OK: Final = 0

EXIT_UNEXPECTED: Final = 1

EXIT_USAGE: Final = 2

EXIT_CASE: Final = 3

EXIT_GATE: Final = 4

EXIT_CONVERGENCE: Final = 5

EXIT_CANCELLED: Final = 130

EXIT_PIPE: Final = 141

EXIT_MEANINGS: Final[dict[int, str]] = {
    EXIT_OK: "The command succeeded.",
    EXIT_UNEXPECTED: "An unexpected failure. It is the only kind whose traceback is worth "
    "keeping: run the command again with --traceback.",
    EXIT_USAGE: "A usage error: the command line was wrong.",
    EXIT_CASE: "The schema or the validation refused the case. A retry fails in the same way.",
    # QR-12: a gate's diagnostic names the quantity and the place.
    EXIT_GATE: "A numerical gate stopped the run and named the quantity and the place.",
    # FR-17, NUM-16: the ladder and the damped Newton method.
    EXIT_CONVERGENCE: "Newton or the continuation ladder did not converge.",
    EXIT_CANCELLED: "A token or SIGINT cancelled the run.",
    EXIT_PIPE: "The program that read the output stopped before its end, as `head` does.",
}

FOREIGN_EXIT_CODES: Final[dict[str, int]] = {
    "pydantic_core._pydantic_core:ValidationError": EXIT_CASE,
    # the path is as wrong on a retry, and a job array retries "unexpected"
    "builtins:FileNotFoundError": EXIT_CASE,
    "builtins:KeyboardInterrupt": EXIT_CANCELLED,
}
"""The exit codes of errors the package does not define, keyed ``module:Class``, so that
classifying imports none of their modules."""


def _rebuilt(
    cls: type[NanopnpError], args: tuple[object, ...], state: dict[str, object]
) -> NanopnpError:
    # The built-in class whose layout the instance has makes it, so that no own __init__ runs.
    native: type[BaseException] = cls
    while native.__module__ != "builtins":
        native = cast("type[BaseException]", native.__base__)
    error = native.__new__(cls, *args)
    error.args = args
    error.__dict__.update(state)
    return error


class NanopnpError(Exception):
    """The base of every error the package raises.

    Parameters
    ----------
    message
        The words, less the file they are about.
    case_paths
        The dotted case paths the error is about, as the case writes them, the one to correct
        first.
    file
        The file read, or a case's label, which ``str()`` puts before the words.
    rule
        The identifiers of the clauses the error enforces, the class's own where none is given.
        No text shows them: a test, an agent and ``--traceback`` read them here.
    """

    exit_code: ClassVar[int]

    rule: tuple[str, ...] = ()

    criterion: str = ""
    """The check a gate's refusal failed, as ``chord clearance``; empty for any other error."""

    numbers: tuple[tuple[str, float], ...] = ()
    """What a gate measured, by name, in the units its words state, for a reader to word anew."""

    def __init__(
        self,
        message: str = "",
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
    ) -> None:
        super().__init__(message)
        self.message = message
        self.case_paths = tuple(case_paths)
        self.file = file
        if rule:
            self.rule = tuple(rule)

    def __str__(self) -> str:
        """Return the words, the file they are about first where there is one."""
        return f"{self.file}: {self.message}" if self.file else str(self.message)

    def __reduce__(self) -> tuple[Callable[..., NanopnpError], tuple[object, ...]]:
        """Return how to rebuild the error with its fields, no class's own constructor run."""
        return _rebuilt, (type(self), self.args, dict(self.__dict__))


class InvalidValueError(NanopnpError):
    """A value given by the case, a file, a command or a public function's caller is refused."""

    exit_code = EXIT_CASE


class UnknownNameError(InvalidValueError):
    """A name given by the case, a file, a command or a caller names nothing known."""


class MissingFileError(InvalidValueError):
    """A file given by the case, a command or a caller does not exist."""


class ComputedValueError(NanopnpError):
    """A value the program computed is refused."""

    exit_code = EXIT_GATE


class RuledValueError(InvalidValueError, ValueError):
    """A validator's refusal of a value, with the clauses it enforces in its ``rule``.

    Pydantic turns a ``ValueError`` alone into a problem of the document, and keeps the
    exception, so that ``rules_in`` reads its ``rule``.
    """


def rules_in(problems: Iterable[Mapping[str, object]]) -> tuple[str, ...]:
    """Return the clauses of the validators' refusals among a schema's problems, each once."""
    found: dict[str, None] = {}
    for problem in problems:
        context = problem.get("ctx")
        error = context.get("error") if isinstance(context, Mapping) else None
        if isinstance(error, RuledValueError):
            found.update(dict.fromkeys(error.rule))
    return tuple(found)


@dataclass(frozen=True)
class Refusal:
    """An error's fields, its class's name and its exit code, where no exception goes."""

    kind: str
    message: str
    case_paths: tuple[str, ...]
    file: str | None
    exit_code: int
    rule: tuple[str, ...] = ()
    criterion: str = ""
    numbers: tuple[tuple[str, float], ...] = ()

    def __str__(self) -> str:
        """Return the words, the file they are about first where there is one."""
        return f"{self.file}: {self.message}" if self.file else self.message


def refusal_of(error: BaseException) -> Refusal:
    """Return the refusal an error carries; a foreign error's words are its ``str()``."""
    if isinstance(error, NanopnpError):
        return Refusal(
            type(error).__name__,
            str(error.message),
            error.case_paths,
            error.file,
            classify(error),
            error.rule,
            error.criterion,
            error.numbers,
        )
    return Refusal(type(error).__name__, str(error), (), None, classify(error))


def classify(error: BaseException) -> int:
    """Return the exit code for an exception: its class's code, or the unexpected-error code."""
    for klass in type(error).__mro__:
        code = vars(klass).get("exit_code")
        if isinstance(code, int) and issubclass(klass, NanopnpError):
            return code
        code = FOREIGN_EXIT_CODES.get(f"{klass.__module__}:{klass.__qualname__}")
        if code is not None:
            return code
    return EXIT_UNEXPECTED


def numbered(numbers: Mapping[str, float] | None) -> tuple[tuple[str, float], ...]:
    """Return what a gate measured as a refusal carries it: its names and values, in order."""
    return tuple((name, float(value)) for name, value in (numbers or {}).items())


def listed(items: Iterable[object], conjunction: str = "and") -> str:
    """Return items in words, as ``a, b and c``; ``conjunction`` joins the last two."""
    words = [str(item) for item in items]
    if len(words) < 2:
        return "".join(words) or "none"
    return f"{', '.join(words[:-1])} {conjunction} {words[-1]}"


def worded(value: object) -> str:
    """Return a value in words: a list's items joined, a mapping's pairs as *name = value*.

    An empty container is ``none``; a container of two items or more inside another stands in
    parentheses, so that ``[[1, 2], [3, 4]]`` reads ``(1, 2), (3, 4)`` and keeps its grouping.
    """
    if isinstance(value, Mapping | list | tuple | set | frozenset) and not value:
        return "none"
    if isinstance(value, Mapping):
        return ", ".join(f"{key} = {_inner(item)}" for key, item in value.items())
    if isinstance(value, list | tuple | set | frozenset):
        return ", ".join(_inner(item) for item in value)
    return str(value)


def _inner(value: object) -> str:
    nested = isinstance(value, Mapping | list | tuple | set | frozenset) and len(value) > 1
    return f"({worded(value)})" if nested else worded(value)
