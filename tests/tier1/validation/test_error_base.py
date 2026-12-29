"""VER-88: every error descends from the base, resolves its exit code, and is raised by name."""

from __future__ import annotations

from pathlib import Path

from nanopnp.io.case_paths import case_fields
from nanopnp_dev.errors import (
    BUILTIN_RAISES,
    STYLE_EXEMPT,
    case_path_findings,
    class_findings,
    raise_findings,
    text_findings,
)
from tests import REPOSITORY

ROOT = REPOSITORY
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


EXIT_MEANINGS = {
    0: "The command succeeded.",
    3: "the case was refused.",
}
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
from nanopnp.raises import circular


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


def looped():
    raise circular()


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

TEXTS = """\
from __future__ import annotations

import logging
import warnings

from nanopnp.core.errors import InvalidValueError

logger = logging.getLogger(__name__)


class GateError(InvalidValueError):
    def __init__(self, measured: float) -> None:
        super().__init__(f"the gate measured {measured}.")


def long():
    raise InvalidValueError(
        "One two three four five six seven eight nine ten eleven twelve thirteen fourteen "
        "fifteen sixteen seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three "
        "twenty-four twenty-five twenty-six."
    )


def chained():
    raise InvalidValueError("The value is wrong; set it again.")


def hedged():
    raise InvalidValueError("The value Should be positive.")


def lower():
    raise InvalidValueError("the value is wrong.")


def open_ended():
    raise InvalidValueError("The value is wrong")


def cited():
    raise InvalidValueError("The PHY-18 rule needs a positive value.")


def sectioned():
    raise InvalidValueError("The value (section 4) is wrong.")


def decided():
    raise InvalidValueError("The mesh is refused (WP28 D5).")


def found_mod():
    raise InvalidValueError("The split is MOD-13's.")


def logged(value):
    logger.warning("the clamp held at %s.", value)


def warned():
    warnings.warn("Use the new name")


def bracketed(name, value):
    raise InvalidValueError(f"The radius is {value} nm at {name}. It is not positive (PHY-18).")


def passes(name, value):
    raise InvalidValueError(
        f"The radius is {value} nm at {name}. It must be positive: radius > 0. "
        "Set it in the case file."
    )


def framed(name, value):
    raise InvalidValueError(f"{name}: the radius is {value}")


def unread(name):
    raise InvalidValueError("the radius; " + name)


def listed_break():
    raise InvalidValueError("The value is wrong; set it again.")


def not_cli():
    return dict(help="a fragment")


class FragmentGateError(InvalidValueError):
    def __init__(self, *, criterion: str, measured: str, where: str) -> None:
        super().__init__(f"The gate fails on the {criterion}: {measured}, {where}.")


def fragment_chained():
    raise FragmentGateError(criterion="gap", measured="3 nm; too wide", where="at the wall")


def fragment_hedged():
    raise FragmentGateError(criterion="gap", measured="3 nm", where="where it would pinch")


def fragment_cited(failures):
    failures.append(FragmentGateError(criterion="NUM-02 gap", measured="3 nm", where="here"))


def fragment_passes(value):
    raise FragmentGateError(
        criterion="gap",
        measured=f"{value} nm, one two three four five six seven eight nine ten eleven twelve "
        "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twenty-one",
        where="at the wall",
    )
"""

COMMANDS = """\
from __future__ import annotations


def _refuse(args, message):
    args.parser.error(message)


def add(subparsers):
    parser = subparsers.add_parser("solve", description="solve a case.")
    parser.add_argument("--radius", help="The lumen radius, in nm")
    parser.add_argument("--depth", help="The depth, in nm. The default is %(default)s.")
    return parser


def run(args):
    if args.radius < 0:
        args.parser.error("The radius could be negative.")
    if args.depth < 0:
        _refuse(args, "The depth is negative; set a positive depth.")
"""

