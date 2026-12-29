"""Group a render's near-identical shots, and build the digest page the author marks.

    uv run python .claude/scripts/gui/digest.py similar <render>...
    uv run python .claude/scripts/gui/digest.py build <picks.json> <render>... <out-dir>

A ``<render>`` is a render's ``index.json``, or a folder of its PNGs, each shot's id its file's
name, and ``<id>-clip.png`` beside ``<id>.png`` that shot's clip. A later render replaces an earlier
one's shot of the same id.

``similar`` prints the groups of light shots whose pictures differ by at most ``NEAR`` of the 256
bits of a difference hash: the shots one card can stand for.

``build`` reads the cards (`.claude/skills/np-gui/publish.md` gives their form) and writes
``index.html``, ``digest.json`` and the pictures into ``<out-dir>``. A ``feel`` card shows a whole
screen; a ``detail`` card a crop of the part that changed, its box drawn on a thumbnail of the
whole screen, beside the earlier render's crop where the picks name one, and a picture of the
pixels that differ where it asks; a ``try`` card the steps to take on the page to try, above them
the shot's clip, an animated PNG, where its render took one. Every shot
of the renders goes to each card that shows it, else to the one card whose matching ``stands_for``
pattern is the most specific, or to the picks' ``unjudged`` patterns. It exits 1, naming each
fault, if a shot goes to none or failed in its render, a card's shot or box is not in its render,
a difference is asked of crops of unlike size, the text the author reads carries a record's
identifier, or there are more than ``MAX_FEEL`` feel cards or ``MAX_CHANGES`` detail and try cards
and the picks do not say ``full``; it writes nothing then.
"""

from __future__ import annotations

import fnmatch
import html
import json
import re
import shutil
import sys
import tempfile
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
# finding, point or item by number. A package's name, WP8.04, the author reads as a word, as are
# UTF-8, a key written "F2 key" or "press F2", and a count of pixels.
IDENTIFIER = re.compile(
    r"\b(?:(?!UTF-)[A-Z]{2,4}-[A-Za-z]?\d[\w.-]*|D\d+|(?<![Pp]ress )F\d+(?! key))\b"
    r"|\b(?:findings?|points?|items?|critique)\s+\d+(?![\d.]*\s*(?:px|pixels?|pt|%))",
)
AUTHOR_TEXT = ("title", "question", "hint")
CROPS = ("after", "where", "before", "diff", "clip", "still")


class Render:
    """The shots of one or more renders: each id's PNG, boxes and, where one was shot, its clip."""

    def __init__(self, sources: list[str]) -> None:
        self.files: dict[str, Path] = {}
        self.boxes: dict[str, dict[str, list[int]]] = {}
        self.clips: dict[str, Path] = {}
        self.failed: set[str] = set()
        for source in sources:
            path = Path(source)
            if path.is_dir():
                pngs = {png.stem: png for png in sorted(path.glob("*.png"))}
                for sid, png in pngs.items():
                    if sid.endswith("-clip") and sid.removesuffix("-clip") in pngs:
                        continue
                    self.files[sid] = png
                    self.boxes[sid] = {}
                    self.clips.pop(sid, None)
                    if clip := pngs.get(f"{sid}-clip"):
                        self.clips[sid] = clip
                    self.failed.discard(sid)
                continue
            for entry in json.loads(path.read_text()):
                sid = entry["id"]
                if entry.get("file"):
                    self.files[sid] = path.parent / entry["file"]
                    self.boxes[sid] = entry.get("boxes") or {}
                    self.clips.pop(sid, None)
                    # shoot.cjs writes a clip beside its shot; clips.py's shot is itself the clip.
                    if clip := (entry.get("clip") or {}).get("file"):
                        self.clips[sid] = path.parent / clip
                    elif entry.get("frames"):
                        self.clips[sid] = self.files[sid]
                    self.failed.discard(sid)
                else:
                    # A shot that failed to load replaces an earlier render's, which is stale.
                    self.files.pop(sid, None)
                    self.boxes.pop(sid, None)
                    self.clips.pop(sid, None)
                    self.failed.add(sid)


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
    if isinstance(card.get("before"), dict):
        texts.append(str(card["before"].get("label", "")))
    found = sorted({m.group(0) for text in texts for m in IDENTIFIER.finditer(text)})
    return (
        [f"{card['id']}: the author's text names {', '.join(found)}; put it in `record`"]
        if found
        else []
    )


