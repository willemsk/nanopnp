"""Drive the deck and the exports in a headless Chromium: marks B6 (the deck's words) and B9.

Run from the repository's root; every part run at once, each in a browser of its own::

    uv run --frozen python <report-out>/scripts/browser.py
    uv run --frozen python <report-out>/scripts/browser.py --labels    # and list the deck's labels

The parts are the static exports beside what their modules draw, the interactive figures at the
widths that a slide and a report give them, and the deck at both of its sizes where there is one.
``PAGES`` in the environment names another folder to serve in its place. A finding is printed, and
ends the run with exit code 1.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from typing import Any

from export import drawn, harness
from figure_html import figure as host_of
from playwright.sync_api import Browser, Locator, Page, TimeoutError
from serve import PAGES, browser, served
from slides import ruled
from sources import REPORT_OUT, SCRIPTS
from storyboard import Entry, quoted, storyboard
from texts import built, entries

ABOUT = REPORT_OUT / "build.md"
TRIALS = {1184: 17, 780: 17, 960: 14}
"""The widths that an interactive figure is tried at, each with its type size, in px."""

TRIAL = """<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>Trial</title>
<link rel="stylesheet" href="modules/figures.css">
<style>body {{ margin: 0; font: 17px var(--sans); }}
figure {{ width: {width}px; margin: 0; }}</style>
</head><body>{hosts}<script type="module">
import {{ mount, typefaces }} from "./modules/shared/figure.js";
await typefaces();
await Promise.all([...document.querySelectorAll("[data-figure]")].map((host) => mount(host)));
document.documentElement.dataset.ready = "";
</script></body></html>"""

MOST = 73
"""The slides that the author allows: 70 by the storyboard's brief, and 73 by ruling 15."""

RESERVED = {"settings", "sidebar", "customize", "upgrade", "downloads"}

Findings = list[str]

# Every text a reader sees, block by block, with where it lies and the size it is drawn at.
LABELS = (SCRIPTS / "probes" / "labels.js").read_text(encoding="utf-8")
CROSSED = (SCRIPTS / "probes" / "crossed.js").read_text(encoding="utf-8")
SEEN = (SCRIPTS / "probes" / "seen.js").read_text(encoding="utf-8")


COMBINED = (SCRIPTS / "probes" / "combined.js").read_text(encoding="utf-8")


def watched(
    opened: Browser, address: str, width: int, height: int, name: str
) -> tuple[Page, Findings]:
    """Open the deck and note every error and every request outside the folder."""
    found: Findings = []
    page = opened.new_page(viewport={"width": width, "height": height})
    page.on("pageerror", lambda error: found.append(f"{name}: script error, {error}"))
    page.on(
        "console",
        lambda said: found.append(f"{name}: console, {said.text}") if said.type != "log" else None,
    )

    def asked(request: Any) -> None:  # noqa: ANN401
        if not request.url.startswith((address, "data:")):
            found.append(f"{name}: a request to {request.url}")

    page.on("request", asked)
    page.on("requestfailed", lambda request: found.append(f"{name}: failed, {request.url}"))
    page.goto(f"{address}/{name}")
    page.wait_for_selector("html[data-ready]", timeout=30_000)
    return page, found


def exercised(page: Page, figure: Locator, name: str, seen: set[str]) -> Findings:
    """Turn every option of every control of a figure, and every frame of an animation."""
    found: Findings = []

    def look() -> str:
        seen.update(t["text"] for t in figure.evaluate(SEEN))
        if figure.locator(".drawing svg").count():
            found.extend(spilt(figure, name))
        return figure.locator(".drawing").inner_html()

    first = look()
    for g in range(figure.locator("fieldset").count()):
        found += turned(figure, g, name, look)
        if look() != first:
            found.append(f"{name}: the opening state does not come back")
    # Every combination that is not barred is drawn once, for its labels.
    combined = figure.evaluate(COMBINED)
    seen.update(combined["texts"])
    found += [f"{name}: {each}" for each in combined["faults"]]
    if figure.locator(".player").count():
        found += played(page, figure, name, look)
    return found


