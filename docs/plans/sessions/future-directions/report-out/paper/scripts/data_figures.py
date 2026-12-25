"""Export the report's data figures and animations from their modules under ``page/modules/``.

Run as ``uv run --frozen --with brotli python data_figures.py [identifier ...]``. Each drawing is
written to ``figures/<identifier>.svg`` with the letters of Inter that it uses inside it, because an
image on a page loads no font. An animation gives a strip of three of its frames.
"""

from __future__ import annotations

import base64
import re
import sys
from io import BytesIO

from fontTools import subset
from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright
from serving import served
from style import FIGURES, PAPER

WIDTH, SIZE = 960, 14
ANIMATIONS = ("A1-1", "A2-1", "A5b-1", "A5c-1")
NAMES = (
    *("S1-1", "S1-2", "S2-1", "S2-2", "S2b-1", "S2b-2", "S3-1", "S3-2", "S4-1", "S4-2", "S4-3"),
    *("S5a-1", "S5a-2", "S5b-1", "S5b-2", "S5c-1", "S5c-2"),
    *ANIMATIONS,
)
FONT = PAPER / "page" / "vendor" / "inter" / "InterVariable.woff2"

HARNESS = f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>Export</title>
<link rel="stylesheet" href="modules/figures.css">
<style>body {{ margin: 0; background: #fff; }} #box {{ width: {WIDTH}px; }}
#box svg {{ width: auto; }}</style></head><body><div id="box"></div></body></html>"""

DRAW = """async ({ id, width, size }) => {
  const { load, opening, typefaces } = await import("/modules/shared/figure.js");
  const { strip } = await import("/modules/shared/animation.js");
  await typefaces();
  const { figure, data } = await load(id);
  const view = { width, size, height: null, title: id, description: "" };
  const drawing = figure.frames
    ? strip(figure, data, figure.stripFrames(data), view, figure.stripAcross)
    : figure.draw(data, opening(figure, data), view);
  document.getElementById("box").replaceChildren(drawing);
  for (const each of drawing.querySelectorAll("[data-tip]")) each.removeAttribute("data-tip");
  for (const each of drawing.querySelectorAll("title, desc")) each.remove();
  return new XMLSerializer().serializeToString(drawing);
}"""


def letters(drawing: str) -> str:
    """Return a style sheet that holds the letters a drawing uses."""
    used = {ord(c) for text in re.findall(r">([^<]+)<", drawing) for c in text}
    font = TTFont(FONT)
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "calt", "tnum", "ccmp", "locl"]
    cutter = subset.Subsetter(options)
    cutter.populate(unicodes=used | {ord(" ")})
    cutter.subset(font)
    held = BytesIO()
    font.flavor = "woff2"
    font.save(held)
    coded = base64.b64encode(held.getvalue()).decode()
    return (
        "<style>@font-face{font-family:Inter;font-weight:100 900;"
        f"src:url(data:font/woff2;base64,{coded}) format('woff2')}}</style>"
    )


def main(names: list[str]) -> None:
    """Export the figures named, or every one."""
    with served(PAPER / "page") as address, sync_playwright() as tool:
        browser = tool.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        page = browser.new_page(viewport={"width": WIDTH, "height": 900}, device_scale_factor=2)
        page.route("**/export.html", lambda r: r.fulfill(body=HARNESS, content_type="text/html"))
        page.on("pageerror", lambda error: sys.stderr.write(f"{error}\n"))
        page.on("console", lambda said: sys.stderr.write(f"{said.text}\n"))
        for name in names or NAMES:
            page.goto(f"{address}/export.html")
            drawing = str(page.evaluate(DRAW, {"id": name, "width": WIDTH, "size": SIZE}))
            head = drawing.index(">") + 1
            drawing = drawing[:head] + letters(drawing) + drawing[head:]
            path = FIGURES / f"{name}.svg"
            path.write_text(drawing + "\n", encoding="utf-8")
            sys.stdout.write(f"{path.name}: {path.stat().st_size / 1024:.0f} kB\n")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
