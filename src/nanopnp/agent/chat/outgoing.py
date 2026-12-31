"""What leaves the computer: texts and answers without folders, structure files and fields."""

from __future__ import annotations

import json
import logging
import re
import tempfile
import unicodedata
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import unquote

from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.paths import config_root, library_root, store_root

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project

__all__ = [
    "ANSWER_MOST",
    "FOLDER",
    "LEFT_OUT",
    "NUMBERS_MOST",
    "PROJECT",
    "SHORT",
    "Outgoing",
]

logger = logging.getLogger(__name__)

PROJECT = "the project folder"
"""What stands in the place of the project's own path."""

FOLDER = "a folder on this computer"
"""What stands in the place of the path of any other folder."""

SHORT = "…/"
"""What stands before a file's name in the place of its folder."""

LEFT_OUT = "left out: "
"""How a line begins that stands in the place of something left out."""

NUMBERS_MOST = 500
"""The most numbers that a list or a table holds and is still sent."""

ANSWER_MOST = 60_000
"""The most characters of an action's answer, as JSON, that are sent."""

# Of the files that nanopnp reads and writes. A last name with another ending may be a folder's.
_SUFFIXES = (
    *(".pdb", ".ent", ".cif", ".mmcif", ".pqr", ".dx", ".mrc", ".map", ".ccp4", ".gz"),
    *(".dcd", ".xtc", ".trr", ".nc", ".ncdf", ".msh", ".vol", ".vtu", ".xdmf", ".h5", ".npz"),
    *(".yaml", ".yml", ".json", ".jsonl", ".csv", ".tsv", ".txt", ".log", ".md", ".py", ".ipynb"),
    *(".svg", ".png", ".pdf", ".zip"),
)

_SUFFIX_MOST = 16

_SEP = r"[\\/]+"

# Words that no folder's name is likely to hold, which end a path that a sentence goes on after.
_SENTENCE = re.compile(
    r"[,;:.!?](?:\s|$)|\s\d+\.\d|\s(?:and|or|at|is|was|has|with|to|in|from|for|not|does|cannot)\s",
    re.IGNORECASE,
)

# The start of an absolute path: a drive's, a server's with slashes of either kind, a file address,
# the home folder's sign or a single slash. No address of the web begins so, nor a unit such as
# mol/L, nor about two thirds as ~2/3.
_ABSOLUTE = (
    r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]+"
    r"|(?<![\w\\])\\\\(?=[\w.-]+\\+[\w$])"
    r"|file:/+(?=\w)"
    r"|(?<![\w~/\\])~(?:[^\W\d][\w.-]*)?[\\/]+"
    r"|(?<![\w.…~)\]}:/\\<%°⁻])/{2,}(?=[\w.-]+/+[\w$])"
    r"|(?<![\w.…~)\]}/\\<%°⁻])/(?=[^\W\d]|\.\w|\d+[\w.-]*/)"
)

# A relative path that climbs, from its first part on.
_CLIMBING = r"(?<![\w.…\\/-])(?:[\w.-]+[\\/]+)*\.\.[\\/]+(?=[\w.])"

# As a study names a file of the project's inputs, and as a model does.
_INPUTS = re.compile(r"(?:\.\.[\\/]+){1,2}inputs(?:[\\/]+(?!\.\.(?:[\\/]|$))[^\\/]+)*[\\/]*")

_SEGMENT = re.compile(r"[^\s\\/\"<>|'`\u201c\u201d\u2018\u2019]+")

_SPACED = re.compile(r"[^\\/\"<>|\n]{1,120}?(?=[\\/])")

_QUOTED = re.compile(
    r"(?<!\w)'([^'\n]*)'|\"([^\"\n]*)\"|`([^`\n]*)`|\u201c([^\u201d\n]*)\u201d|\u2018([^\u2019\n]*)\u2019"
)

_ATOMS = re.compile(r"^[ \t>|]*(?:ATOM[ \t]|HETATM)", re.MULTILINE)

_ATOM_SITE = re.compile(r"^[ \t>|]*_atom_site\.", re.MULTILINE)

