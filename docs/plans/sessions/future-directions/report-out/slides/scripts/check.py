"""Open every slide at both sizes, work every control, and say what is wrong.

Run as ``uv run --frozen python check.py [--ref commit | --file deck.md] [--pictures folder]``. It
compares each table of ``page/data/`` with the one it was copied from, looks for the writer's words
in the pictures, and reports text that is cut off, overlaps or is too small, a picture under half of
its slide, a control or key that does nothing, a message on the console, and a request that leaves
the folder.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from build import SLIDES, written
from deck import Entry, read
from playwright.sync_api import Locator, Page, sync_playwright

sys.path.insert(0, str(SLIDES.parent / "paper" / "scripts"))

from serving import served

PAGE = SLIDES / "page"
SOURCES = (SLIDES.parent / "paper" / "page" / "data", SLIDES.parent / "data")
SIZES = ((1280, 720), (1920, 1080))
FOLDER_MB = 8

MEASURE = """(id) => {
  // Everything is measured in px of a slide of 1280 by 720.
  const slide = document.getElementById(id);
  const rem = parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
  const sheet = slide.querySelector('.sheet').getBoundingClientRect();
  const box = (e) => {
    const b = e.getBoundingClientRect();
    const [x, y] = [(b.left - sheet.left) / rem, (b.top - sheet.top) / rem];
    return { x, y, right: x + b.width / rem, bottom: y + b.height / rem };
  };
  const seen = (e) => e.checkVisibility() && !e.closest('[hidden]') && e.textContent.trim();
  const words = (e) => e.textContent.trim().replace(/\\s+/g, ' ');
  const texts = [];
  const add = (e, size, kind, frame) =>
    texts.push({ words: words(e).slice(0, 60), size, kind, ...box(e), frame });
  for (const svg of slide.querySelectorAll('.drawing svg')) {
    const scale = svg.getScreenCTM().a / rem;
    for (const e of svg.querySelectorAll('text')) {
      if (seen(e)) add(e, parseFloat(getComputedStyle(e).fontSize) * scale, 'drawn', box(svg));
    }
  }
  const plain = '.words p, .conclusion p, td, tbody th, h1, h2, h3, legend, label span, output, ' +
    '.controls button, .foot span, .piece .label, .below, .over, .source, .drawing p, ' +
    '.drawing button, .drawing .key span, .drawing .hint span, thead th';
  const frame = { x: 0, y: 0, right: sheet.width / rem, bottom: sheet.height / rem };
  for (const e of slide.querySelectorAll(plain)) {
    if (!seen(e) || e.closest('.panel')) continue;
    const reading = e.matches('.words p, .conclusion p, td, tbody th');
    add(e, parseFloat(getComputedStyle(e).fontSize) / rem, reading ? 'read' : 'label', frame);
  }
  const visual = slide.querySelector('.visual, figure');
  const area = visual ? box(visual) : null;
  // What a box hides because its content is larger than it.
  const over = [...slide.querySelectorAll('.sheet, .body, .words, figure, .drawing, .controls')]
    .filter((e) => e.scrollHeight > e.clientHeight + 1.5 || e.scrollWidth > e.clientWidth + 1.5)
    .map((e) => e.className || e.tagName);
  const bar = document.querySelector('.bar').getBoundingClientRect();
  const drawn = [...slide.querySelectorAll('figure, .equation')].map((e) => e.textContent);
  const sliders = [...slide.querySelectorAll('input[type=range]')].map((e) => e.ariaLabel);
  const top = (bar.top - sheet.top) / rem;
  return { texts, area, over, bar: top, drawn: [...drawn, ...sliders].join(' ') };
}"""


def bare(text: str) -> str:
    """Return a text without its spaces, so that a wrapped label is still found."""
    return re.sub(r"[\s\u00a0\u202f\u2009]+", "", text)


def tables() -> Iterator[str]:
    """Compare each table with the one of the same name that it was copied from."""
    for held in sorted((PAGE / "data").glob("*.json")):
        mine = hashlib.sha256(held.read_bytes()).hexdigest()
        found = [each / held.name for each in SOURCES if (each / held.name).exists()]
        if not found:
            yield f"{held.name}: no table of this name in the report or in the deck"
        elif all(hashlib.sha256(each.read_bytes()).hexdigest() != mine for each in found):
            yield f"{held.name}: differs from its source"
    size = sum(each.stat().st_size for each in PAGE.rglob("*") if each.is_file()) / 1e6
    if size > FOLDER_MB:
        yield f"the folder has {size:.1f} MB"


def fits(state: str, found: dict) -> Iterator[str]:
    """Report what is too small, cut off or overlapping on a slide in one state."""
    texts = found["texts"]
    for each in texts:
        least = 22 if each["kind"] == "read" else 16
        if each["size"] < least - 0.05:
            yield f"{state}: {each['size']:.1f} px: {each['words']}"
        frame = each["frame"]
        if (
            each["x"] < frame["x"] - 1
            or each["right"] > frame["right"] + 1
            or each["y"] < frame["y"] - 3
            or each["bottom"] > frame["bottom"] + 3
        ):
            yield f"{state}: cut off: {each['words']}"
        if each["bottom"] > found["bar"] + 2:
            yield f"{state}: under the bar: {each['words']}"
    for i, a in enumerate(texts):
        for b in texts[i + 1 :]:
            across = min(a["right"], b["right"]) - max(a["x"], b["x"])
            # A line of text is higher than its letters, by a quarter of its size at each side.
            slack = 0.25 * (a["size"] + b["size"])
            along = min(a["bottom"], b["bottom"]) - max(a["y"], b["y"])
            if across > 1.5 and along > slack:
                yield f"{state}: overlap: {a['words']} | {b['words']}"
    for each in found["over"]:
        yield f"{state}: content larger than {each}"


def states(slide: Locator) -> Iterator[str]:
    """Work every control of a slide, and stop in each state that it can take."""
    yield "as opened"
    groups = slide.locator("fieldset")
    count = groups.count()
    if count:
        first = groups.nth(0).locator("input")
        for i in range(first.count()):
            if first.nth(i).is_enabled():
                first.nth(i).check(force=True)
            rest = groups.nth(1).locator("input") if count > 1 else None
            for k in range(rest.count() if rest else 0):
                if rest.nth(k).is_enabled():
                    rest.nth(k).check(force=True)
                    yield f"choice {i + 1}, {k + 1}"
            if not rest:
                yield f"choice {i + 1}"
    slider = slide.locator("input[type=range]")
    if slider.count():
        for i in range(int(slider.get_attribute("max") or 0) + 1):
            slider.fill(str(i))
            yield f"step {i + 1}"
    picks = slide.locator(".pick")
    for i in range(picks.count()):
        picks.nth(i).focus()
        picks.nth(i).press("Enter")
        yield f"group {i + 1}"


def changes(what: str, look: Callable[[], object], act: Callable[[], object]) -> Iterator[str]:
    """Report an action that leaves what it should change as it was."""
    before = look()
    act()
    if look() == before:
        yield f"{what} does nothing"


def here(page: Page) -> str:
    """Return the address of the slide on the screen."""
    page.wait_for_timeout(60)
    return page.evaluate("location.hash")


def go(page: Page, name: str) -> None:
    """Open a slide by its address, with the keyboard on no control."""
    page.evaluate("(i) => { location.hash = i; }", f"slide-{name}")
    page.wait_for_timeout(80)
    page.evaluate("document.activeElement?.blur()")


def moves(page: Page, start: str) -> Iterator[str]:
    """Try each way from one slide to another."""
    go(page, start)
    keys, place = page.keyboard, partial(here, page)
    for key in ("ArrowRight", "ArrowLeft", "PageDown", "PageUp", "End", "Home"):
        yield from changes(f"the key {key}", place, partial(keys.press, key))
    for button in ("#on", "#back"):
        yield from changes(button, place, partial(page.click, button))
    parts = page.locator(".parts a")
    for i in reversed(range(parts.count())):
        yield from changes(f"the link to part {i + 1}", place, parts.nth(i).click)


def panels(page: Page, name: str) -> Iterator[str]:
    """Open and close the notes and the text alternative by button and by key."""
    for kind, key in (("notes", "n"), ("alternative", "t")):
        wanted = page.locator(f"#slide-{name} .panel.{kind}")
        if not wanted.count():
            yield f"{name}: no {kind}"
            continue
        for act, shown in (
            (partial(page.click, f"[data-opens={kind}]"), True),
            (partial(page.keyboard.press, "Escape"), False),
            (partial(page.keyboard.press, key), True),
            (partial(page.keyboard.press, key), False),
        ):
            act()
            if wanted.is_visible() != shown:
                yield f"{name}: the {kind} stay {'closed' if shown else 'open'}"


def plays(page: Page, name: str) -> Iterator[str]:
    """Start and stop a slide's animation."""
    play = page.locator(f"#slide-{name} .player button").first
    if not play.count():
        return
    slider = page.locator(f"#slide-{name} input[type=range]")
    slider.fill("0")
    play.click()
    page.wait_for_timeout(1400)
    if slider.input_value() == "0":
        yield f"{name}: Play does nothing"
    play.click()


