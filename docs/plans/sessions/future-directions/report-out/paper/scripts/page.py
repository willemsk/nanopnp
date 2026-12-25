"""Build ``page/index.html`` from the writer's ``report.md``.

Run as ``uv run --frozen python page.py [--ref <branch or commit>]``. Without ``--ref`` it reads
``paper/report.md`` of the working tree; with it, the file as that commit holds it. The equations
are set by the vendored KaTeX, through ``node``. Every mention of a figure, a table, an equation or
an appendix becomes a link, and the script names each one that has no target.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from markdown_it import MarkdownIt
from PIL import Image

SCRIPTS = Path(__file__).resolve().parent
PAPER = SCRIPTS.parent
PAGE = PAPER / "page"
FOLDER = "docs/plans/sessions/future-directions/report-out/paper"
GITHUB = "https://github.com/willemsk/nanopnp/blob"
ROTATABLE = {"4-b": "box-b1"}
"""The figures that a reader can also turn, with the table of their atoms."""

BROAD = (
    *("S1-1", "S1-2", "S2-2", "S2b-2", "S3-1", "S3-2", "S4-1", "S4-2", "S4-3"),
    *("S5a-1", "S5a-2", "S5b-1", "S5c-1", "A2-1", "A5b-1"),
)
"""The drawn figures whose labels need their full width: on a phone they scroll sideways."""

EQUATION = r"[0-9A-Z][0-9A-Za-z]*\.[0-9A-Za-z]+"
JOIN = r"(?:,\s+and\s+|,\s+|\s+and\s+|\s+to\s+)"

TEMPLATE = """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<link rel="stylesheet" href="modules/figures.css">
<link rel="stylesheet" href="modules/page.css">
<script type="module" src="modules/page.js"></script>
</head>
<body>
<a class="skip" href="#text">Skip to the text</a>
<nav aria-label="Contents"><details open>
<summary>Contents<span class="here"></span></summary>{contents}</details></nav>
<main id="text">
{body}
</main>
</body>
</html>
"""


@dataclass
class Build:
    """What the build finds on its way: the equations, the targets and the broken references."""

    equations: list[dict[str, object]] = field(default_factory=list)
    targets: set[str] = field(default_factory=set)
    missing: list[str] = field(default_factory=list)
    used: list[str] = field(default_factory=list)


def source(ref: str | None, file: Path | None) -> tuple[str, str]:
    """Return the report's text and the commit that its links to other files take."""
    if file is not None:
        return file.read_text(encoding="utf-8"), "main"
    if ref is None:
        done = subprocess.run(
            ["git", "log", "-1", "--format=%H", "--", "report.md"],
            cwd=PAPER,
            capture_output=True,
            text=True,
            check=True,
        )
        return (PAPER / "report.md").read_text(encoding="utf-8"), done.stdout.strip() or "main"
    commit = subprocess.run(
        ["git", "rev-parse", ref], cwd=PAPER, capture_output=True, text=True, check=True
    ).stdout.strip()
    held = subprocess.run(
        ["git", "show", f"{commit}:{FOLDER}/report.md"], cwd=PAPER, capture_output=True, check=True
    )
    return held.stdout.decode("utf-8"), commit


def lift_equations(text: str, build: Build) -> str:
    """Take every equation out of the Markdown and leave a token in its place."""
    kept: list[str] = []

    def keep(found: re.Match[str]) -> str:
        kept.append(found[0])
        return f"KEPTCODE{len(kept) - 1}X"

    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"```.*?```|`[^`\n]+`", keep, text, flags=re.DOTALL)

    def display(found: re.Match[str]) -> str:
        tex, number = found[1], None
        tag = re.search(r"\\tag\{([^}]*)\}", tex)
        if tag:
            number, tex = tag[1], tex.replace(tag[0], "")
            build.targets.add(f"eq-{number}")
        build.equations.append({"tex": tex.strip(), "display": True, "number": number})
        return f"\n\nMATHBLOCK{len(build.equations) - 1}X\n\n"

    def inline(found: re.Match[str]) -> str:
        build.equations.append({"tex": found[1], "display": False, "number": None})
        return f"MATHSPAN{len(build.equations) - 1}X"

    text = re.sub(r"\$\$(.+?)\$\$", display, text, flags=re.DOTALL)
    text = re.sub(r"(?<![\\$])\$(?!\s)((?:[^$\n]|\n(?!\s*\n))+?)(?<!\s)\$(?!\d)", inline, text)
    return re.sub(r"KEPTCODE(\d+)X", lambda found: kept[int(found[1])], text)