_NUMBER = re.compile(
    r"(?<![\w.])(?:[+\-\u2212]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[+-]?(?:nan|inf))(?!\w)",
    re.IGNORECASE,
)

_WORD = re.compile(r"\w")

_ATOMS_LEAST = 3


class Outgoing:
    """What takes a user's folders, structure files and long lists out of what is sent.

    Parameters
    ----------
    root
        The project's folder.
    folders
        Folders that a text may name, each of whose names stays on the computer, as do those of
        the folders above it. A path that none of them holds is still found by its form.
    """

    def __init__(self, root: Path, folders: Iterable[Path] = ()) -> None:
        roots = _spelled([root])
        named = _spelled(folders)
        listed = roots | named
        listed |= {names[:end] for names in listed for end in range(1, len(names))}
        # A drive alone names nobody, and `C:` in a text can be a chain's.
        listed = {names for names in listed if len(names) > 1 or not names[0].endswith(":")}
        self._listed = {_folded(names) for names in listed}
        self._roots = sorted({_folded(names) for names in roots}, key=len, reverse=True)
        self._names = {name for names in listed for name in _folded(names)}
        known = "|".join(
            _pattern(names) for names in sorted(listed, key=lambda each: (-len(each), each))
        )
        # A name goes on where a letter follows, and `/a/project2` is not `/a/project`.
        ends = r"(?=[\\/]|(?![\w-]|\.\w))"
        self._start = re.compile(
            rf"(?P<known>(?:file:)?(?:{known}){ends})|(?P<climbing>{_CLIMBING})"
            rf"|(?P<absolute>{_ABSOLUTE})",
            re.IGNORECASE,
        )

    @classmethod
    def of(cls, project: Project) -> Outgoing:
        """Return what cleans the texts of a project, with the folders of its linked inputs."""
        folders = [config_root(), library_root(), store_root(), Path(tempfile.gettempdir())]
        if (home := _home()) is not None:
            folders.append(home)
        try:
            folders += [file.parent for file in project.inputs.linked()]
        except (OSError, ValueError, NanopnpError) as error:
            logger.warning("The linked inputs of %s do not read: %s", project.root, error)
        return cls(project.root, folders)

    def value(self, payload: object) -> object:
        """Return an action's answer as it is sent, in JSON's own forms.

        A line that says so stands in the place of each part that is left out: of a structure
        file, of the smallest list or table with too many numbers, and of an answer that is too
        long as a whole.
        """
        cleaned, _ = self._cleaned(payload)
        length = len(json.dumps(cleaned, ensure_ascii=False))
        if length > ANSWER_MOST:
            return (
                f"{LEFT_OUT}an answer of {length:,} characters, which is over {ANSWER_MOST:,}. Ask "
                "for a part of it."
            )
        return cleaned

    def words(self, text: str) -> str:
        """Return a text as it is sent, such as a refusal's, with lines for what is left out."""
        if _structure(text):
            return _no_structure(len(text.splitlines()))
        for start, end, count in reversed(_runs(text)):
            if count > NUMBERS_MOST:
                text = f"{text[:start]}{_no_numbers(count)}{text[end:]}"
        return self._without_folders(text)

    def message(self, text: str) -> str:
        """Return the user's own words as they are sent.

        Raises
        ------
        InvalidValueError
            If they hold a structure file or too many numbers in a row. Nothing is sent then.
        """
        if _structure(text):
            raise InvalidValueError(
                "Your message contains lines of a structure file, which is never sent. Add the "
                "file to the project and refer to it by name.",
                rule=("FR-57",),
            )
        most = max((count for _, _, count in _runs(text)), default=0)
        if most > NUMBERS_MOST:
            raise InvalidValueError(
                f"Your message contains {most:,} numbers in a row, and at most {NUMBERS_MOST} can "
                "be sent. Include only those that matter, or put them in a file of the project "
                "and refer to it by name.",
                rule=("FR-57",),
            )
        return self._without_folders(text)

    def _cleaned(self, value: object) -> tuple[object, int]:
        # The value, and how many numbers are left in it.
        if isinstance(value, bool) or value is None:
            return value, 0
        if isinstance(value, (int, float)):
            return value, 1
        if isinstance(value, str):
            text = self._whole(value)
            runs = _runs(text)
            only = len(runs) == 1 and not _WORD.search(text[: runs[0][0]] + text[runs[0][1] :])
            return text, runs[0][2] if only else 0
        if isinstance(value, Mapping):
            held = [(self._whole(str(key)), self._cleaned(each)) for key, each in value.items()]
            count = sum(number for _, (_, number) in held)
            if count > NUMBERS_MOST:
                return _no_numbers(count), 0
            sent: dict[str, object] = {}
            for key, (each, _) in held:
                # Two folders are the same words, and neither's entry may go without a sign.
                name, number = key, 1
                while name in sent:
                    number += 1
                    name = f"{key} ({number})"
                sent[name] = each
            return sent, count
        if isinstance(value, (list, tuple)):
            # Its lines one by one; a text of many lines is looked at by itself.
            lines = [each for each in value if isinstance(each, str) and "\n" not in each]
            if _structure("\n".join(lines)):
                return _no_structure(len(value)), 0
            items = [self._cleaned(each) for each in value]
            count = sum(number for _, number in items)
            if count > NUMBERS_MOST:
                table = all(isinstance(each, (list, tuple, Mapping)) for each in value)
                return _no_numbers(count, len(value) if table else None), 0
            return [each for each, _ in items], count
        return self._whole(str(value)), 0

    def _whole(self, text: str) -> str:
        # A value that is a path, or that begins with one.
        end = self._leading(text)
        rest = self.words(text[end:]) if end < len(text) else ""
        return f"{self._shown(text[:end])}{rest}" if end else rest

    def _leading(self, text: str) -> int:
        # The end of the path that a value or a quoted text begins with, 0 where it begins with
        # none. The names of its folders may hold any word, so that a sentence goes on only after a
        # file's name or after the last separator.
        found = self._start.match(text)
        if found is None or "\n" in text:
            return 0
        place = found.end()
        if found["known"] is not None and text[place : place + 1] not in ("\\", "/"):
            return place
        last = max(text.rfind("/"), text.rfind("\\")) + 1
        for cut in _SENTENCE.finditer(text, place):
            before = text[max(place, cut.start() - _SUFFIX_MOST) : cut.start()]
            if cut.start() >= last or _a_file(before):
                return cut.start()
        return len(text)

    def _without_folders(self, text: str) -> str:
        text = _QUOTED.sub(self._unquoted, text)
        parts, place = [], 0
        while (found := self._start.search(text, place)) is not None:
            end = self._end(text, found)
            shown = self._shown(text[found.start() : end])
            parts += [text[place : found.start()], shown]
            place = end
        return "".join([*parts, text[place:]])

    def _unquoted(self, found: re.Match[str]) -> str:
        inside = next(group for group in found.groups() if group is not None)
        end = self._leading(inside)
        if not end:
            return found[0]
        # What goes on after the path is looked at with the rest of the text.
        return f"{found[0][0]}{self._shown(inside[:end])}{inside[end:]}{found[0][-1]}"

    def _end(self, text: str, found: re.Match[str]) -> int:
        # Where a path in a text ends: a name with spaces goes on to the next separator, unless a
        # sentence does, and the last name ends at a space.
        place = found.end()
        if found["known"] is not None:
            separators = re.compile(_SEP).match(text, place)
            if separators is None:
                return place
            place = separators.end()
        while True:
            segment = _SEGMENT.match(text, place)
            if segment is None:
                return place
            end = segment.end()
            if text[end : end + 1] not in ("\\", "/"):
                name = segment[0].rstrip(".,;:!?)]}")
                spaced = None if _a_file(name) else _SPACED.match(text, place)
                if spaced is None or _SENTENCE.search(spaced[0]) or spaced[0].endswith(" "):
                    return self._last(text, place, place + len(name))
                end = spaced.end()
            separators = re.compile(_SEP).match(text, end)
            assert separators is not None
            place = separators.end()

    def _last(self, text: str, place: int, end: int) -> int:
        # The end of a file's name with spaces in it, where one of the known endings closes it.
        if not _a_file(text[place:end]):
            for further in _SEGMENT.finditer(text, end, end + 120):
                stop = further.start() + len(further[0].rstrip(".,;:!?)]}"))
                if "\n" in text[place:stop] or _SENTENCE.search(text[place:stop]):
                    break
                if _a_file(text[place:stop]):
                    return stop
        return end

    def _shown(self, path: str) -> str:
        # What stands in the place of a path that is absolute or that climbs.
        names = _names(path)
        folded = _folded(names)
        if _INPUTS.fullmatch(path) and not self._outside(folded):
            return path
        for root in self._roots:
            below = names[len(root) :]
            if folded[: len(root)] == root and ".." not in below:
                return "/".join(below) or PROJECT
        # The name of a folder can end as a file's does.
        own = {folded[-1], *folded[-1].split()} if folded else set()
        if names and _a_file(names[-1]) and not own & self._names:
            return f"{SHORT}{names[-1]}"
        return FOLDER

    def _outside(self, names: tuple[str, ...]) -> bool:
        # Whether a path to `../../inputs`, which a model has for the project's own, is a study's to
        # a folder beside the project that holds a linked input.
        return names[:2] == ("..", "..") and any(
            (*root[:-1], *names[2:end]) in self._listed
            for root in self._roots
            for end in (len(names) - 1, len(names))
        )


