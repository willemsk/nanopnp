"""Build ``page/index.html`` from the writer's ``deck.md``.

Run as ``uv run --frozen python build.py [--ref <commit> | --file <path>]``. Without either it
reads ``slides/deck.md`` of the working tree. Every word of a slide is the writer's. The figures'
modules hold the labels of the pictures, and ``check.py`` compares them with the writer's.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path

from deck import Entry, paragraphs, read
from markdown_it import MarkdownIt
from visuals import CUTS, VISUALS

SCRIPTS = Path(__file__).resolve().parent
SLIDES = SCRIPTS.parent
PAGE = SLIDES / "page"
FOLDER = "docs/plans/sessions/future-directions/report-out/slides"
MARKDOWN = MarkdownIt("commonmark", {"html": False})

TITLE = "nanopnp: what the spikes taught us"
SEARCH = (
    "Slides on eight short studies that tested the plans for nanopnp, a program that computes the "
    "ion current, the water flow and the forces in a nanopore. For each study they show the "
    "problem, the idea, the results and a conclusion, with figures, animations and speaker notes. "
    "Page with the arrow keys or the buttons."
)
"""The page's name and the sentences by which the host finds it."""

STATEMENTS = ("We found", "May be planned", "Main reservation")
RECORDS = ("As registered", "In the words of the overview")
UNIT = re.compile(r"(?<=\d) (?=(?:%|[munpkG]?[mVMASJN]|kT|RT|e|C/m²|mol/kg|GPU)\b|%)")


class Mathematics:
    """The formulas of the whole deck, which are set in one run of KaTeX."""

    def __init__(self) -> None:
        """Start without a formula."""
        self.given: list[dict[str, object]] = []

    def keep(self, tex: str, *, display: bool = False) -> str:
        """Take a formula and return the token that stands for it."""
        self.given.append({"tex": tex, "display": display})
        return f"MATH{len(self.given) - 1}X"

    def put(self, page: str) -> str:
        """Return the page with every token replaced by its set formula."""
        done = subprocess.run(
            ["node", str(SCRIPTS / "equations.cjs")],
            input=json.dumps(self.given).encode(),
            capture_output=True,
            check=True,
        )
        made = json.loads(done.stdout)
        for given, found in zip(self.given, made, strict=True):
            if "error" in found:
                raise SystemExit(f"{given['tex']}\n{found['error']}")
        return re.sub(r"MATH(\d+)X", lambda found: made[int(found[1])]["html"], page)


def inline(text: str, maths: Mathematics) -> str:
    """Return a line of Markdown as HTML, with each number kept on the line of its unit."""
    text = re.sub(r"\$([^$]+)\$", lambda found: maths.keep(found[1]), text)
    return UNIT.sub("\N{NO-BREAK SPACE}", MARKDOWN.renderInline(text))


def prose(text: str, maths: Mathematics) -> str:
    """Return a field's paragraphs as HTML."""
    return "".join(f"<p>{inline(each, maths)}</p>" for each in paragraphs(text))


def plain(tex: str) -> str:
    """Return a formula without the sizes of its brackets and without spaces."""
    return re.sub(r"\\(?:left|right|[bB]ig[lr]?)(?![a-z])|\s", "", tex)


def equation(entry: Entry, maths: Mathematics) -> str:
    """Return the slide's equation, each term over its label."""
    given = entry.equation
    if given is None:
        return ""
    cuts = [(each, None) if isinstance(each, str) else each for each in CUTS[given.number]]
    if plain("".join(tex for tex, _ in cuts)) != plain(given.formula):
        raise SystemExit(f"{entry.name}: visuals.CUTS no longer holds the formula {given.formula}")
    made = ""
    for tex, k in cuts:
        label = "\N{MIDDLE DOT}" if k is None else inline(given.terms[k][1], maths)
        bare = ' bare" aria-hidden="true' if k is None else ""
        made += (
            f'<div class="piece"><div class="tex">{maths.keep(tex, display=True)}</div>'
            f'<div class="label{bare}">{label}</div></div>'
        )
    rest = [each for k, each in enumerate(given.terms) if k not in {k for _, k in cuts}]
    below = "".join(f"<span>{maths.keep(tex)} {inline(said, maths)}</span>" for tex, said in rest)
    head = entry.drawn("Labels")[-1:] if entry.name == "2-02" else []
    return (
        '<div class="equation">'
        + "".join(f'<div class="over">{inline(each, maths)}</div>' for each in head)
        + f'<div class="pieces">{made}</div>'
        + (f'<div class="below">{below}</div>' if below else "")
        + f'<div class="source">Eq. ({given.number}) of the report</div></div>'
    )


def picture(entry: Entry) -> str:
    """Return the place that the slide's module draws in."""
    if entry.name not in VISUALS:
        return ""
    name, _ = VISUALS[entry.name]
    return (
        f'<figure class="figure" data-figure="{name}" aria-describedby="told-{entry.name}">'
        '<div class="controls"></div><div class="drawing"></div></figure>'
    )


