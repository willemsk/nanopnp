"""Write the library round's two data files beside its boards (records/design/concepts/library/).

    uv run python records/design/generators/library/build.py

``icons.js``: reads ``web/node_modules/lucide-static/icons`` (lucide-static 1.89.0, ISC, the version
``web/package.json`` pins; run ``npm ci`` in ``web/`` first) and writes each named icon's inner SVG markup into one
``window.ICONS`` map, so that the boards draw the same glyphs as the built workbench without loading the package.

``outline.js``: 2WCD's outline, the tree round's (``records/design/concepts/tree/data.js``, from example 07's case),
as ``window.OUTLINE``, its segments ``[r1, z1, r2, z2]`` in nm, so that a board draws the pore without the fields.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "web" / "node_modules" / "lucide-static" / "icons"
HERE = ROOT / "records" / "design" / "concepts" / "library"
TARGET = HERE / "icons.js"
TREE = ROOT / "records" / "design" / "concepts" / "tree" / "data.js"

# The frame's names (web/src/frame/icons.tsx) and the round's own, each to its Lucide file.
NAMES = {
    "molecular": "atom",
    "meso": "layers",
    "continuum": "triangle",
    "physics": "sigma",
    "study": "flask-conical",
    "analysis": "chart-line",
    "library": "library-big",
    "map": "network",
    "add": "plus",
    "more": "ellipsis",
    "chevron": "chevron-right",
    "open": "chevron-down",
    "shared": "link",
    "shipped": "package",
    "user": "user",
    "project": "folder-open",
    "search": "search",
    "check": "check",
    "circle": "circle",
    "warning": "triangle-alert",
    "close": "x",
    "variant": "git-branch",
    "run": "play",
    "sweep": "repeat",
    "arrow": "arrow-right",
    "update": "refresh-cw",
    "lock": "lock",
    "copy": "copy",
    "delete": "trash-2",
    "go": "external-link",
    "results": "chart-line",
    "unused": "circle-dot",
    "import": "arrow-down-to-line",
    "edit": "square-pen",
}


def inner(svg: str) -> str:
    """The markup inside an icon's ``<svg>`` element, on one line."""
    body = svg[svg.index(">", svg.index("<svg")) + 1 : svg.rindex("</svg>")]
    return re.sub(r"\s+", " ", body).strip()


def main() -> None:
    icons = {name: inner((SOURCE / f"{file}.svg").read_text()) for name, file in NAMES.items()}
    TARGET.write_text(
        "/* Lucide icons (lucide-static 1.89.0, ISC), written by records/design/generators/library/icons.py. */\n"
        f"window.ICONS = {json.dumps(icons, indent=0, ensure_ascii=False)};\n"
    )
    text = TREE.read_text()
    tree = json.loads(text[text.index("{") : text.rindex("}") + 1])
    (HERE / "outline.js").write_text(
        "/* 2WCD's outline in nm, [r1, z1, r2, z2], from the tree round's data.js; written by build.py. */\n"
        f"window.OUTLINE = {json.dumps(tree['outline'], separators=(',', ':'))};\n"
    )


if __name__ == "__main__":
    main()