def turns(page: Page, name: str) -> Iterator[str]:
    """Turn a slide's box by the pointer and by the keyboard, and set it back."""
    box = page.locator(f"#slide-{name} canvas")
    place = box.bounding_box() if box.count() else None
    if not place:
        return
    x, y = place["x"] + place["width"] / 2, place["y"] + place["height"] / 2

    def drag() -> None:
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 60, y + 25, steps=4)
        page.mouse.up()

    # The box is drawn at the browser's next frame, so the look waits until that one has passed.
    after = "requestAnimationFrame(() => requestAnimationFrame(() => done(c.toDataURL())))"
    seen = partial(box.evaluate, f"(c) => new Promise((done) => {after})")
    yield from changes("a drag of the box", seen, drag)
    for key in ("ArrowLeft", "ArrowUp"):
        yield from changes(f"the key {key} on the box", seen, partial(box.press, key))
    yield from changes("Reset the view", seen, page.locator(f"#slide-{name} .hint button").click)


def works(page: Page, names: list[str]) -> Iterator[str]:
    """Try the keys, the buttons, the panels, the players and the box that turns."""
    yield from moves(page, names[1])
    for name in names:
        go(page, name)
        if here(page) != f"#slide-{name}":
            yield f"{name}: its address does not open it"
        yield from panels(page, name)
        yield from plays(page, name)
        yield from turns(page, name)
    page.click("#full")
    page.wait_for_timeout(300)
    if not page.evaluate("Boolean(document.fullscreenElement)"):
        yield "Full screen does nothing"