def check_form(card: dict[str, Any]) -> list[str]:
    """Return a fault for each field of ``card`` that is not of its type."""
    cid = card["id"]
    faults: list[str] = [
        f"{cid}: {key} is a string, not {card[key]!r}"
        for key in ("shot", "title", "question", "hint", "record", "link", "live")
        if key in card and not isinstance(card[key], str)
    ]
    for key in ("steps", "stands_for"):
        value = card.get(key, [])
        if not (isinstance(value, list) and all(isinstance(v, str) for v in value)):
            faults.append(f"{cid}: {key} is a list of strings, not {value!r}")
    before = card.get("before")
    shaped = isinstance(before, dict) and isinstance(before.get("shot"), str)
    if before is not None and not shaped:
        faults.append(f"{cid}: before is {{shot, region, label}}, not {before!r}")
    if "pad" in card and not isinstance(card["pad"], int):
        faults.append(f"{cid}: pad is a number of pixels, not {card['pad']!r}")
    return faults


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
        f"the card id {i!r} is used twice"
        for i in sorted({i for i in ids if isinstance(i, str) and ids.count(i) > 1})
    ]
    for card in cards:
        faults += check_card(card, render, earlier)
    return faults


def check_card(card: dict[str, Any], render: Render, earlier: Render | None) -> list[str]:
    """Return every fault of one card's form, text and pictures."""
    cid = card.get("id", "")
    if not (isinstance(cid, str) and SAFE.fullmatch(cid)):
        return [f"the card id {cid!r} is not within [A-Za-z0-9._-]"]
    if card.get("kind") not in KINDS:
        return [f"{cid}: kind is one of {', '.join(KINDS)}, not {card.get('kind')!r}"]
    faults = check_form(card)
    if faults:
        return faults
    if not card.get("question", "").strip():
        faults.append(f"{cid}: a card asks one question")
    faults += check_text(card)
    shot = card.get("shot", cid if card["kind"] != "try" else None)
    if shot is not None and shot not in render.files:
        faults.append(f"{cid}: the shot {shot} is not in the render")
    if card["kind"] == "detail" and "region" not in card:
        faults.append(f"{cid}: a detail card names its region")
    if card["kind"] == "try" and not (card.get("link") and card.get("steps")):
        faults.append(f"{cid}: a try card gives the page's link and its steps")
    if shot is None and any(key in card for key in ("region", "before", "diff")):
        faults.append(f"{cid}: a region, before or difference needs the card's shot")
    before = card.get("before")
    if before is not None:
        if earlier is None:
            faults.append(f"{cid}: a before needs the picks' earlier render")
        elif before["shot"] not in earlier.files:
            faults.append(f"{cid}: the earlier shot {before['shot']} is not in the earlier render")
    if card.get("diff") and before is None:
        faults.append(f"{cid}: a difference needs a before")
    return faults


def members_of(
    spec: dict[str, Any], render: Render
) -> tuple[dict[str, list[str]], list[str], list[str]]:
    """Assign each shot to the cards that show it, else to one card or the unjudged.

    Return the cards' members, the unjudged shots and the shots left to none.
    """
    cards = spec["picks"]
    members: dict[str, list[str]] = {card["id"]: [] for card in cards}
    unjudged: list[str] = []
    left: list[str] = []
    shown: dict[str, list[str]] = {}
    for card in cards:
        shot = card.get("shot", card["id"] if card["kind"] != "try" else None)
        if shot is not None:
            shown.setdefault(shot, []).append(card["id"])
    unjudged_patterns = spec.get("unjudged", {}).get("patterns", [])
    for sid in sorted(render.files):
        if sid in shown:
            for cid in shown[sid]:
                members[cid].append(sid)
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
    clip = render.clips.get(shot) if kind == "try" else None
    if clip == source:
        # The clip's first frame is the still, under the card's own name: another card on the same
        # shot shows the clip itself.
        with Image.open(source) as first:
            card["file"] = save(first.convert("RGB"), out, f"{cid}-still.png")
    else:
        (out / "shots").mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, out / "shots" / source.name)
        card["file"] = f"shots/{source.name}"
    if clip is not None:
        (out / "cards").mkdir(parents=True, exist_ok=True)
        shutil.copy2(clip, out / "cards" / f"{cid}-clip.png")
        card["clip"] = f"cards/{cid}-clip.png"
        card["clip_size"] = list(Image.open(clip).size)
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