def table(entry: Entry, maths: Mathematics) -> str:
    """Return a closing slide's table. A first cell that repeats the one above it spans both."""
    rows = [
        [each.strip() for each in line.strip().strip("|").split("|")]
        for line in entry["Table"].splitlines()
        if line.strip() and not re.fullmatch(r"[\s|:-]+", line)
    ]
    if not rows:
        return ""
    head = "".join(f'<th scope="col">{inline(each, maths)}</th>' for each in rows[0])
    body, above = "", ""
    for i, row in enumerate(rows[1:], start=1):
        same = next((k for k, each in enumerate(rows[i:]) if each[0] != row[0]), len(rows) - i)
        cells = "".join(f"<td>{inline(each, maths)}</td>" for each in row[1:])
        if row[0] != above:
            span = f' rowspan="{same}"' if same > 1 else ""
            cells = f'<th scope="row"{span}>{inline(row[0], maths)}</th>{cells}'
            body += "</tbody><tbody>" if body else ""
        above = row[0]
        body += f"<tr>{cells}</tr>"
    wide = ' class="wide"' if len(rows[0]) == 2 else ""
    return f"<table{wide}><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def notes(entry: Entry, maths: Mathematics) -> str:
    """Return the presenter's notes and the record that follows them."""
    made = ""
    for each in paragraphs(entry["Notes"]):
        source = each.startswith(("Report:", "*Report"))
        made += f"<p{' class="source"' if source else ''}>{inline(each, maths)}</p>"
    for name in RECORDS:
        if entry[name]:
            made += f'<div class="record"><b>{name}</b>{prose(entry[name], maths)}</div>'
    return made


def slide(entry: Entry, i: int, count: int, chapter: str, maths: Mathematics) -> str:
    """Return one slide."""
    if entry.kind == "conclusion":
        shape = "conclusion"
    elif entry["Table"]:
        shape = "listed"
    else:
        shape = VISUALS.get(entry.name, ("", "above"))[1]
    words = f'<div class="words">{prose(entry["Text"], maths)}</div>' if entry["Text"] else ""
    if entry.kind == "conclusion":
        made = "".join(
            f'<section class="statement"><h3>{name}</h3>{prose(entry[name], maths)}</section>'
            for name in STATEMENTS
        )
        words = f'<div class="words">{made}</div>'
    shown = equation(entry, maths) + picture(entry)
    shown = f'<div class="visual">{shown}</div>' if shown else ""
    body = words + shown + table(entry, maths)
    level = "h1" if i == 1 else "h2"
    told = html.escape(entry.part) if entry.part.startswith("Spike") else ""
    corner = f"<span>{told}</span><span>{inline(entry.corner, maths)}</span>"
    corner = f'<div class="foot">{corner}</div>' if told or entry.corner else ""
    panels = ""
    for name, said, held in (
        ("notes", "Notes", notes(entry, maths)),
        ("alternative", "Text alternative", prose(entry["Text alternative"], maths)),
    ):
        if held:
            told = f' id="told-{entry.name}"' if name == "alternative" else ""
            panels += (
                f'<div class="panel {name}"{told} tabindex="0" role="region" '
                f'aria-label="{said}" hidden>{held}</div>'
            )
    return (
        f'<section class="slide {shape}" id="slide-{entry.name}" data-chapter="{chapter}" '
        f'aria-label="Slide {i} of {count}"><div class="sheet">\n'
        f"<{level}>{inline(entry['Title'], maths)}</{level}>\n"
        f'<div class="body">{body}</div>{corner}\n{panels}</div></section>'
    )


def short(part: str, first: bool) -> str:
    """Return the name of a part for the bar."""
    found = re.match(r"Spikes? ([\w, ]+?)(?=:|$)", part)
    return found[1].replace(" and ", ", ") if found else "Start" if first else "End"


def page(entries: list[Entry]) -> str:
    """Return the whole page."""
    maths = Mathematics()
    parts = list(dict.fromkeys(each.part for each in entries))
    made = "\n".join(
        slide(each, i, len(entries), str(parts.index(each.part)), maths)
        for i, each in enumerate(entries, start=1)
    )
    ways = ""
    for k, part in enumerate(parts):
        first = next(each.name for each in entries if each.part == part)
        ways += (
            f'<li><a href="#slide-{first}" data-chapter="{k}" title="{html.escape(part)}">'
            f"{html.escape(short(part, k == 0))}</a></li>"
        )
    return maths.put(f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{TITLE}</title>
<meta name="claude:search" content="{html.escape(SEARCH)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<link rel="stylesheet" href="modules/slides.css">
</head>
<body>
<main id="deck" tabindex="-1">
{made}
</main>
<nav class="bar" aria-label="Slides">
<ul class="parts">{ways}</ul>
<button type="button" data-opens="notes" aria-expanded="false">Notes</button>
<button type="button" data-opens="alternative" aria-expanded="false">Text alternative</button>
<button type="button" id="full">Full screen</button>
<button type="button" id="back" aria-label="Previous slide">&lsaquo;</button>
<output id="place"></output>
<button type="button" id="on" aria-label="Next slide">&rsaquo;</button>
</nav>
<script type="module" src="modules/deck.js"></script>
</body>
</html>
""")


def written(ref: str | None, file: Path | None) -> str:
    """Return the writer's text, of a commit or of a file, or else of the working tree."""
    if ref:
        name = f"{ref}:{FOLDER}/deck.md"
        held = subprocess.run(["git", "show", name], cwd=SLIDES, capture_output=True, check=True)
        return held.stdout.decode("utf-8")
    return (file or SLIDES / "deck.md").read_text(encoding="utf-8")


def main() -> None:
    """Build the page and say what it holds."""
    asked = argparse.ArgumentParser(description=__doc__)
    asked.add_argument("--ref")
    asked.add_argument("--file", type=Path)
    given = asked.parse_args()
    entries = read(written(given.ref, given.file))
    (PAGE / "index.html").write_text(page(entries), encoding="utf-8")
    sys.stdout.write(f"index.html: {len(entries)} slides\n")


if __name__ == "__main__":
    main()