def turned(figure: Locator, g: int, name: str, look: Callable[[], str]) -> Findings:
    """Choose every option of one control; each changes the drawing, or reads *not run*."""
    found: Findings = []
    group = figure.locator("fieldset").nth(g)
    inputs = group.locator("input")
    if inputs.first.get_attribute("type") == "checkbox":
        return toggled(group, name, look)
    opening = next(i for i in range(inputs.count()) if inputs.nth(i).is_checked())
    shown = {look()}
    for i in range(inputs.count()):
        if i == opening or inputs.nth(i).is_disabled():
            continue
        inputs.nth(i).check(force=True)
        now = look()
        if now in shown:
            words = group.locator("label span").nth(i).inner_text()
            found.append(f"{name}: {words!r} changes nothing")
        shown.add(now)
        for word in figure.locator("input:disabled + span").all_inner_texts():
            if not word.endswith(("not run", "no charge")):
                found.append(f"{name}: {word!r} is disabled and does not say why")
    inputs.nth(opening).check(force=True)
    return found


def toggled(group: Locator, name: str, look: Callable[[], str]) -> Findings:
    """Turn every box of a control that takes several options; each changes the drawing."""
    found: Findings = []
    inputs = group.locator("input")
    were = [inputs.nth(i).is_checked() for i in range(inputs.count())]
    free = [i for i in range(inputs.count()) if not inputs.nth(i).is_disabled()]
    for i in free:
        before, on = look(), inputs.nth(i).is_checked()
        alone = on and sum(inputs.nth(k).is_checked() for k in free) == 1
        inputs.nth(i).dispatch_event("click")
        if not alone and look() == before:
            words = group.locator("label span").nth(i).inner_text()
            found.append(f"{name}: {words!r} changes nothing")
        if inputs.nth(i).is_checked() == on and not alone:
            found.append(f"{name}: a box does not turn")
        if inputs.nth(i).is_checked() != on:
            inputs.nth(i).dispatch_event("click")
    # The last box that is on stays on, or the first takes its place, so that a curve is drawn.
    for i in free:
        if inputs.nth(i).is_checked():
            inputs.nth(i).dispatch_event("click")
    if not any(inputs.nth(i).is_checked() for i in free):
        found.append(f"{name}: every box can be turned off")
    # Those that were on come back first, because the last one cannot be turned off.
    for i in sorted(free, key=lambda i: not were[i]):
        if inputs.nth(i).is_checked() != were[i]:
            inputs.nth(i).dispatch_event("click")
    return found


def played(page: Page, figure: Locator, name: str, look: Callable[[], str]) -> Findings:
    """Step an animation to its end and back, and play it."""
    found: Findings = []
    onwards, back = (figure.get_by_role("button", name=word) for word in ("Next", "Previous"))
    now = look()
    shown = {now}
    while onwards.is_enabled():
        onwards.click()
        now = look()
        if now in shown:
            found.append(f"{name}: a frame repeats another")
        shown.add(now)
    frames = int(figure.locator(".player input").get_attribute("max") or 0) + 1
    if len(shown) != frames:
        found.append(f"{name}: {len(shown)} frames seen of {frames}")
    figure.get_by_role("button", name="Play").click()
    page.wait_for_timeout(1300)
    if look() == now:
        found.append(f"{name}: Play does nothing")
    figure.get_by_role("button", name="Pause").click()
    while back.is_enabled():
        back.click()
    return found


def spilt(figure: Locator, name: str) -> Findings:
    """Return the labels of a drawing that leave it or meet one another, a line or a marker."""
    told = [*figure.evaluate(LABELS), *figure.evaluate(CROSSED)]
    return [f"{name}: {words}" for words in dict.fromkeys(told)]


