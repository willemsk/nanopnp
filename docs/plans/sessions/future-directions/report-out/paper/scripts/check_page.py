"""Open the page at two widths and say what is wrong with it.

Run as ``uv run --frozen python check_page.py [folder for pictures]``. It looks for messages on the
console, requests that leave the folder or fail, links without a target, pictures that do not load,
a page wider than its window, and equations that need scrolling at the wide setting.
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright
from serving import served
from style import PAPER

WIDTHS = {"desktop": (1440, 900), "phone": (390, 844)}

LOOK = """() => {
  const gone = [...document.querySelectorAll('a[href^="#"]')]
    .map((a) => decodeURIComponent(a.hash.slice(1))).filter((id) => !document.getElementById(id));
  const ids = [...document.querySelectorAll('[id]')].map((e) => e.id);
  const twice = ids.filter((id, i) => ids.indexOf(id) !== i);
  const wide = document.documentElement.scrollWidth - innerWidth;
  const kept = '.set, .wide, .frame, .katex';
  const out = [...document.querySelectorAll('main *')]
    .filter((e) => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest(kept))
    .slice(0, 5).map((e) => e.outerHTML.slice(0, 120));
  const long = innerWidth < 1000 ? [] : [...document.querySelectorAll('.set')]
    .filter((e) => e.scrollWidth > e.clientWidth + 1)
    .map((e) => e.parentElement.id || 'no number');
  const still = [...document.querySelectorAll('[data-figure]')]
    .filter((e) => e.dataset.ready === undefined).map((e) => e.id);
  const left = /\\\\(?:frac|mathrm|nabla|tag)|MATH(?:SPAN|BLOCK)|\\$\\S/g;
  const raw = document.querySelector('main').innerText.match(left);
  return { gone, twice, wide, out, long, still, raw,
    links: document.querySelectorAll('main a[href^="#"]').length };
}"""


def look(page: Page, name: str, address: str, pictures: Path | None) -> int:
    """Load the page at one width, report, and return the number of faults."""
    said: list[str] = []
    page.on("console", lambda m: said.append(f"console: {m.text}"))
    page.on("pageerror", lambda e: said.append(f"error: {e}"))
    page.on("requestfailed", lambda r: said.append(f"failed: {r.url}"))
    page.on(
        "request",
        lambda r: (
            None
            if r.url.startswith((address, "data:"))
            else said.append(f"outside the folder: {r.url}")
        ),
    )
    page.on("response", lambda r: said.append(f"{r.status}: {r.url}") if r.status >= 400 else None)
    page.goto(f"{address}/index.html")
    page.wait_for_function("document.documentElement.dataset.ready !== undefined", timeout=60000)
    page.evaluate(
        "document.querySelectorAll('img').forEach((i) => i.setAttribute('loading', 'eager'))"
    )
    page.wait_for_function("[...document.images].every((i) => i.complete)")
    broken = page.evaluate(
        "[...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute('src'))"
    )
    found = page.evaluate(LOOK)
    sys.stdout.write(f"{name}: {found.pop('links')} links in the text\n")
    for line in dict.fromkeys(said):
        sys.stdout.write(f"  {line}\n")
    if broken:
        sys.stdout.write(f"  pictures that do not load: {broken}\n")
    for key, value in found.items():
        if value:
            sys.stdout.write(f"  {key}: {value}\n")
    faults = len(dict.fromkeys(said)) + len(broken) + sum(1 for value in found.values() if value)
    sys.stdout.write(f"  {faults or 'no'} faults\n")
    if pictures:
        # The bar over the text would hide a part of each figure.
        page.add_style_tag(content="nav { position: static !important; }")
        for each in page.locator("figure").all():
            label = each.get_attribute("id")
            each.screenshot(path=pictures / f"{name}-{label}.png")
    return faults


def main() -> None:
    """Look at the page at each width."""
    pictures = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if pictures:
        pictures.mkdir(parents=True, exist_ok=True)
    faults = 0
    with served(PAPER / "page") as address, sync_playwright() as tool:
        browser = tool.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for name, (width, height) in WIDTHS.items():
            page = browser.new_page(viewport={"width": width, "height": height})
            faults += look(page, name, address, pictures)
            page.close()
        browser.close()
    if faults:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
