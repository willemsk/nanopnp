"""Group a render's near-identical shots, and build the digest page the author marks.

    uv run python .claude/scripts/gui/digest.py similar <render>...
    uv run python .claude/scripts/gui/digest.py build <picks.json> <render>... <out-dir>

A ``<render>`` is a render's ``index.json``, or a folder of its PNGs, each shot's id its file's
name. A later render replaces an earlier one's shot of the same id.

``similar`` prints the groups of light shots whose pictures differ by at most ``NEAR`` of the 256
bits of a difference hash: the shots one card can stand for.

``build`` reads the cards (`.claude/skills/np-gui/publish.md` gives their form) and writes
``index.html``, ``digest.json`` and the pictures into ``<out-dir>``. A ``feel`` card shows a whole
screen; a ``detail`` card a crop of the part that changed, its box drawn on a thumbnail of the
whole screen, beside the earlier render's crop where the picks name one, and a picture of the
pixels that differ where it asks; a ``try`` card the steps to take on the page to try. Every shot
of the renders goes to one card, the card that shows it or the one whose matching ``stands_for``
pattern is the most specific, or to the picks' ``unjudged`` patterns. It exits 1, naming each
fault, if a shot goes to none, a card's shot or box is not in its render, a difference is asked of
crops of unlike size, the text the author reads carries a record's identifier, or there are more
than ``MAX_FEEL`` feel cards or ``MAX_CHANGES`` detail and try cards and the picks do not say
``full``.
"""

from __future__ import annotations

import fnmatch
import html
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw

MAX_FEEL = 4
MAX_CHANGES = 12
NEAR = 8
PAD = 12
THUMB_WIDTH = 360
DIFF_LEVEL = 24
ACCENT = (91, 63, 214)
GAINED = (214, 36, 122)
LOST = (0, 150, 160)
KINDS = ("feel", "detail", "try")
WORDS = ["keep", "drop", "change"]
TEMPLATE = Path(__file__).with_name("digest.tpl.html")
SAFE = re.compile(r"[A-Za-z0-9._-]+")
# A record's identifier: WB-65, REV-8.04-1, RUL-p722-1, a plan's D2, a critique's F13, or a
# finding, point or item by number. A package's name, WP8.04, the author reads as a word.
IDENTIFIER = re.compile(
    r"\b(?:[A-Z]{2,4}-[A-Za-z]?\d[\w.-]*|[DF]\d+)\b|\b(?:findings?|points?|items?|critique)\s+\d",
)
AUTHOR_TEXT = ("title", "question", "hint")


class Render:
    """The shots of one or more renders: each id's PNG and the boxes its renderer recorded."""

    def __init__(self, sources: list[str]) -> None:
        self.files: dict[str, Path] = {}
        self.boxes: dict[str, dict[str, list[int]]] = {}
        for source in sources:
            path = Path(source)
            if path.is_dir():
                for png in sorted(path.glob("*.png")):
                    self.files[png.stem] = png
                    self.boxes[png.stem] = {}
                continue
            for entry in json.loads(path.read_text()):
                if entry.get("file"):
                    self.files[entry["id"]] = path.parent / entry["file"]
                    self.boxes[entry["id"]] = entry.get("boxes") or {}


def dhash(path: Path, size: int = 16) -> int:
    """Return a picture's difference hash: one bit per neighbouring pair of a grey thumbnail."""
    grey = Image.open(path).convert("L").resize((size + 1, size))
    bits = 0
    for row in range(size):
        for col in range(size):
            bits = bits << 1 | (grey.getpixel((col, row)) > grey.getpixel((col + 1, row)))
    return bits


def similar(sources: list[str]) -> None:
    """Print the groups of light shots that one card can stand for."""
    found = Render(sources).files
    hashes = {sid: dhash(path) for sid, path in found.items() if sid.endswith("-light")}
    left = sorted(hashes)
    while left:
        first = left.pop(0)
        group = [first] + [s for s in left if (hashes[first] ^ hashes[s]).bit_count() <= NEAR]
        left = [s for s in left if s not in group]
        print(f"{len(group):3d}  " + "  ".join(group))


