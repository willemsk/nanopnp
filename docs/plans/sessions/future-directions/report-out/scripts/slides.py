"""The deck's frame: its slides in order, each with a title, its words, its visual and its notes.

The words are the storyboard's, which ``storyboard.py`` reads. Typed here are the labels of the
navigation, where each visual stands and its size, and the labels that a *Setting* gives a figure.
"""

from __future__ import annotations

import html
import re
from collections.abc import Sequence
from dataclasses import dataclass

from figure_html import figure, panel
from storyboard import Entry, storyboard
from texts import entries
from texts import inline as marked
from visuals import VISUALS, Visual

KINDS = {
    "opening": "The opening",
    "problem": "The problem",
    "solution": "The proposed solution",
    "result": "The results",
    "conclusion": "The conclusion",
    "closing": "The closing",
}
"""The kinds of slide of the storyboard's brief, as the navigation names them."""

GROUPS = {"C-03": (5, 1, 4, 1)}
"""How many entries of a slide's list stand under each sentence of its words."""

NUMBERED = {"C-03"}
"""The slides whose notes number the entries of their list, each of which takes a line."""

HYPHENATED = re.compile(r"(?<![\w-])(\w+(?:-\w+)+)(?![\w-])(?![^<]*>)")

RULING = "**Ruling.** "
"""The name that stands before a ruling, as the storyboard's entry has it."""


@dataclass(frozen=True)
class Slide:
    """One slide. ``words``, ``notes`` and ``title`` are the storyboard's Markdown."""

    name: str
    kind: str
    title: str
    words: tuple[str, ...] = ()
    rulings: Sequence[str] = ()
    listed: tuple[str, ...] = ()
    visual: str = ""
    notes: tuple[str, ...] = ()
    beside: bool = False
    """Whether the words stand beside the visual and not above it."""

    @property
    def part(self) -> str:
        """Return the part of the deck the slide stands in, for the navigation."""
        spike = self.name.rpartition("-")[0]
        said = KINDS[self.kind]
        return said if self.kind in ("opening", "closing") else f"Spike {spike}: {said.lower()}"


def placed() -> list[Slide]:
    """Return the slides that are built, in the storyboard's order."""
    return [_placed(each, VISUALS[name]) for name, each in storyboard().items() if name in VISUALS]


def _placed(entry: Entry, visual: Visual | None) -> Slide:
    shown = ""
    if visual:
        # A figure of figures.md that the deck does not simplify keeps the alternative it has there.
        said = entry.alternative or entries()[visual.module].fields["Text alternative"]
        given = {"labels": visual.labels, "state": visual.state}
        given = {key: value for key, value in given.items() if value}
        size = {"width": visual.width, "height": visual.height, "size": visual.size}
        shown = figure(visual.module, said, **size, **given)
    notes = tuple(filter(None, (entry.notes, *entry.registered)))
    if entry.name in NUMBERED:
        notes = tuple(re.sub(r" (?=\d+: )", " <br>", each) for each in notes)
    beside = visual is not None and visual.beside
    return Slide(
        name=entry.name,
        kind=entry.kind,
        title=entry.title,
        words=entry.words,
        rulings=ruled(entry),
        listed=entry.listed,
        visual=shown,
        notes=notes,
        beside=beside,
    )


def ruled(entry: Entry) -> list[str]:
    """Return an entry's ruling with its name before it, and the reason under it as it stands."""
    return [f"{'' if i else RULING}{each}" for i, each in enumerate(entry.rulings)]


def deck(title: str, search: str, slides: list[Slide]) -> str:
    """Return the deck's HTML."""
    made = "\n".join(_slide(each, i, len(slides)) for i, each in enumerate(slides, start=1))
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="{html.escape(search)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="modules/figures.css">
<link rel="stylesheet" href="modules/slides.css">
</head>
<body>
<main id="deck" tabindex="-1">
{made}
</main>
<nav class="bar" aria-label="Slides">
<output id="part"></output>
<button type="button" id="full">Full screen</button>
<button type="button" id="back">Previous slide</button>
<output id="place"></output>
<button type="button" id="on">Next slide</button>
</nav>
<script type="module" src="modules/deck.js"></script>
</body>
</html>
"""


def inline(text: str) -> str:
    """Return a line of the storyboard as HTML, with each number kept on the line of its unit."""
    return re.sub(r"(?<=\d) (?=%|nm\b|M\b)", "\N{NO-BREAK SPACE}", marked(text))


def whole(made: str) -> str:
    """Keep each hyphenated word of a slide's words on one line."""
    return HYPHENATED.sub(r'<span class="whole">\1</span>', made)


def entered(text: str) -> str:
    """Return a list's entry; a spike's number takes the style that its card on the map has."""
    made = re.sub(r"^Spike (\w+)", r"Spike <b>\1</b>", inline(text))
    return f"<li>{whole(made)}</li>"


def grouped(each: Slide, sizes: Sequence[int]) -> str:
    """Return a slide's words, each over its own group of the list, which keeps one count."""
    made, start = "", 1
    for words, size in zip(each.words, sizes, strict=True):
        group = "".join(map(entered, each.listed[start - 1 : start - 1 + size]))
        made += f'<p>{whole(inline(words))}</p><ol class="list" start="{start}">{group}</ol>'
        start += size
    return made


def _slide(each: Slide, i: int, count: int) -> str:
    level = "h1" if i == 1 else "h2"
    words = "".join(f"<p>{whole(inline(line))}</p>" for line in each.words)
    words += "".join(f'<p class="ruling">{whole(inline(line))}</p>' for line in each.rulings)
    if each.name in GROUPS:
        words = grouped(each, GROUPS[each.name])
    words = f'<div class="words">{words}</div>' if words else ""
    listed = ""
    if each.listed and each.name not in GROUPS:
        listed = f'<ul class="list">{"".join(map(entered, each.listed))}</ul>'
    visual = f'<div class="visual">{each.visual}</div>' if each.visual else ""
    notes = panel("notes", "Notes", *map(inline, each.notes)) if each.notes else ""
    shape = " beside" if each.beside else "" if each.visual else " alone"
    shape += " mapped" if listed and each.visual else " listed" if each.listed else ""
    return (
        f'<section class="slide {each.kind}{shape}" id="slide-{each.name}" '
        f'data-part="{html.escape(each.part)}" aria-label="Slide {i} of {count}">'
        f'<div class="sheet">\n<{level}>{inline(each.title)}</{level}>\n'
        f'<div class="body">{words}{visual}{listed}</div>\n{notes}</div></section>'
    )