def check_spec(spec: object) -> list[str]:
    """Return a fault for each part of the picks' outline that is not of its form."""
    if not (isinstance(spec, dict) and isinstance(spec.get("picks"), list)):
        return ["the picks file is an object with a list of cards, `picks`"]
    faults = [
        f"card {n} is an object, not {card!r}"
        for n, card in enumerate(spec["picks"], 1)
        if not isinstance(card, dict)
    ]
    earlier = spec.get("earlier")
    if earlier is not None and not (
        isinstance(earlier, dict) and isinstance(earlier.get("render"), str)
    ):
        faults.append(f"earlier is {{render, label}}, not {earlier!r}")
    unjudged = spec.get("unjudged", {})
    patterns = unjudged.get("patterns", []) if isinstance(unjudged, dict) else None
    if not (isinstance(patterns, list) and all(isinstance(p, str) for p in patterns)):
        faults.append(f"unjudged is {{patterns, why}}, its patterns strings, not {unjudged!r}")
    return faults


def page_text(spec: dict[str, Any]) -> list[str]:
    """Return a fault for each record's identifier in the page's own text the author reads."""
    texts = {
        "title": spec.get("title", ""),
        "lede": spec.get("lede", ""),
        "label": spec.get("label", ""),
        "earlier label": (spec.get("earlier") or {}).get("label", ""),
        "unjudged why": spec.get("unjudged", {}).get("why", ""),
    }
    return [
        f"the page's {key} names {m.group(0)}"
        for key, text in texts.items()
        for m in IDENTIFIER.finditer(str(text))
    ]


def build(picks_path: str, sources: list[str], out: Path) -> int:
    """Write the digest page; return 1, naming each fault, if the cards are not fit to publish."""
    spec = json.loads(Path(picks_path).read_text())
    faults = check_spec(spec)
    if faults:
        print("\n".join(faults), file=sys.stderr)
        return 1
    render = Render(sources)
    earlier_spec = spec.get("earlier")
    earlier = Render([earlier_spec["render"]]) if earlier_spec else None
    faults = [f"{sid} failed in the render: shoot it again" for sid in sorted(render.failed)]
    faults += check_cards(spec, render, earlier)
    faults += page_text(spec)
    if not faults:
        members, unjudged, left = members_of(spec, render)
        faults += [f"{sid} is left to no card" for sid in left]
    with tempfile.TemporaryDirectory() as staging:
        stage = Path(staging)
        if not faults:
            for card in spec["picks"]:
                faults += draw_card(card, render, earlier, stage)
        if faults:
            print("\n".join(faults), file=sys.stderr)
            return 1
        drawn = {path.name for path in (stage / "cards").glob("*.png")}
        old = out / "cards"
        # A renamed or dropped card's crops would stay beside the page and be published with it.
        for path in old.glob("*.png") if old.is_dir() else []:
            if path.name not in drawn and path.stem.rsplit("-", 1)[-1] in CROPS:
                path.unlink()
        # An earlier round's shots too: `rounds.sh put` stores the whole folder as this round's.
        shown = {path.name for path in (stage / "shots").glob("*.png")}
        for path in (out / "shots").glob("*.png"):
            if path.name not in shown:
                path.unlink()
        shutil.copytree(stage, out, dirs_exist_ok=True)
    for card in spec["picks"]:
        card["members"] = members[card["id"]]
    spec.setdefault("unjudged", {})["members"] = unjudged
    spec["total"] = len(render.files)
    spec.setdefault("verdicts", WORDS)
    (out / "digest.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    data = json.dumps(spec, ensure_ascii=False).replace("</", "<\\/")
    # The page's name is the digest's own title, which the gallery shows.
    title = html.escape(str(spec.get("title", "GUI digest")))
    page = TEMPLATE.read_text().replace("/*TITLE*/", title).replace("/*DATA*/null", data)
    (out / "index.html").write_text(page)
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