def expand(pattern: str) -> list[str]:
    """Expand shell braces: ``a-{b,c}-d`` gives ``a-b-d`` and ``a-c-d``."""
    match = re.search(r"\{([^{}]*)\}", pattern)
    if not match:
        return [pattern]
    head, tail = pattern[: match.start()], pattern[match.end() :]
    return [x for alt in match.group(1).split(",") for x in expand(head + alt + tail)]


def specificity(sid: str, patterns: list[str]) -> int:
    """Return how specific the most specific of ``patterns`` matching ``sid`` is, or -1."""
    best = -1
    for pattern in (q for raw in patterns for q in expand(raw)):
        if fnmatch.fnmatchcase(sid, pattern):
            best = max(best, len(pattern) - pattern.count("*"))
    return best


def region(spec: object, render: Render, shot: str, pad: int) -> tuple[int, int, int, int] | str:
    """Return the crop ``(x, y, w, h)`` a card names on ``shot``, padded and kept in the picture.

    ``spec`` is ``[x, y, w, h]`` in the shot's pixels, or the name of a box its renderer recorded;
    a fault is returned as its message.
    """
    if isinstance(spec, str):
        box = render.boxes.get(shot, {}).get(spec)
        if box is None:
            named = ", ".join(sorted(render.boxes.get(shot, {}))) or "none"
            return f"{shot} has no box named {spec!r} (its boxes: {named})"
    elif isinstance(spec, list) and len(spec) == 4 and all(isinstance(v, int) for v in spec):
        box = spec
    else:
        return f"a region is [x, y, w, h] or a box's name, not {spec!r}"
    width, height = Image.open(render.files[shot]).size
    left, top = max(0, box[0] - pad), max(0, box[1] - pad)
    right, bottom = min(width, box[0] + box[2] + pad), min(height, box[1] + box[3] + pad)
    if right <= left or bottom <= top:
        return f"the region {box} lies outside {shot}'s {width} x {height}"
    return left, top, right - left, bottom - top


def crop(path: Path, box: tuple[int, int, int, int]) -> Image.Image:
    """Return the part ``box`` of the picture at ``path``."""
    x, y, w, h = box
    return Image.open(path).convert("RGB").crop((x, y, x + w, y + h))


def where(path: Path, box: tuple[int, int, int, int]) -> Image.Image:
    """Return a thumbnail of the whole screen with ``box`` outlined and the rest dimmed."""
    whole = Image.open(path).convert("RGB")
    scale = THUMB_WIDTH / whole.width
    thumb = whole.resize((THUMB_WIDTH, round(whole.height * scale)), Image.Resampling.LANCZOS)
    x, y, w, h = (round(v * scale) for v in box)
    shade = Image.new("L", thumb.size, 120)
    ImageDraw.Draw(shade).rectangle((x, y, x + w, y + h), fill=0)
    thumb = Image.composite(Image.new("RGB", thumb.size, (20, 22, 28)), thumb, shade)
    ImageDraw.Draw(thumb).rectangle((x, y, x + w, y + h), outline=ACCENT, width=3)
    return thumb


