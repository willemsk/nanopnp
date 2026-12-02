"""VER-88: every error descends from the base, resolves its exit code, and is raised by name."""

from __future__ import annotations

from pathlib import Path

from nanopnp.io.case_paths import case_fields
from nanopnp.validation.errors import (
    BUILTIN_RAISES,
    case_path_findings,
    class_findings,
    raise_findings,
)

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "src" / "nanopnp"

BASE = '''\
from __future__ import annotations

EXIT_UNEXPECTED = 1
EXIT_CASE = 3
EXIT_GATE = 4


class NanopnpError(Exception):
    """The base."""


class InvalidValueError(NanopnpError):
    exit_code = EXIT_CASE


class ComputedValueError(NanopnpError):
    exit_code = EXIT_GATE
'''

CLASSES = '''\
from __future__ import annotations

from nanopnp.core.errors import EXIT_UNEXPECTED, InvalidValueError, NanopnpError


class Stray(Exception):
    exit_code = 3


class Doubled(InvalidValueError, ValueError):
    pass


class Silent(NanopnpError):
    """No code."""


class Unexplained(NanopnpError):
    exit_code = EXIT_UNEXPECTED


class Explained(NanopnpError):
    """A failure.

    Exit 1: a programmer's broken invariant.
    """

    exit_code = EXIT_UNEXPECTED


class Inherits(InvalidValueError):
    pass
'''

RAISES = """\
from __future__ import annotations

from fastapi import HTTPException
from pydantic import BaseModel, field_validator

from nanopnp.core.errors import ComputedValueError, InvalidValueError


def refusal() -> InvalidValueError:
    return InvalidValueError("x")


def loose():
    return InvalidValueError("x")


def named():
    raise ComputedValueError("x")


def rethrown():
    try:
        named()
    except ComputedValueError:
        raise


def helped():
    raise refusal()


def unannotated():
    raise loose()


def unlisted():
    raise ValueError("x")


def listed():
    raise KeyError("x")


def framework():
    raise HTTPException(404)


class Model(BaseModel):
    x: int
    y: int

    @field_validator("x")
    @classmethod
    def check(cls, value):
        raise ValueError("x")

    @field_validator("y")
    @classmethod
    def check_key(cls, value):
        raise KeyError("y")


def stated():
    raise InvalidValueError("transport.stabilisation is off")


def carried():
    raise InvalidValueError(
        "transport.stabilisation is off", case_paths=("transport.stabilisation",)
    )


def blocked():
    raise InvalidValueError("supply inputs.profile")
"""

SOURCES = {"core/errors.py": BASE, "classes.py": CLASSES, "raises.py": RAISES}

LISTED = {
    "raises.py:listed: KeyError": "the oracle's row",
    "*: HTTPException": "the oracle's framework row",
    "raises.py:gone: KeyError": "names a raise no longer in the source",
}


def _line(source: str, text: str) -> int:
    return next(k for k, line in enumerate(source.splitlines(), 1) if line.startswith(text))


def test_ver88_each_class_off_the_base_or_without_its_code_is_found(tmp_path: Path) -> None:
    found = class_findings(tmp_path, SOURCES)
    assert [(f.path, f.line, f.where, f.what) for f in found] == [
        ("classes.py", _line(CLASSES, "class Stray"), "class Stray", what)
        for what in ("descends from the built-in Exception", "does not descend from NanopnpError")
    ] + [
        (
            "classes.py",
            _line(CLASSES, "class Doubled"),
            "class Doubled",
            "descends from the built-in ValueError",
        ),
        ("classes.py", _line(CLASSES, "class Silent"), "class Silent", "resolves no exit code"),
        (
            "classes.py",
            _line(CLASSES, "class Unexplained"),
            "class Unexplained",
            "exits 1 with no 'Exit 1:' paragraph",
        ),
    ]


def test_ver88_an_unlisted_raise_and_a_stale_row_are_found(tmp_path: Path) -> None:
    found = raise_findings(tmp_path, SOURCES, listed=LISTED)
    assert [(f.path, f.line, f.where, f.what.split(",")[0]) for f in found.violations] == [
        (
            "raises.py",
            _line(RAISES, "    raise loose()"),
            "unannotated",
            "raises what loose returns",
        ),
        ("raises.py", _line(RAISES, '    raise ValueError("x")'), "unlisted", "raises ValueError"),
        ("raises.py", _line(RAISES, '        raise KeyError("y")'), "check_key", "raises KeyError"),
    ]
    assert found.stale == ("raises.py:gone: KeyError",)


def test_ver88_a_raise_naming_a_case_path_without_case_paths_is_found(tmp_path: Path) -> None:
    found = case_path_findings(
        ["transport.stabilisation", "physics.model", "inputs.profile.path"], tmp_path, SOURCES
    )
    assert [(f.path, f.line, f.where, f.what) for f in found] == [
        (
            "raises.py",
            _line(RAISES, '    raise InvalidValueError("transport.stabilisation'),
            "stated",
            "names the case path transport.stabilisation and passes no case_paths",
        ),
        (
            "raises.py",
            _line(RAISES, '    raise InvalidValueError("supply inputs.profile'),
            "blocked",
            "names the case path inputs.profile and passes no case_paths",
        ),
    ]


def test_ver88_every_class_of_the_package_is_on_the_base_alone_with_an_exit_code() -> None:
    found = class_findings(PACKAGE)
    assert not found, "\n".join(str(f) for f in found)


def test_ver88_every_raise_of_the_package_names_its_class_or_is_listed() -> None:
    found = raise_findings(PACKAGE)
    assert not found.violations, "\n".join(str(f) for f in found.violations)
    assert not found.stale
    assert all(reason.strip() for reason in BUILTIN_RAISES.values())


def test_ver88_every_raise_naming_a_case_path_passes_it() -> None:
    found = case_path_findings([field.path for field in case_fields()], PACKAGE)
    assert not found, "\n".join(str(f) for f in found)
