"""The shared views' moving pictures: a clip's gesture played and shot each 100 ms (WP8.05, D11).

    uv run python .claude/scripts/gui/gallery/clips.py <out> [--clip <id> ...] [--scheme <scheme>]

Each clip of ``views.states.json``'s ``clips`` starts on its server, with the gallery and the
boards installed as ``render_workbench.py`` installs them, runs its ``steps``, then plays its
``gesture`` at 1440 x 900 in Playwright's Chromium (``NANOPNP_CHROMIUM`` names another
executable): the pointer moved to a view's plane point, an outline's vertex or a fraction of an
element's box (a tab, to drag it) in steps, pressed and
released, a selector clicked, the wheel turned, a hold. A frame of the view area is shot after each
step and at least every 100 ms of a hold; the frames are written as one animated PNG by Pillow,
``<out>/clip-<id>-<scheme>.png``, each frame shown as long as it took, identical frames merged.
``<out>/clips.json`` lists them in ``shoot.cjs``'s ``index.json`` form, for the digest. Exits 0, or
1 if a clip failed.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Any

from PIL import Image
from playwright.sync_api import Page, sync_playwright

HERE = Path(__file__).resolve().parent
STATES = HERE / "views.states.json"
VIEWPORT = {"width": 1440, "height": 900}
FRAME_MS = 100
READY_MS = 90_000
DRAWN_MS = 60_000
VIEWS = '[data-region="views"]'


def render_workbench() -> ModuleType:
    """Return ``render_workbench.py``, loaded from its file beside this folder."""
    spec = importlib.util.spec_from_file_location(
        "render_workbench", HERE.parent / "render_workbench.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Recorder:
    """The frames of one clip and how long each was shown."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.frames: list[Image.Image] = []
        self.times: list[float] = []
        box = page.locator(VIEWS).bounding_box()
        assert box is not None, "the page shows no view area"
        self.clip = {key: box[key] for key in ("x", "y", "width", "height")}

    def shoot(self) -> None:
        """Shoot the view area once."""
        shot = self.page.screenshot(clip=self.clip)
        self.frames.append(Image.open(io.BytesIO(shot)).convert("RGB"))
        self.times.append(time.monotonic())

    def hold(self, ms: float) -> None:
        """Shoot the view area each 100 ms for ``ms``."""
        until = time.monotonic() + ms / 1000
        while time.monotonic() < until:
            began = time.monotonic()
            self.shoot()
            self.page.wait_for_timeout(max(0.0, FRAME_MS - (time.monotonic() - began) * 1000))

    def write(self, path: Path) -> int:
        """Write the frames as an animated PNG; return their count."""
        ends = [*self.times[1:], self.times[-1] + FRAME_MS / 1000]
        durations = [
            max(20, round((end - start) * 1000))
            for start, end in zip(self.times, ends, strict=True)
        ]
        first, *rest = self.frames
        first.save(path, save_all=True, append_images=rest, duration=durations, loop=0)
        return len(self.frames)


def probe(page: Page, view: str) -> dict[str, Any]:
    """Return a view's probe, as the page reports it."""
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.state().probes[id]", view)
    return found


def pixel(page: Page, views: dict[str, str], target: dict[str, Any]) -> tuple[float, float]:
    """Return the page's pixel of an element's point, a plane point or an outline's vertex."""
    if "selector" in target:
        box = page.locator(target["selector"]).first.bounding_box()
        assert box is not None, f"the page shows no {target['selector']}"
        return (
            box["x"] + box["width"] * target.get("x", 0.5),
            box["y"] + box["height"] * target.get("y", 0.5),
        )
    found = probe(page, views[target["view"]])
    if "vertex" in target:
        r, z = found["vertices"][int(target["vertex"])]
    else:
        r, z = target["r_nm"], target["z_nm"]
    r += target.get("dr_nm", 0.0)
    z += target.get("dz_nm", 0.0)
    camera, plot = found["camera"], found["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        plot["left"] + plot["width"] / 2 + (r - centre_r) * scale,
        plot["top"] + plot["height"] / 2 - (z - centre_z) * scale,
    )