def described(page: Page, name: str) -> Findings:
    """Check that every figure's text alternative is there and is its drawing's description."""
    known = entries()
    found = []
    for host in page.locator("figure[data-figure]").all():
        figure = host.get_attribute("data-figure") or ""
        words = " ".join((host.locator(".alternative p").text_content() or "").split())
        told = host.locator(".drawing svg desc, .drawing [aria-label]").first
        inside = told.evaluate("e => e.tagName === 'desc'")
        said = told.text_content() if inside else told.get_attribute("aria-label")
        if not words or " ".join((said or "").split()) != words:
            found.append(f"{name}: {figure} has another description")
        for caption in host.locator("figcaption").all_text_contents():
            if (
                " ".join(caption.split())
                != f"{figure}. {stripped(known[figure].fields['Caption'])}"
            ):
                found.append(f"{name}: the caption of {figure} is not the entry's")
        shown = host.locator(".drawing").text_content() or ""
        if figure[0] == "A" and "Illustration solved for the report" not in shown:
            found.append(f"{name}: {figure} does not say what it is")
    return found


def named(page: Page, name: str) -> Findings:
    """Check the names in the address."""
    names = page.eval_on_selector_all("[id]", "all => all.map(e => e.id)")
    found = [
        f"{name}: the name {n} is the host's"
        for n in names
        if n in RESERVED or n.startswith("comment-")
    ]
    twice = {n for n in names if names.count(n) > 1}
    return found + [f"{name}: the name {n} stands twice" for n in sorted(twice)]


def tabbed(page: Page, name: str) -> Findings:
    """Walk a slide by the Tab key and check that it stops at every control."""
    want = page.evaluate(
        """() => {
      const groups = new Set();
      return [...document.querySelectorAll("a[href], button, summary, input")].filter((e) => {
        if (e.disabled || !e.checkVisibility() || e.closest("[inert]")) return false;
        if (e.type !== "radio") return true;
        if (groups.has(e.name)) return false;
        return groups.add(e.name);
      }).length;
    }"""
    )
    page.evaluate("() => { document.activeElement?.blur(); window.__met = new Set(); }")
    page.locator("body").evaluate("(b) => { b.tabIndex = -1; b.focus(); }")
    met = 0
    for _ in range(want + 60):
        page.keyboard.press("Tab")
        met = page.evaluate(
            """() => {
          const e = document.activeElement;
          const stop = e && e.matches("a[href], button, summary, input");
          if (stop) window.__met.add(e.type === "radio" ? e.name : e);
          return window.__met.size;
        }"""
        )
        if met >= want:
            break
    return [] if met >= want else [f"{name}: the keyboard reaches {met} of {want} controls"]


def stripped(text: str) -> str:
    """Return Markdown as the words a reader sees."""
    text = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", text)
    return " ".join(re.sub(r"\*\*|\*|`", "", text).split())


def corpus(names: list[str]) -> str:
    """Return every word that these slides may hold: the storyboard's text and its labels."""
    board = storyboard()
    parts: list[str] = []
    for each in (board[name] for name in names):
        parts += [each.title, *each.words, *ruled(each), *each.listed, *quoted(each)]
    return " ¦ ".join(stripped(part) for part in parts)


def worded(page: Page, slide: str, entry: Entry) -> Findings:
    """Check that a slide's title, words and notes are the storyboard's, word for word."""
    here = page.locator(f"#{slide}")
    wanted = {
        "h1, h2": [entry.title],
        ".words p": [*entry.words, *ruled(entry)],
        ".list li": list(entry.listed),
        ".notes .panel p": [part for part in (entry.notes, *entry.registered) if part],
    }
    return [
        f"{place} is not the storyboard's"
        for place, texts in wanted.items()
        if [" ".join(t.split()) for t in here.locator(place).all_text_contents()]
        != [stripped(text) for text in texts]
    ]


NUMERIC = re.compile(r"(?<![A-Za-z0-9/.-])[\u2212+]?\d+(?:\.\d+)?[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]*(?![A-Za-z0-9])")


def label_of(text: str) -> str:
    """Return a label with each of its numbers as ``#``, so that one entry covers its values."""
    return NUMERIC.sub("#", text)


def listed() -> set[str]:
    """Return the labels that ``build.md`` lists."""
    about = ABOUT.read_text(encoding="utf-8")
    block = about.partition("<!-- labels: scripts/browser.py -->")[2].partition(
        "<!-- end of labels -->"
    )[0]
    return set(re.findall(r"^- `` (.*) ``$", block, flags=re.MULTILINE))