def set_equations(body: str, build: Build) -> str:
    """Put the set equations in the place of their tokens."""
    done = subprocess.run(
        ["node", str(SCRIPTS / "equations.cjs")],
        input=json.dumps(build.equations).encode(),
        capture_output=True,
        check=True,
    )
    made = json.loads(done.stdout)
    for given, found in zip(build.equations, made, strict=True):
        if "error" in found:
            raise SystemExit(f"{given['tex']}\n{found['error']}")

    def block(found: re.Match[str]) -> str:
        i = int(found[1])
        number = build.equations[i]["number"]
        name = f' id="eq-{number}"' if number else ""
        label = f'<span class="number">({number})</span>' if number else ""
        return (
            f'<div class="equation"{name}><div class="set" tabindex="0">{made[i]["html"]}</div>'
            f"{label}</div>"
        )

    body = re.sub(r"<p>MATHBLOCK(\d+)X</p>", block, body)
    # A formula and the mark after it stay on one line.
    body = re.sub(
        r"MATHSPAN(\d+)X([,.;:)\u2019]*)",
        lambda f: f'<span class="math">{made[int(f[1])]["html"]}{f[2]}</span>',
        body,
    )
    left = re.search(r"MATH(?:SPAN|BLOCK)\d+X", body)
    if left:
        raise SystemExit(f"{left[0]} was not set.")
    return body


def anchor(title: str, chapter: str) -> str:
    """Return a heading's anchor; an appendix's take the names by which the text calls them."""
    plain = html.unescape(re.sub(r"<[^>]+>", "", title))
    appendix = re.match(r"Appendix ([A-Z])", plain)
    if appendix:
        return f"appendix-{appendix[1]}"
    part = re.match(r"([A-Z]\.\d[a-z]?)\b", plain)
    if part and chapter.startswith("appendix-"):
        return f"appendix-{part[1]}"
    slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
    spike = re.match(r"Spikes? (\d[a-c]?)", plain)
    if spike and chapter.startswith("appendix-"):
        return f"{chapter}.{spike[1]}"
    if spike:
        return f"spike-{spike[1]}"
    return slug if not chapter else f"{chapter}-{slug}"


def headings(body: str, build: Build) -> tuple[str, str]:
    """Give each heading its anchor, and return the body and the contents."""
    entries: list[tuple[str, str, list[tuple[str, str]]]] = []
    chapter = ""

    def headed(found: re.Match[str]) -> str:
        nonlocal chapter
        level, title = found[1], found[2]
        if level == "1":
            return found[0]
        name = anchor(title, "" if level == "2" else chapter)
        while name in build.targets:
            name += "-more"
        build.targets.add(name)
        if level == "2":
            chapter = name
            entries.append((name, title, []))
        elif level == "3" and entries:
            entries[-1][2].append((name, title))
        return f'<h{level} id="{name}">{title}</h{level}>'

    body = re.sub(r"<h([1-4])>(.*?)</h\1>", headed, body, flags=re.DOTALL)
    parts = []
    for name, title, below in entries:
        inner = "".join(f'<li><a href="#{n}">{t}</a></li>' for n, t in below)
        plain = html.escape(re.sub(r"<[^>]+>", "", title), quote=True)
        more = f'<button type="button" class="more" aria-label="Sections of {plain}"></button>'
        inner = f"{more}<ul>{inner}</ul>" if inner else ""
        parts.append(f'<li><a href="#{name}">{title}</a>{inner}</li>')
    return body, f"<ul>{''.join(parts)}</ul>"


APPENDICES = {
    "A": "verdicts and codes",
    "B": "algebra",
    "C": "parameters",
    "D": "independent check",
}


def shortcuts(body: str, build: Build) -> str:
    """Put the ways to a chapter's sections and appendix parts under its heading, and back."""

    def row(label: str, links: list[tuple[str, str]]) -> str:
        made = "".join(f'<li><a href="#{name}">{words}</a></li>' for name, words in links)
        return f"<div><span>{label}</span><ul>{made}</ul></div>" if links else ""

    titles = dict(re.findall(r'<h2 id="spike-(\w+)">(.*?)</h2>', body))

    def parts(spike: str) -> list[tuple[str, str]]:
        found = [(f"appendix-{letter}.{spike}", words) for letter, words in APPENDICES.items()]
        if spike == "2":
            found.append(("appendix-D.2b", "independent check of 2b"))
        return [(name, words) for name, words in found if name in build.targets]

    def under_chapter(found: re.Match[str]) -> str:
        spike = found[1]
        sections = re.findall(rf'<h3 id="(spike-{spike}-[^"]+)">(.*?)</h3>', body)
        rows = row("In this chapter", sections) + row("In the appendices", parts(spike))
        return (
            f'{found[0]}<div class="ways" role="navigation" aria-label="This chapter">{rows}</div>'
        )

    def under_part(found: re.Match[str]) -> str:
        spike = "2" if found[2] == "2b" else found[2]
        if f"spike-{spike}" not in build.targets:
            return found[0]
        others = [each for each in parts(spike) if each[0] != f"appendix-{found[1]}.{found[2]}"]
        rows = row("Belongs to", [(f"spike-{spike}", titles[spike])]) + row("See also", others)
        return f'{found[0]}<div class="ways" role="navigation" aria-label="This part">{rows}</div>'

    made = re.sub(r'<h2 id="spike-(\w+)">.*?</h2>', under_chapter, body)
    return re.sub(r'<h3 id="appendix-([A-E])\.(\w+)">.*?</h3>', under_part, made)


