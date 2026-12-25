"""Export each built figure's opening state to ``figures/<identifier>.svg`` and ``.png``.

Run from the repository's root::

    uv run --frozen python <report-out>/scripts/export.py [identifier ...]

The drawing is the module's own, without its controls. An animation is exported as a strip of three
frames. I0-1 is HTML and is wrapped in an SVG that holds it with its stylesheet, which a browser
alone draws.
"""

from __future__ import annotations

import sys

from playwright.sync_api import Browser, Page
from serve import browser, served
from sources import REPORT_OUT, SCRIPTS
from texts import built, entries

WIDTH, SIZE = 960, 14

HARNESS = f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>Export</title>
<link rel="stylesheet" href="modules/figures.css">
<style>body {{ margin: 0; background: #fff; }} #box {{ width: {WIDTH}px; }}
#box svg {{ width: auto; }}</style>
</head><body><div id="box"></div></body></html>"""

DRAW = (SCRIPTS / "probes" / "export.js").read_text(encoding="utf-8")


def harness(opened: Browser) -> Page:
    """Return a page in which a module draws itself alone, at the exports' width."""
    page = opened.new_page(viewport={"width": WIDTH, "height": 900}, device_scale_factor=2)
    page.route(
        "**/export.html", lambda route: route.fulfill(body=HARNESS, content_type="text/html")
    )
    page.on("pageerror", lambda error: sys.stderr.write(f"{error}\n"))
    return page


def drawn(page: Page, address: str, name: str, alternative: str) -> str:
    """Draw one figure in full in the harness and return it as an SVG document."""
    page.goto(f"{address}/export.html")
    given = {
        "id": name,
        "alternative": alternative.replace("`", ""),
        "width": WIDTH,
        "size": SIZE,
    }
    return str(page.evaluate(DRAW, given)) + "\n"


def main(names: list[str]) -> None:
    """Export the figures named, or every one that is built."""
    folder = REPORT_OUT / "figures"
    folder.mkdir(exist_ok=True)
    known = entries()
    with served() as address, browser() as opened:
        sys.stdout.write(f"Chromium {opened.version}\n")
        page = harness(opened)
        for name in names or built():
            drawing = drawn(page, address, name, known[name].fields["Text alternative"])
            (folder / f"{name}.svg").write_text(drawing, encoding="utf-8")
            page.locator("#box > *").screenshot(path=folder / f"{name}.png", animations="disabled")
            sys.stdout.write(f"{name}: {len(drawing)} characters\n")


if __name__ == "__main__":
    main(sys.argv[1:])