def _home() -> Path | None:
    try:
        return Path.home()
    except RuntimeError:
        return None


def _names(path: str) -> tuple[str, ...]:
    # The names on a path, its drive among them and less its separators.
    if path.lower().startswith("file:"):
        path = unquote(path[len("file:") :])
    names = tuple(each for each in re.split(_SEP, path) if each)
    if names[:1] == ("~",) and (home := _home()) is not None:
        return (*_names(str(home)), *names[1:])
    return names


def _folded(names: Iterable[str]) -> tuple[str, ...]:
    return tuple(unicodedata.normalize("NFC", name).casefold() for name in names)


def _spelled(folders: Iterable[Path]) -> set[tuple[str, ...]]:
    # Each folder as given and as the disk has it, with its accents written in both ways. The disk's
    # own root has no name to keep.
    return {
        names
        for folder in folders
        for path in (folder, folder.resolve())
        for form in ("NFC", "NFD")
        if (names := _names(unicodedata.normalize(form, str(path))))
    }


def _pattern(names: tuple[str, ...]) -> str:
    # A folder just below the disk's root has a name that a word after a slash can have too.
    start = r"(?<![\w.…])" if len(names) == 1 else ""
    first = "" if names[0].endswith(":") else rf"(?<![\\/]){_SEP}"
    return f"{start}{first}{_SEP.join(re.escape(name) for name in names)}"


def _a_file(name: str) -> bool:
    return any(name.lower().endswith(suffix) and len(name) > len(suffix) for suffix in _SUFFIXES)


def _structure(text: str) -> bool:
    return _ATOM_SITE.search(text) is not None or len(_ATOMS.findall(text)) >= _ATOMS_LEAST


def _runs(text: str) -> list[tuple[int, int, int]]:
    # The start, the end and the count of each row of numbers with no word between them.
    runs: list[tuple[int, int, int]] = []
    for number in _NUMBER.finditer(text):
        if runs and _WORD.search(text, runs[-1][1], number.start()) is None:
            start, _, count = runs[-1]
            runs[-1] = (start, number.end(), count + 1)
        else:
            runs.append((number.start(), number.end(), 1))
    return runs


def _no_structure(lines: int) -> str:
    return f"{LEFT_OUT}{lines:,} lines of a structure file"


def _no_numbers(count: int, rows: int | None = None) -> str:
    among = "" if rows is None else f" in {rows:,} rows"
    return f"{LEFT_OUT}{count:,} numbers{among}"