SHOWN = """\
from __future__ import annotations

from nanopnp.core.errors import InvalidValueError
from forms import Action, FormField, FormNote, ToolState


def refused():
    raise InvalidValueError("the workbench's own words.")


def cited():
    raise InvalidValueError("The workbench's words (NUM-18).")


def sentences(busy, held, value):
    return [
        FormField(id="a", help="the radius of the lumen."),
        FormField(id="b", held="Stop the run first" if busy else held),
        FormField(id="c", refusal="The radius is negative; set another."),
        FormField(id="d", aside="The value could be negative."),
        Action(id="e", confirm="Delete the model (REV-269)? It cannot be undone."),
        ToolState(tip="the outline is stale."),
        dict(empty="No run is recorded"),
        FormNote(id="f", lines=["The first line holds.", *held, "the second does not."]),
        FormNote(id="g", lines=[f"{each} is wrong" for each in held] + ["It is; so."]),
        dict(lines=["no note's lines"], hint="the table's"),
        FormField(id="h", help="viridis", held=f"{value}", refusal=value),
    ]


def names(value):
    return [
        FormField(id="a", label="Its radius"),
        FormField(id="b", label="What the map draws"),
        FormNote(id="c", title="Radius; depth"),
        FormNote(id="d", title="Runs that may fail" if value else "Their runs"),
        FormField(id="e", label="Steric cap (PHY-03)"),
        FormField(id="f", label="radius of the lumen", title="How"),
        FormField(id="g", label="Itself", title=f"{value} runs"),
    ]


HELD = "The mesh may be stale."
WORDS = {"mesh": "Its mesh", "runs": ("two runs", "How a run ends")}


def elsewhere(field, value):
    'A docstring may hold any word; it is no text.'
    said = f"The run {value} is over; start another."
    field("a", "What the map draws.", "lumen;depth")
    field("b", "The clause NUM-18 holds.")
    field("One two three two three two three two three two three two "
          "three two three two three two three two three two three two three two three.")
    raise InvalidValueError(f"The field is not {value!r}.") if said else InvalidValueError(HELD)
"""

SOURCES = {
    "core/errors.py": BASE,
    "classes.py": CLASSES,
    "raises.py": RAISES,
    "texts.py": TEXTS,
    "cli/commands.py": COMMANDS,
    "gui/view.py": SHOWN,
}

STYLE_LISTED = {
    "texts.py:listed_break: semicolon": "the oracle's row",
    "texts.py:gone: length": "names a break no longer in the source",
}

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
        # An import that names itself, as a package's of its own part does, ends the search.
        ("raises.py", _line(RAISES, "    raise circular()"), "looped", "raises circular"),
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


def test_ver88_each_message_that_breaks_a_counted_style_rule_is_found(tmp_path: Path) -> None:
    found = text_findings(tmp_path, SOURCES, exempt=STYLE_LISTED, listed=LISTED)
    texts = [
        (f.path, f.line, f.where, f.what.split(":")[0])
        for f in found.violations
        if f.path != "raises.py"
    ]
    assert texts == [
        ("cli/commands.py", _line(COMMANDS, "    parser = "), "add", "capital"),
        ("cli/commands.py", _line(COMMANDS, '    parser.add_argument("--radius"'), "add", "stop"),
        ("cli/commands.py", _line(COMMANDS, "        args.parser.error"), "run", "modal"),
        ("cli/commands.py", _line(COMMANDS, "        _refuse(args"), "run", "semicolon"),
        ("core/errors.py", _line(BASE, '    3: "the case'), "<module>", "capital"),
        *(
            ("gui/view.py", _line(SHOWN, text), where, rule)
            for text, where, rule in (
                ('    raise InvalidValueError("the', "refused", "capital"),
                ('    raise InvalidValueError("The', "cited", "code"),
                ('        FormField(id="a", help', "sentences", "capital"),
                ('        FormField(id="b", held', "sentences", "stop"),
                ('        FormField(id="c", refusal', "sentences", "semicolon"),
                ('        FormField(id="d", aside', "sentences", "modal"),
                ('        Action(id="e"', "sentences", "code"),
                ("        ToolState(", "sentences", "capital"),
                ('        dict(empty="No', "sentences", "stop"),
                ('        FormNote(id="f"', "sentences", "capital"),
                ('        FormNote(id="g"', "sentences", "stop"),
                ('        FormNote(id="g"', "sentences", "semicolon"),
                ('        FormField(id="a", label', "names", "possessive"),
                ('        FormField(id="b", label', "names", "clause"),
                ('        FormNote(id="c", title', "names", "semicolon"),
                ('        FormNote(id="d", title', "names", "modal"),
                ('        FormNote(id="d", title', "names", "possessive"),
                ('        FormField(id="e", label', "names", "code"),
                # No keyword names these: a constant, a table, a variable and three positions.
                ("HELD = ", "<module>", "modal"),
                ("WORDS = ", "<module>", "clause"),
                ("WORDS = ", "<module>", "possessive"),
                ("    said = ", "elsewhere", "semicolon"),
                ('    field("b"', "elsewhere", "code"),
                ('    field("One', "elsewhere", "length"),
                ("    raise InvalidValueError(f", "elsewhere", "repr"),
            )
        ),
        ("texts.py", _line(TEXTS, "        super().__init__"), "__init__", "capital"),
        ("texts.py", _line(TEXTS, '        "One two'), "long", "length"),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError("The value is wrong;'),
            "chained",
            "semicolon",
        ),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError("The value Should'),
            "hedged",
            "modal",
        ),
        ("texts.py", _line(TEXTS, '    raise InvalidValueError("the value'), "lower", "capital"),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError("The value is wrong")'),
            "open_ended",
            "stop",
        ),
        ("texts.py", _line(TEXTS, '    raise InvalidValueError("The PHY-18'), "cited", "code"),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError("The value (section'),
            "sectioned",
            "code",
        ),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError("The mesh is refused'),
            "decided",
            "code",
        ),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError("The split is MOD'),
            "found_mod",
            "code",
        ),
        ("texts.py", _line(TEXTS, "    logger.warning"), "logged", "capital"),
        ("texts.py", _line(TEXTS, "    warnings.warn"), "warned", "stop"),
        (
            "texts.py",
            _line(TEXTS, '    raise InvalidValueError(f"The radius is {value} nm at {name}. It is'),
            "bracketed",
            "code",
        ),
        (
            "texts.py",
            _line(TEXTS, '    raise FragmentGateError(criterion="gap", measured="3 nm;'),
            "fragment_chained",
            "semicolon",
        ),
        (
            "texts.py",
            _line(TEXTS, '    raise FragmentGateError(criterion="gap", measured="3 nm", where='),
            "fragment_hedged",
            "modal",
        ),
        (
            "texts.py",
            _line(TEXTS, "    failures.append(FragmentGateError"),
            "fragment_cited",
            "code",
        ),
    ]
    assert found.stale == ("texts.py:gone: length",)