def difference(before: Image.Image, after: Image.Image) -> tuple[Image.Image, float]:
    """Return the after crop faded, the ink it gained marked and the ink it lost shown faintly.

    Ink is what stands apart from the crop's commonest colour, its background; a pixel that
    differs is gained where the after crop stands further from that colour than the before one.
    The share is that of the pixels that differ.
    """
    changed = (
        ImageChops.difference(before, after)
        .convert("L")
        .point(lambda v: 255 if v > DIFF_LEVEL else 0)
    )
    background = max(after.getcolors(after.width * after.height) or [(0, (255, 255, 255))])[1]
    plain = Image.new("RGB", after.size, background)
    ink_now = ImageChops.difference(after, plain).convert("L")
    ink_then = ImageChops.difference(before, plain).convert("L")
    further = ImageChops.subtract(ink_now, ink_then).point(lambda v: 255 if v else 0)
    gained = ImageChops.multiply(changed, further)
    lost = ImageChops.subtract(changed, gained).point(lambda v: v // 2)
    faded = Image.blend(
        after.convert("L").convert("RGB"), Image.new("RGB", after.size, "white"), 0.6
    )
    marked = Image.composite(Image.new("RGB", after.size, LOST), faded, lost)
    marked = Image.composite(Image.new("RGB", after.size, GAINED), marked, gained)
    share = 1 - changed.histogram()[0] / (after.width * after.height)
    return marked, share


def check_text(card: dict[str, Any]) -> list[str]:
    """Return a fault for each record's identifier in the text the author reads on ``card``."""
    texts = [str(card.get(key, "")) for key in AUTHOR_TEXT] + [
        str(s) for s in card.get("steps", [])
    ]
    found = sorted({m.group(0) for text in texts for m in IDENTIFIER.finditer(text)})
    return (
        [f"{card['id']}: the author's text names {', '.join(found)}; put it in `record`"]
        if found
        else []
    )


def check_cards(spec: dict[str, Any], render: Render, earlier: Render | None) -> list[str]:
    """Return every fault of the cards' form, count and pictures."""
    cards = spec["picks"]
    faults: list[str] = []
    kinds = [card.get("kind") for card in cards]
    if not spec.get("full"):
        if kinds.count("feel") > MAX_FEEL:
            faults.append(f"{kinds.count('feel')} feel cards; a digest holds at most {MAX_FEEL}")
        changes = kinds.count("detail") + kinds.count("try")
        if changes > MAX_CHANGES:
            faults.append(f"{changes} detail and try cards; a digest holds at most {MAX_CHANGES}")
    ids = [card.get("id", "") for card in cards]
    faults += [
        f"the card id {i!r} is used twice" for i in sorted({i for i in ids if ids.count(i) > 1})
    ]
    for card in cards:
        cid = card.get("id", "")
        if not SAFE.fullmatch(cid):
            faults.append(f"the card id {cid!r} is not within [A-Za-z0-9._-]")
            continue
        if card.get("kind") not in KINDS:
            faults.append(f"{cid}: kind is one of {', '.join(KINDS)}, not {card.get('kind')!r}")
            continue
        if not str(card.get("question", "")).strip():
            faults.append(f"{cid}: a card asks one question")
        faults += check_text(card)
        shot = card.get("shot", cid if card["kind"] != "try" else None)
        if shot is not None and shot not in render.files:
            faults.append(f"{cid}: the shot {shot} is not in the render")
        if card["kind"] == "detail" and "region" not in card:
            faults.append(f"{cid}: a detail card names its region")
        if card["kind"] == "try" and not (card.get("link") and card.get("steps")):
            faults.append(f"{cid}: a try card gives the page's link and its steps")
        before = card.get("before")
        if before is not None:
            if earlier is None:
                faults.append(f"{cid}: a before needs the picks' earlier render")
            elif before.get("shot") not in earlier.files:
                faults.append(
                    f"{cid}: the earlier shot {before.get('shot')} is not in the earlier render"
                )
        if card.get("diff") and before is None:
            faults.append(f"{cid}: a difference needs a before")
    return faults


def members_of(
    spec: dict[str, Any], render: Render
) -> tuple[dict[str, list[str]], list[str], list[str]]:
    """Assign each shot to one card, or to the unjudged; return them and the shots left to none."""
    cards = spec["picks"]
    members: dict[str, list[str]] = {card["id"]: [] for card in cards}
    unjudged: list[str] = []
    left: list[str] = []
    shown = {}
    for card in cards:
        shot = card.get("shot", card["id"] if card["kind"] != "try" else None)
        if shot is not None:
            shown.setdefault(shot, card["id"])
    unjudged_patterns = spec.get("unjudged", {}).get("patterns", [])
    for sid in sorted(render.files):
        if sid in shown:
            members[shown[sid]].append(sid)
            continue
        best, score = None, -1
        for card in cards:
            mine = specificity(sid, card.get("stands_for", []))
            if mine > score:
                best, score = card["id"], mine
        if best is not None:
            members[best].append(sid)
        elif specificity(sid, unjudged_patterns) >= 0:
            unjudged.append(sid)
        else:
            left.append(sid)
    return members, unjudged, left


def save(picture: Image.Image, out: Path, name: str) -> str:
    """Write ``picture`` as ``cards/<name>`` under ``out``; return its path from the page."""
    (out / "cards").mkdir(parents=True, exist_ok=True)
    picture.save(out / "cards" / name, optimize=True)
    return f"cards/{name}"


def draw_card(card: dict[str, Any], render: Render, earlier: Render | None, out: Path) -> list[str]:
    """Write a card's pictures and set their paths and boxes on it; return its faults."""
    cid, kind = card["id"], card["kind"]
    shot = card.get("shot", cid if kind != "try" else None)
    if shot is None:
        return []
    card["shot"] = shot
    source = render.files[shot]
    (out / "shots").mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, out / "shots" / source.name)
    card["file"] = f"shots/{source.name}"
    card["size"] = list(Image.open(source).size)
    if "region" not in card:
        return []
    pad = int(card.get("pad", PAD))
    box = region(card["region"], render, shot, pad)
    if isinstance(box, str):
        return [f"{cid}: {box}"]
    card["crop"] = list(box)
    after = crop(source, box)
    card["after"] = save(after, out, f"{cid}-after.png")
    card["where"] = save(where(source, box), out, f"{cid}-where.png")
    before = card.get("before")
    if before is None or earlier is None:
        return []
    then = region(before.get("region", card["region"]), earlier, before["shot"], pad)
    if isinstance(then, str):
        return [f"{cid}: before: {then}"]
    before["crop"] = list(then)
    old = crop(earlier.files[before["shot"]], then)
    before["file"] = save(old, out, f"{cid}-before.png")
    if card.get("diff"):
        if old.size != after.size:
            return [f"{cid}: a difference needs crops of one size, not {old.size} and {after.size}"]
        marked, share = difference(old, after)
        card["diff_file"] = save(marked, out, f"{cid}-diff.png")
        card["diff_share"] = round(share, 4)
    return []


