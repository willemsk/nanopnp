"""The two texts that every surface is generated from: ``report.md`` and ``figures.md``."""

from __future__ import annotations

import re
from dataclasses import dataclass

import markdown
from sources import FIGURES, REPORT, REPORT_OUT, show


@dataclass(frozen=True)
class Entry:
    """One figure's entry in ``figures.md``, its fields' Markdown on one line each."""

    name: str
    title: str
    fields: dict[str, str]

    @property
    def kind(self) -> str:
        """Return ``S`` for static, ``I`` for interactive or ``A`` for an animation."""
        return self.name[0]

    @property
    def section(self) -> str:
        """Return the spike the figure belongs to, or ``0`` for the front part."""
        return self.name[1:].split("-")[0]


def report() -> str:
    """Return the approved report."""
    return show(REPORT, "report.md").decode("utf-8")


def entries() -> dict[str, Entry]:
    """Return every entry of ``figures.md`` by its identifier, in the file's order."""
    text = show(FIGURES, "figures.md").decode("utf-8")
    found = {}
    for block in re.split(r"^### ", text, flags=re.MULTILINE)[1:]:
        head, _, body = block.partition("\n")
        name, _, title = head.partition(" — ")
        body = re.split(r"^## ", body, flags=re.MULTILINE)[0]
        fields = {}
        for item in re.split(r"^- ", body, flags=re.MULTILINE)[1:]:
            matched = re.match(r"\*\*(.+?)\.\*\*\s+(.*)", item, flags=re.DOTALL)
            if matched:
                fields[matched[1]] = " ".join(matched[2].split())
        found[name] = Entry(name, title, fields)
    return found


def inline(text: str) -> str:
    """Return a line of Markdown as HTML without its paragraph."""
    made = markdown.markdown(text, output_format="html")
    return unlinked(made.removeprefix("<p>").removesuffix("</p>"))


def unlinked(html: str) -> str:
    """Render a link to a file that the deck does not hold as its words alone."""
    return re.sub(r'<a href="(?!https?:|#)[^"]*"[^>]*>(.*?)</a>', r"\1", html, flags=re.DOTALL)


def built() -> list[str]:
    """Return the figures that have both a module and a table, in the order of ``figures.md``."""
    pages = REPORT_OUT / "pages"
    return [
        name
        for name in entries()
        if (pages / "modules" / f"{name}.js").exists()
        and (pages / "data" / f"{name}.json").exists()
    ]


def caption_name(quote: str) -> str:
    """Return the identifier that a block quote of the report starts with."""
    matched = re.match(r"\*\*([SIA]\w+-\d)\.\*\*", quote)
    if not matched:
        raise ValueError(f"A block quote names no figure: {quote[:60]!r}")
    return matched[1]
