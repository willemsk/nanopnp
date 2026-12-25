"""Read the writer's ``deck.md``: one entry for each slide, by its heading and its named fields.

The head of ``deck.md`` describes the form. A field opens with its name in bold. The fields *Visual*
and *Equation* hold a nested list.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from itertools import pairwise

KINDS = ("opening", "problem", "idea", "result", "conclusion", "closing")
FIELD = re.compile(r"^- \*\*(.+?)\.\*\*[ \t]*", flags=re.MULTILINE)
ITEM = re.compile(r"^  - \*(.+?)\.\*[ \t]*", flags=re.MULTILINE)
QUOTED = re.compile(r'"([^"]+)"')
TERM = re.compile(r'^  - \$(.+?)\$ → "([^"]+)"', flags=re.MULTILINE | re.DOTALL)


@dataclass(frozen=True)
class Equation:
    """The key equation of a spike: its number, its formula and each term with its label."""

    number: str
    formula: str
    terms: list[tuple[str, str]]


@dataclass
class Entry:
    """One slide as the writer gives it. Every text is Markdown."""

    name: str
    kind: str
    part: str
    fields: dict[str, str] = field(default_factory=dict)

    def __getitem__(self, name: str) -> str:
        """Return a field's text, empty where the entry has none."""
        return self.fields.get(name, "")

    @property
    def visual(self) -> dict[str, str]:
        """Return the entries of the nested list under *Visual*, each on one line."""
        return {k: " ".join(v.split()) for k, v in named(ITEM, "  " + self["Visual"]).items()}

    @property
    def corner(self) -> str:
        """Return the small line in the corner of the visual."""
        found = QUOTED.search(self.visual.get("Corner", ""))
        return found[1] if found else ""

    def drawn(self, name: str) -> list[str]:
        """Return the words in quotation marks under an entry of *Visual*, which are drawn."""
        return QUOTED.findall(self.visual.get(name, ""))

    @property
    def equation(self) -> Equation | None:
        """Return the slide's equation, or nothing where it has none."""
        given = self["Equation"]
        if not given:
            return None
        head = re.match(r"\((\w+\.\d+)\)\s*\$\$(.+?)\$\$", given, flags=re.DOTALL)
        if not head:
            raise SystemExit(f"{self.name}: no number and formula in the equation")
        terms = [
            (a, " ".join(b.split())) for a, b in TERM.findall("  " + given[head.end() :].strip())
        ]
        return Equation(head[1], head[2].strip(), terms)


def named(pattern: re.Pattern[str], text: str) -> dict[str, str]:
    """Return the entries of a list whose names the pattern finds."""
    starts = [*pattern.finditer(text)]
    ends = [*(each.start() for each in starts), len(text)]
    pairs = zip(starts, pairwise(ends), strict=True)
    return {each[1]: text[each.end() : end].strip() for each, (_, end) in pairs}


def paragraphs(text: str) -> list[str]:
    """Return a field's paragraphs, each on one line."""
    return [" ".join(each.split()) for each in re.split(r"\n\s*\n", text) if each.strip()]


def read(text: str) -> list[Entry]:
    """Return every slide of ``deck.md`` in its order."""
    part, found = "", []
    for block in re.split(r"^(?=#{2,3} )", text, flags=re.MULTILINE):
        head, _, body = block.partition("\n")
        if head.startswith("## "):
            part = head[3:].strip()
        slide = re.fullmatch(r"### (\S+) · (\w+)\s*", head)
        if not slide:
            continue
        entry = Entry(slide[1], slide[2], part, named(FIELD, body))
        if entry.kind not in KINDS:
            raise SystemExit(f"{entry.name}: {entry.kind} is no kind of slide")
        found.append(entry)
    return found