def build(picks_path: str, sources: list[str], out: Path) -> int:
    """Write the digest page; return 1, naming each fault, if the cards are not fit to publish."""
    spec = json.loads(Path(picks_path).read_text())
    render = Render(sources)
    earlier_spec = spec.get("earlier")
    earlier = Render([earlier_spec["render"]]) if earlier_spec else None
    faults = check_cards(spec, render, earlier)
    for key in ("title", "lede"):
        faults += [
            f"the page's {key} names {m.group(0)}"
            for m in IDENTIFIER.finditer(str(spec.get(key, "")))
        ]
    if not faults:
        members, unjudged, left = members_of(spec, render)
        faults += [f"{sid} is left to no card" for sid in left]
    if not faults:
        for card in spec["picks"]:
            faults += draw_card(card, render, earlier, out)
    if faults:
        print("\n".join(faults), file=sys.stderr)
        return 1
    for card in spec["picks"]:
        card["members"] = members[card["id"]]
    spec.setdefault("unjudged", {})["members"] = unjudged
    spec["total"] = len(render.files)
    spec.setdefault("verdicts", WORDS)
    (out / "digest.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    data = json.dumps(spec, ensure_ascii=False).replace("</", "<\\/")
    page = TEMPLATE.read_text().replace("/*DATA*/null", data)
    # The page's name is the digest's own title, which the gallery shows.
    title = html.escape(str(spec.get("title", "GUI digest")))
    (out / "index.html").write_text(page.replace("/*TITLE*/", title))
    for card in spec["picks"]:
        print(f"{card['kind']:6s} {len(card['members']):3d}  {card['id']}")
    print(
        f"{len(spec['picks'])} cards cover {spec['total'] - len(unjudged)} of {spec['total']} shots"
    )
    return 0


def main(argv: list[str]) -> int:
    """Run ``similar`` or ``build``."""
    if argv[:1] == ["similar"] and len(argv) > 1:
        similar(argv[1:])
        return 0
    if argv[:1] == ["build"] and len(argv) > 3:
        return build(argv[1], argv[2:-1], Path(argv[-1]))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
