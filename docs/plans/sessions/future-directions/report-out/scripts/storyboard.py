"""The storyboard of the deck: ``deck.md`` at the commit that the parent session named as checked.

A slide's words come from here and from nowhere else. The builder adds the labels of the navigation
and of an axis alone.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass

from sources import STORYBOARD, show

ITEM = re.compile(r"\*\*(.+?)\.\*\*\s*(.*)", flags=re.DOTALL)
COUNT = re.compile(r"^\((\d+)\)\s*")


@dataclass(frozen=True)
class Entry:
    """One slide of the storyboard, its text as the entry gives it, each on one line."""

    name: str
    kind: str
    title: str
    words: tuple[str, ...]
    counts: tuple[int, int]
    """How many words the entry says that its words and its notes hold."""
    listed: tuple[str, ...]
    """The entries of a closing slide's list, which are not counted."""
    rulings: tuple[str, ...]
    """A ruling, and under it its reason where the entry gives one."""
    visual: str
    alternative: str
    notes: str
    registered: tuple[str, ...]
    """Each verdict as registered, which stands in the notes of a conclusion."""


def _line(text: str) -> str:
    return " ".join(text.split())


def _counted(text: str) -> tuple[int, str]:
    found = COUNT.match(text)
    return (int(found[1]), text[found.end() :]) if found else (0, text)


def _numbered(text: str) -> tuple[str, ...]:
    return tuple(_line(each) for each in re.split(r"^ *\d+\. ", text, flags=re.M)[1:])


def storyboard() -> dict[str, Entry]:
    """Return every entry by its slide's name, in the storyboard's order."""
    text = show(STORYBOARD, "deck.md").decode("utf-8")
    found = {}
    for block in re.split(r"^### ", text, flags=re.MULTILINE)[1:]:
        head, _, body = block.partition("\n")
        name, _, kind = head.partition(" · ")
        body = re.split(r"^## ", body, flags=re.MULTILINE)[0]
        found_here: dict[str, list[str]] = defaultdict(list)
        for item in re.split(r"^- ", body, flags=re.MULTILINE)[1:]:
            matched = ITEM.match(item)
            if matched:
                found_here[matched[1]].append(matched[2])
        fields = {name: each[0] for name, each in found_here.items()}
        said, words = _counted(fields["Words"])
        told, notes = _counted(fields.get("Notes", ""))
        notes, *registered = notes.split("\n  - ")
        found[name] = Entry(
            name=name,
            kind=kind.strip(),
            title=_line(fields["Title"]),
            words=_numbered(words),
            counts=(said, told),
            listed=_numbered(fields.get("List", "")),
            rulings=tuple(map(_line, found_here["Ruling"])),
            visual=_line(fields["Visual"]),
            alternative=_line(fields.get("Text alternative", "")),
            notes=_line(notes),
            registered=tuple(map(_line, registered)),
        )
    return found


def counted(text: str) -> int:
    """Return how many words a text holds, by the storyboard's rule."""
    return sum(bool(re.search(r"[^\W_]", each)) or "%" in each for each in text.split())


def quoted(entry: Entry) -> list[str]:
    """Return the labels that a slide's visual gives in quotation marks."""
    return re.findall(r'"([^"]+)"', entry.visual)