def step(page: Page, each: Any) -> None:  # noqa: ANN401
    """Run one of a clip's steps: a selector clicked, a key, a command, a write, a wait."""
    if isinstance(each, str):
        page.click(each, timeout=30_000)
    elif "fill" in each:
        page.fill(each["fill"], str(each["value"]), timeout=30_000)
    elif "press" in each:
        page.keyboard.press(each["press"])
    elif "execute" in each:
        page.evaluate(
            "([id, args]) => window.__nanopnp.execute(id, args)",
            [each["execute"], each.get("args") or {}],
        )
    elif "drawn" in each:
        page.wait_for_function(
            "(id) => (window.__nanopnp.state().revs[id] || 0) >= 1",
            arg=each["drawn"],
            timeout=DRAWN_MS,
        )
    elif "wait" in each:
        page.wait_for_timeout(each["wait"])
    elif "write" in each:
        page.evaluate(
            """async ([name, values]) => {
              const answer = await fetch(new URL(`api/write/${name}`, document.baseURI), {
                method: "POST", headers: {"Content-Type": "application/json"},
                body: JSON.stringify(values)});
              if (!answer.ok) throw new Error(await answer.text());
            }""",
            [each["write"], each["values"]],
        )
    else:
        raise ValueError(f"a clip's step is unknown: {each!r}")


def play(page: Page, gesture: list[dict[str, Any]], views: dict[str, str], shots: Recorder) -> None:
    """Play a gesture, shooting a frame after each step and through each hold."""
    at = (VIEWPORT["width"] / 2, VIEWPORT["height"] / 2)
    for each in gesture:
        if "move" in each:
            target = each["move"]
            to = pixel(page, views, target)
            count = int(each.get("steps", 1))
            for k in range(1, count + 1):
                page.mouse.move(
                    at[0] + (to[0] - at[0]) * k / count, at[1] + (to[1] - at[1]) * k / count
                )
                shots.shoot()
            at = to
        elif "pointer" in each:
            (page.mouse.down if each["pointer"] == "down" else page.mouse.up)()
            shots.shoot()
        elif "click" in each:
            page.click(each["click"], timeout=30_000)
            shots.shoot()
        elif "wheel" in each:
            for _ in range(int(each.get("times", 1))):
                page.mouse.wheel(0, each["wheel"])
                shots.shoot()
        elif "hold" in each:
            shots.hold(each["hold"])
        else:
            raise ValueError(f"a gesture's step is unknown: {each!r}")


def main(argv: list[str]) -> int:
    """Shoot the clips named, or all, into the folder named first."""
    if not argv or argv[0].startswith("--"):
        print(__doc__)
        return 64
    out = Path(argv[0])
    wanted = {argv[k + 1] for k, word in enumerate(argv) if word == "--clip"}
    scheme = argv[argv.index("--scheme") + 1] if "--scheme" in argv else "light"
    spec = json.loads(STATES.read_text(encoding="utf-8"))
    clips = [clip for clip in spec["clips"] if not wanted or clip["id"] in wanted]
    module = render_workbench()
    out.mkdir(parents=True, exist_ok=True)
    site = out / "site"
    module.install_boards(site)
    module.make_home(out)
    names = sorted({clip["server"] for clip in clips})
    started = [module.start(name, out, site, spec["servers"]) for name in names]
    addresses = {name: address for name, (_, address) in zip(names, started, strict=True)}
    listed: list[dict[str, Any]] = []
    failed = 0
    try:
        # Only the clips' servers run: the dock, the keys and the measures point at one of them.
        parts = {part: {**spec[part], "server": names[0]} for part in ("dock", "keys", "measures")}
        resolved = module.resolve(addresses, {**spec, **parts, "states": clips})
        with sync_playwright() as handle:
            launch: dict[str, Any] = {}
            chromium = os.environ.get("NANOPNP_CHROMIUM")
            if chromium:
                launch["executable_path"] = chromium
            browser = handle.chromium.launch(**launch)
            for clip, placed in zip(clips, resolved["states"], strict=True):
                context = browser.new_context(viewport=VIEWPORT, color_scheme=scheme)
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda error, kept=errors: kept.append(str(error)[:300]))
                try:
                    page.goto(placed["url"])
                    page.wait_for_function(
                        "() => window.__nanopnp && window.__nanopnp.ready === true",
                        timeout=READY_MS,
                    )
                    for each in placed["steps"]:
                        step(page, each)
                        page.wait_for_timeout(150)
                    shots = Recorder(page)
                    play(page, clip["gesture"], spec["views"], shots)
                    name = f"clip-{clip['id']}-{scheme}"
                    count = shots.write(out / f"{name}.png")
                    listed.append(
                        {
                            "id": name,
                            "file": f"{name}.png",
                            "url": placed["url"],
                            "viewport": [VIEWPORT["width"], VIEWPORT["height"]],
                            "scheme": scheme,
                            "frames": count,
                            "about": clip.get("about", ""),
                            "page_errors": errors,
                        }
                    )
                    print(f"{name}: {count} frames, {len(errors)} page errors")
                except Exception as error:
                    failed += 1
                    print(f"{clip['id']}: failed: {error}", file=sys.stderr)
                finally:
                    context.close()
            browser.close()
    finally:
        module.stop([process for process, _ in started])
    (out / "clips.json").write_text(json.dumps(listed, indent=2) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