def look(page: Page, address: str, entries: list[Entry], pictures: Path | None) -> Iterator[str]:
    """Open the deck at one size and report every fault."""
    said: list[str] = []
    page.on("console", lambda m: said.append(f"console: {m.text}"))
    page.on("pageerror", lambda e: said.append(f"error: {e}"))
    page.on("requestfailed", lambda r: said.append(f"failed: {r.url}"))
    page.on("response", lambda r: said.append(f"{r.status}: {r.url}") if r.status >= 400 else None)
    page.on(
        "request",
        lambda r: r.url.startswith((address, "data:", "blob:")) or said.append(f"outside: {r.url}"),
    )
    page.goto(f"{address}/index.html")
    page.wait_for_function("document.documentElement.dataset.ready !== undefined", timeout=60000)
    for entry in entries:
        name = f"slide-{entry.name}"
        page.evaluate("(i) => { location.hash = i; }", name)
        page.wait_for_timeout(80)
        words = ""
        faults: dict[str, None] = {}
        for state in states(page.locator(f"#{name}")):
            found = page.evaluate(MEASURE, name)
            words += bare(found["drawn"])
            faults.update(dict.fromkeys(f"{entry.name}, {each}" for each in fits(state, found)))
            if pictures:
                tag = "" if state == "as opened" else "-" + re.sub(r"\W+", "-", state)
                page.screenshot(
                    path=pictures / f"{page.viewport_size['width']}-{entry.name}{tag}.png"
                )
        yield from faults
        area = found["area"]
        if entry.kind not in ("conclusion", "closing"):
            share = (area["right"] - area["x"]) * (area["bottom"] - area["y"]) / (1280 * 720)
            if share < 0.5:
                yield f"{entry.name}: the picture has {share:.0%} of the slide"
        for label in (*entry.drawn("Labels"), *entry.drawn("Controls")):
            for part in label.split(" · "):
                if bare(part).lower() not in words.lower():
                    yield f"{entry.name}: not drawn: {part}"
    yield from works(page, [each.name for each in entries])
    yield from dict.fromkeys(said)


def at_size(
    address: str, entries: list[Entry], pictures: Path | None, size: tuple[int, int]
) -> list[str]:
    """Return the faults at one size, each with the size in front."""
    width, height = size
    with sync_playwright() as tool:
        browser = tool.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        page = browser.new_page(
            viewport={"width": width, "height": height}, reduced_motion="reduce"
        )
        found = [f"{width} by {height}: {each}" for each in look(page, address, entries, pictures)]
        browser.close()
    return found


def main() -> None:
    """Check the tables, and the deck at each size."""
    asked = argparse.ArgumentParser(description=__doc__)
    asked.add_argument("--ref")
    asked.add_argument("--file", type=Path)
    asked.add_argument("--pictures", type=Path)
    given = asked.parse_args()
    entries = read(written(given.ref, given.file))
    if given.pictures:
        given.pictures.mkdir(parents=True, exist_ok=True)
    faults = [f"tables: {each}" for each in tables()]
    with served(PAGE) as address, ProcessPoolExecutor(len(SIZES)) as pool:
        for found in pool.map(partial(at_size, address, entries, given.pictures), SIZES):
            faults += found
    for each in faults:
        sys.stdout.write(f"  {each}\n")
    sys.stdout.write(f"{len(entries)} slides at {len(SIZES)} sizes: {len(faults) or 'no'} faults\n")
    if faults:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