def the_deck(width: int, height: int) -> Findings:
    """Check the deck at one size, slide by slide."""
    name = "slides.html"
    seen: set[str] = set()
    board = storyboard()
    with served() as address, browser() as opened:
        page, found = watched(opened, address, width, height, name)
        page.emulate_media(reduced_motion="reduce")
        slides = page.eval_on_selector_all(".slide", "all => all.map(e => e.id)")
        if len(slides) > MOST:
            found.append(f"{len(slides)} slides")
        for slide in slides:
            if page.evaluate("location.hash") not in (f"#{slide}", ""):
                found.append(f"{slide}: the address reads {page.evaluate('location.hash')}")
            page.wait_for_timeout(60)
            entry = board[slide.removeprefix("slide-")]
            found += [f"{slide}: {each}" for each in worded(page, slide, entry)]
            found += [f"{slide}: {each}" for each in fits(page, slide, height / 720)]
            seen.update(t["text"] for t in page.locator(f"#{slide}").evaluate(SEEN))
            for host in page.locator(f"#{slide} [data-figure]").all():
                if host.locator(".controls").count():
                    figure = host.get_attribute("data-figure")
                    found += exercised(page, host, f"{figure} on {slide}", seen)
                    page.evaluate("document.activeElement.blur()")
                if host.locator(".drawing svg").count():
                    found += [f"{slide}: {each}" for each in spilt(host, "its drawing")]
                    found += [f"{slide}: {each}" for each in host.evaluate(CROSSED)]
            seen.update(page.locator(".bar button, .bar output").all_inner_texts())
            found += [f"{slide}: {each}" for each in panels(page, slide)]
            found += tabbed(page, slide)
            page.evaluate("document.activeElement.blur()")
            page.keyboard.press("ArrowRight")
        if len(slides) > 1:
            page.keyboard.press("ArrowLeft")
            page.wait_for_timeout(120)
            if page.evaluate("location.hash") != f"#{slides[-2]}":
                found.append("the left arrow does not page back")
            page.locator("#on").click()
            if page.evaluate("location.hash") != f"#{slides[-1]}":
                found.append("the button does not page on")
        found += described(page, name) + named(page, name)
    allowed, labels = corpus([slide.removeprefix("slide-") for slide in slides]), listed()
    unlisted = sorted(
        {label_of(t) for t in seen if t and t not in allowed and label_of(t).strip("#, ") != ""}
    )
    if "--labels" in sys.argv and height == 720:
        sys.stdout.write("\n".join(f"- `` {each} ``" for each in unlisted) + "\n")
    else:
        found += [
            f"{each!r} is neither a source's nor a label" for each in unlisted if each not in labels
        ]
    return [f"deck at {width}: {each}" for each in found]


def gone(panel: Locator) -> bool:
    """Return whether a panel closes, for which the browser needs a moment after its key."""
    try:
        panel.wait_for(state="hidden", timeout=1000)
    except TimeoutError:
        return False
    return True


def panels(page: Page, slide: str) -> Findings:
    """Open a slide's notes and its text alternative by click and by key, one at a time."""
    found = []
    edge = page.locator(f"#{slide} .sheet").bounding_box()
    assert edge is not None
    kinds = {"notes": "n", "alternative": "t"}
    here = {k: page.locator(f"#{slide} .{k}") for k in kinds}
    for kind, each in here.items():
        if not each.count():
            continue
        inner = each.locator(".panel")
        each.locator("summary").click()
        if not inner.is_visible():
            found.append(f"its {kind} do not open by a click")
        box = inner.bounding_box()
        if box is None or box["y"] < edge["y"] or box["x"] < edge["x"]:
            found.append(f"its {kind} leave the slide")
        page.keyboard.press("Escape")
        if inner.is_visible():
            found.append(f"its {kind} do not close by Escape")
        page.keyboard.press(kinds[kind])
        if not inner.is_visible():
            found.append(f"its {kind} do not open by the key {kinds[kind]}")
        other = here["alternative" if kind == "notes" else "notes"]
        if other.count():
            other.locator("summary").press("Enter")
            if not gone(inner):
                found.append("two panels stand open")
            other.locator("summary").press("Enter")
        page.keyboard.press("Escape")
        if not gone(inner):
            found.append(f"its {kind} stay open")
    return found