def test_ver88_each_violation_in_a_development_tool_is_found_at_its_file(tmp_path: Path) -> None:
    root = tmp_path / "nanopnp"
    for path, text in {
        "nanopnp/core/errors.py": BASE,
        "nanopnp_dev/classes.py": CLASSES,
        "nanopnp_dev/raises.py": RAISES,
    }.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
    assert class_findings(root) == ()
    line = _line(CLASSES, "class Silent")
    assert f"src/nanopnp_dev/classes.py:{line}: class Silent: resolves no exit code (VER-88)" in {
        str(f) for f in class_findings(root, tools=True)
    }
    listed = {
        "nanopnp_dev/raises.py:listed: KeyError": "the oracle's row",
        "raises.py:listed: KeyError": "names no raise, for the file is a development tool",
    }
    found = raise_findings(root, listed=listed, tools=True)
    line = _line(RAISES, '    raise ValueError("x")')
    assert f"src/nanopnp_dev/raises.py:{line}: unlisted: raises ValueError" in {
        str(f).split(",")[0] for f in found.violations
    }
    assert found.stale == ("raises.py:listed: KeyError",)
    named = case_path_findings(["transport.stabilisation"], root, tools=True)
    assert [f.path for f in named] == ["nanopnp_dev/raises.py"]
    broken = text_findings(root, exempt={}, listed=listed, tools=True).violations
    assert "nanopnp_dev/raises.py" in {f.path for f in broken}


def test_ver88_every_class_of_the_package_is_on_the_base_alone_with_an_exit_code() -> None:
    found = class_findings(PACKAGE, tools=True)
    assert not found, "\n".join(str(f) for f in found)


def test_ver88_every_raise_of_the_package_names_its_class_or_is_listed() -> None:
    found = raise_findings(PACKAGE, tools=True)
    assert not found.violations, "\n".join(str(f) for f in found.violations)
    assert not found.stale
    assert all(reason.strip() for reason in BUILTIN_RAISES.values())


def test_ver88_every_raise_naming_a_case_path_passes_it() -> None:
    found = case_path_findings([field.path for field in case_fields()], PACKAGE, tools=True)
    assert not found, "\n".join(str(f) for f in found)


def test_ver88_every_message_of_the_package_holds_the_counted_rules() -> None:
    found = text_findings(PACKAGE, tools=True)
    assert not found.violations, "\n".join(str(f) for f in found.violations)
    assert not found.stale
    assert all(reason.strip() for reason in STYLE_EXEMPT.values())