def height(picture: Path) -> int:
    """Return a picture's height at the page's figure width, so that its place is kept."""
    if picture.suffix == ".svg":
        head = picture.read_text(encoding="utf-8")[:4000]
        box = re.search(r'viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ([\d.]+)"', head)
        if box is None:
            raise SystemExit(f"{picture.name} states no size.")
        wide, tall = float(box[1]), float(box[2])
    else:
        with Image.open(picture) as held:
            wide, tall = held.size
    return round(960 * tall / wide)


def figures(body: str, build: Build) -> str:
    """Set each image with the caption after it, and each table with the caption beside it."""

    def figure(found: re.Match[str]) -> str:
        path, alternative, name, caption = found[1], found[2], found[3], found[4]
        held = PAPER / "figures" / Path(path).name
        if held.stem != name:
            build.missing.append(f"the image {path} stands over the caption of Figure {name}")
        if not held.exists():
            others = list((PAPER / "figures").glob(f"{name}.*"))
            if not others:
                build.missing.append(f"the file of Figure {name}")
                return found[0]
            held = others[0]
        build.targets.add(f"fig-{name}")
        build.used.append(held.name)
        module = (PAGE / "modules" / f"{name}.js").exists()
        drawn = f' data-figure="{name}" data-size="14"' if module else ""
        kind = "figure broad" if name in BROAD else "figure"
        turned = f' data-atoms="{ROTATABLE[name]}"' if name in ROTATABLE else ""
        picture = (
            f'<img src="figures/{held.name}" alt="{alternative}" loading="lazy" '
            f'width="960" height="{height(held)}">'
        )
        rows = '<div class="rows"></div>' if module else ""
        # The drawn figures are no images, so their text alternative stands beside their numbers.
        words = (
            '<details class="alternative"><summary>The figure in words and numbers</summary>'
            f"<p>{alternative}</p>{rows}</details>"
            if module
            else ""
        )
        return (
            f'<figure class="{kind}" id="fig-{name}"{drawn}{turned}><div class="controls"></div>'
            f'<div class="frame" tabindex="0" role="region" aria-label="Figure {name}">'
            f'<div class="drawing">{picture}</div></div>'
            f"<figcaption><strong>Figure {name}.</strong>{caption}</figcaption>{words}</figure>"
        )

    body = re.sub(
        r'<p><img src="([^"]+)" alt="([^"]*)" ?/?></p>\s*'
        r"<p><strong>Figure ([^<]+?)\.</strong>(.*?)</p>",
        figure,
        body,
        flags=re.DOTALL,
    )

    def table(found: re.Match[str]) -> str:
        name = found[1]
        build.targets.add(f"table-{name}")
        return (
            f'<figure class="table" id="table-{name}"><figcaption><strong>Table {name}.</strong>'
            f'{found[2]}</figcaption><div class="wide" tabindex="0">{found[3]}</div></figure>'
        )

    body = re.sub(
        r"<p><strong>Table ([^<]+?)\.</strong>((?:(?!</p>).)*)</p>\s*(<table>.*?</table>)",
        table,
        body,
        flags=re.DOTALL,
    )
    return re.sub(
        r'(?<!tabindex="0">)<table>.*?</table>',
        lambda t: f'<div class="wide" tabindex="0">{t[0]}</div>',
        body,
        flags=re.DOTALL,
    )