def fits(page: Page, slide: str, scale: float) -> Findings:
    """Check that a slide's text is large enough, is not cut off and does not scroll."""
    found = []
    edge = page.locator(f"#{slide} .sheet").bounding_box()
    bar = page.locator(".bar").bounding_box()
    assert edge is not None and bar is not None
    for text in page.locator(f"#{slide}").evaluate(SEEN):
        words = text["text"][:50]
        if text["size"] < 16 * scale - 0.05:
            found.append(f"{words!r} is {text['size'] / scale:.1f} px")
        inside = (
            text["left"] >= edge["x"]
            and text["right"] <= edge["x"] + edge["width"]
            and text["bottom"] <= edge["y"] + edge["height"]
        )
        if not inside or text["wide"]:
            found.append(f"{words!r} is cut off")
        if text["bottom"] > bar["y"] + 1 and text["right"] > bar["x"]:
            found.append(f"{words!r} lies under the buttons")
    overflow = page.locator(f"#{slide} .sheet").evaluate(
        "(e) => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1"
    )
    if overflow:
        found.append("it overflows")
    return found


def the_exports() -> Findings:
    """Check that each export is what its module draws now, with every label inside and clear."""
    found: Findings = []
    known = entries()
    with served() as address, browser() as opened:
        page = harness(opened)
        page.on("pageerror", lambda error: found.append(f"script error, {error}"))
        for name in built():
            path = REPORT_OUT / "figures" / f"{name}.svg"
            if not path.exists() or not path.with_suffix(".png").exists():
                found.append(f"{name} has no export")
                continue
            now = drawn(page, address, name, known[name].fields["Text alternative"])
            if now != path.read_text(encoding="utf-8"):
                found.append(f"{name}: the export is not what the module draws")
            if "<foreignObject" in now:
                if "*" in (page.locator("#box").text_content() or ""):
                    found.append(f"{name}: an asterisk of the report's Markdown is shown")
            else:
                found += spilt(page.locator("#box"), name)
                found += [f"{name}: {each}" for each in page.locator("#box").evaluate(CROSSED)]
    return [f"exports: {each}" for each in found]


def the_interactive(width: int) -> Findings:
    """Turn every control of each interactive figure at one width, whether or not a slide has it."""
    known = entries()
    names = [each for each in built() if each[0] == "I" and each != "I0-1"]
    hosts = "".join(
        host_of(name, known[name].fields["Text alternative"], width=width, size=TRIALS[width])
        for name in names
    )
    page_of = TRIAL.format(width=width, hosts=hosts)
    found: Findings = []
    with served() as address, browser() as opened:
        page = opened.new_page(viewport={"width": 1280, "height": 900})
        page.on("pageerror", lambda error: found.append(f"script error, {error}"))
        page.route(
            "**/trial.html", lambda route: route.fulfill(body=page_of, content_type="text/html")
        )
        page.goto(f"{address}/trial.html")
        page.wait_for_selector("html[data-ready]", timeout=30_000)
        for name in names:
            host = page.locator(f'[data-figure="{name}"]')
            found += exercised(page, host, name, set())
            found += [f"{name}: {each}" for each in host.evaluate(CROSSED)]
    return [f"interactive at {width}: {each}" for each in found]


def _run(part: tuple[Callable[..., Findings], tuple[int, ...]]) -> Findings:
    check, given = part
    return check(*given)


def main() -> None:
    """Run every part at once and report."""
    parts: list[tuple[Callable[..., Findings], tuple[int, ...]]] = [
        (the_exports, ()),
        *((the_interactive, (width,)) for width in TRIALS),
    ]
    if (PAGES / "slides.html").exists():
        parts += [(the_deck, (1280, 720)), (the_deck, (1920, 1080))]
    with ProcessPoolExecutor(4) as pool:
        found = [each for findings in pool.map(_run, parts) for each in findings]
    for each in dict.fromkeys(found):
        sys.stdout.write(f"{each}\n")
    sys.stdout.write(f"{len(set(found))} findings\n")
    if found:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
