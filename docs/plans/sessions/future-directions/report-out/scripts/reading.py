"""Generate ``pages/report.html``, the report as a page to read, with its figures drawn live.

Run from the repository's root::

    uv run --frozen python <report-out>/scripts/reading.py

Every word comes from ``report.md`` and ``figures.md``, at the commits that ``sources.py`` names.
What is written here is the page's search tag and the names of its two navigation aids. The
front table's rows are set as records, because its seven columns of sentences fit no window.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import PurePosixPath

from markdown_it import MarkdownIt
from sources import REPORT_OUT
from texts import caption_name, entries, inline, report

TITLE = "nanopnp: the future-directions spikes, report"
SEARCH = (
    "The written report on nanopnp's future-directions spikes: the verdicts, the author's rulings "
    "and the open decisions, then a section for each spike with its question, results and limits. "
    "A long page to read and comment on, with contents at the side and figures that can be played."
)
BLOB = "https://github.com/willemsk/nanopnp/blob/0624cd1b645c831abe88357355345c706ff9217e"
"""Where a link to a file of the repository leads: the commit that this page was first made at."""

HERE = PurePosixPath("docs/plans/sessions/future-directions/report-out")
FRONT = "Item of the replan"
"""The first column of the front table."""

PAGE = """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="claude:search" content="{search}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="modules/figures.css">
<link rel="stylesheet" href="modules/report.css">
</head>
<body>
<nav aria-label="Contents">{contents}</nav>
<main>
{body}
</main>
<script type="module" src="modules/report.js"></script>
</body>
</html>
"""


def slug(title: str) -> str:
    """Return a heading's anchor; a spike's section takes the name that I0-1 links to."""
    spike = re.match(r"Spike (\w+)", title)
    if spike:
        return f"spike-{spike[1]}"
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def linked(made: str) -> str:
    """Point each link to a file of the repository at that file on GitHub."""

    def to(matched: re.Match[str]) -> str:
        parts: list[str] = []
        for part in (HERE / matched[1]).parts:
            if part == "..":
                parts.pop()
            else:
                parts.append(part)
        return f'href="{BLOB}/{"/".join(parts)}"'

    return re.sub(r'href="(?!https?:|#)([^"]+)"', to, made)


def drawn(quote: str) -> str:
    """Return a figure's place, with its caption and its text alternative, for a block quote."""
    words = " ".join(line.removeprefix(">").strip() for line in quote.splitlines())
    name = caption_name(words)
    size = re.search(
        r'viewBox="0 0 ([\d.]+) ([\d.]+)"', (REPORT_OUT / "figures" / f"{name}.svg").read_text()
    )
    if size is None:
        raise ValueError(f"The export of {name} has no size.")
    said = inline(entries()[name].fields["Text alternative"])
    return (
        f'<figure class="figure" id="{name}" data-figure="{name}" data-size="14">'
        '<div class="controls"></div>'
        f'<div class="frame" tabindex="0" role="region" aria-label="{name}">'
        f'<div class="drawing" style="aspect-ratio: {size[1]} / {size[2]}"></div></div>'
        f"<figcaption>{inline(words)}</figcaption>"
        '<details class="alternative"><summary>In words and numbers</summary>'
        f'<p>{said}</p><div class="rows"></div></details></figure>'
    )


def records(made: str) -> str:
    """Set the front table's rows as records: each cell under the name of its column."""
    names = re.findall(r"<th>(.*?)</th>", made)
    rows = []
    for row in re.findall(r"<tr>\s*(<td>.*?)</tr>", made, flags=re.DOTALL):
        cells = re.findall(r"<td>(.*?)</td>", row, flags=re.DOTALL)
        item, spike, *rest = cells
        spike = re.sub(r"\b(\d[a-c]?)\b", r'<a href="#spike-\1">\1</a>', spike)
        rest[-1] = re.sub(r"\b(\d+)\b", r'<a href="#decision-\1">\1</a>', rest[-1])
        fields = "".join(
            f'<div class="cell-{i}"><dt>{name}</dt><dd>{cell}</dd></div>'
            for i, (name, cell) in enumerate(zip(names[2:], rest, strict=True))
        )
        rows.append(
            f'<article class="record"><h4>{item} <span>{names[1]} {spike}</span></h4>'
            f"<dl>{fields}</dl></article>"
        )
    return f'<div class="records">{"".join(rows)}</div>'


def main() -> None:
    """Write the page."""
    markdown = MarkdownIt("commonmark", {"html": True}).enable("table")
    source = re.sub(
        r"^>.*(?:\n>.*)*",
        lambda quote: drawn(quote[0]),
        report(),
        flags=re.MULTILINE,
    )
    body = markdown.render(source)
    links: list[str] = []

    def headed(matched: re.Match[str]) -> str:
        level, title = matched[1], matched[2]
        anchor = slug(html.unescape(title))
        name, _, rest = title.partition(" — ")
        if level != "1":
            more = f"<span>{rest}</span>" if rest else ""
            links.append(f'<a class="to-{level}" href="#{anchor}">{name}{more}</a>')
        # A heading does not break inside a hyphenated word.
        kept = re.sub(r"\w+(?:-\w+)+", r'<span class="whole">\g<0></span>', title)
        return f'<h{level} id="{anchor}">{kept}</h{level}>'

    body = re.sub(r"<h([1-3])>(.*?)</h\1>", headed, body)
    front, rest = body.split('<h3 id="decisions-open">')
    decisions, after = rest.split("</ol>", 1)
    for number in range(1, decisions.count("<li>") + 1):
        decisions = decisions.replace("<li>", f'<li id="decision-{number}">', 1)
    body = f'{front}<h3 id="decisions-open">{decisions}</ol>{after}'
    body = re.sub(
        r"<table>.*?</table>",
        lambda table: (
            records(table[0])
            if FRONT in table[0]
            else f'<div class="wide" tabindex="0">{table[0]}</div>'
        ),
        body,
        flags=re.DOTALL,
    )
    body = re.sub(r"<p>(<strong>Verdict)", r'<p class="verdict">\1', body)
    body = re.sub(r"<p>(<strong>Status)", r'<p class="status">\1', body)
    made = PAGE.format(
        title=html.escape(TITLE),
        search=html.escape(SEARCH),
        contents="".join(links),
        body=linked(body),
    )
    (REPORT_OUT / "pages" / "report.html").write_text(made, encoding="utf-8")
    sys.stdout.write(f"report.html: {len(made)} characters, {made.count('data-figure=')} figures\n")


if __name__ == "__main__":
    main()