def references(body: str, build: Build) -> str:
    """Turn each mention of a figure, a table, an equation or an appendix into a link."""
    known = {
        "fig": r"[A-Z]?\d?[a-c]?-(?:\d|[a-z])\b|G\d\b",
        "table": r"[A-Z]?\d?[0-9A-Za-z]*\.[0-9A-Za-z]+",
        "eq": rf"\({EQUATION}\)",
        "appendix": r"[A-E](?:\.\d[a-c]?)?\b",
        "spike": r"\d[a-c]?\b",
    }
    words = {
        "fig": "Figures?",
        "table": "Tables?",
        "eq": r"Eqs?\.|Equations?",
        "appendix": "Appendix|Appendices",
        "spike": "Spikes?",
    }

    chapter = ""

    def link(kind: str, name: str, shown: str) -> str:
        target = f"{kind}-{name.strip('()')}"
        if kind == "spike":
            # Both studies of the 1D model share a chapter, and no chapter links to itself.
            target = "spike-2" if name == "2b" else target
            if target == chapter:
                return shown
        if target not in build.targets:
            build.missing.append(shown.replace("&nbsp;", " "))
            return shown
        return f'<a href="#{target}">{shown}</a>'

    def linked(text: str) -> str:
        for kind, one in known.items():
            whole = re.compile(rf"\b({words[kind]})(\s+)((?:{one})(?:{JOIN}(?:{one}))*)")

            def each(found: re.Match[str], kind: str = kind, one: str = one) -> str:
                names = list(re.finditer(one, found[3]))
                made, last = "", 0
                for i, name in enumerate(names):
                    made += found[3][last : name.start()] if i else ""
                    shown = f"{found[1]}&nbsp;{name[0]}" if i == 0 else name[0]
                    made += link(kind, name[0], shown)
                    last = name.end()
                return made + found[3][last:]

            text = whole.sub(each, text)
        return text

    out, skip = [], 0
    for piece in re.split(r"(<[^>]+>)", body):
        if piece.startswith("<"):
            begun = re.match(r'<h2 id="([^"]+)"', piece)
            chapter = begun[1] if begun else chapter
            # Nothing inside a link, a heading or a set equation becomes a link.
            if re.match(r"<(a|h[1-4]|strong|code)\b", piece) or 'class="katex"' in piece:
                skip += 1 if 'class="katex"' not in piece else 0
            elif re.match(r"</(a|h[1-4]|strong|code)>", piece):
                skip -= 1
            out.append(piece)
        else:
            out.append(piece if skip else linked(piece))
    return "".join(out)


def files(body: str, commit: str) -> str:
    """Point a link to a file of the repository at that file on GitHub."""

    def to(found: re.Match[str]) -> str:
        parts: list[str] = FOLDER.split("/")
        path, _, place = found[1].partition("#")
        for part in path.split("/"):
            if part == "..":
                parts.pop()
            elif part != ".":
                parts.append(part)
        return f'href="{GITHUB}/{commit}/{"/".join(parts)}{"#" + place if place else ""}"'

    return re.sub(r'href="(?!https?:|#|mailto:)([^"]+)"', to, body)


def main() -> None:
    """Write the page and say what it could not resolve."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", help="the branch or commit that holds report.md")
    parser.add_argument("--file", type=Path, help="another Markdown file, for a trial of the page")
    given = parser.parse_args()
    text, commit = source(given.ref, given.file)
    build = Build()
    text = lift_equations(text, build)
    markdown = MarkdownIt("commonmark", {"html": True}).enable("table")
    body = markdown.render(text)
    body, contents = headings(body, build)
    body = figures(body, build)
    body = references(body, build)
    body = shortcuts(body, build)
    body = files(body, commit)
    body = re.sub(r"<p>(<strong>Status)", r'<p class="status">\1', body)
    body = set_equations(body, build)
    contents = set_equations(contents, build)
    title = html.unescape(
        re.sub(r"<[^>]+>", "", (re.search(r"<h1>(.*?)</h1>", body) or [""] * 2)[1])
    )
    made = TEMPLATE.format(
        title=html.escape(title),
        description="Report of the eight studies that prepared the replan of nanopnp.",
        contents=contents,
        body=body,
    )
    (PAGE / "index.html").write_text(made, encoding="utf-8")
    held = PAGE / "figures"
    shutil.rmtree(held, ignore_errors=True)
    held.mkdir()
    for name in build.used:
        shutil.copyfile(PAPER / "figures" / name, held / name)
    numbered = sum(1 for each in build.equations if each["number"])
    sys.stdout.write(
        f"index.html: {len(made) / 1024:.0f} kB, {len(build.used)} figures, "
        f"{len(build.equations)} equations, {numbered} of them numbered, from {commit[:9]}\n"
    )
    for each in dict.fromkeys(build.missing):
        sys.stdout.write(f"  no target: {each}\n")
    drawn = {p.stem for p in (PAPER / "figures").iterdir() if p.suffix != ".md"}
    unused = drawn - {Path(n).stem for n in build.used}
    if unused:
        sys.stdout.write(f"  not in the text: {', '.join(sorted(unused))}\n")


if __name__ == "__main__":
    main()
