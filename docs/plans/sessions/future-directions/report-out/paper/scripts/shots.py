"""Take a picture of each figure as a browser draws it at the page's width, to look at it.

Run as ``uv run --frozen python shots.py <folder> <figure> ...``.
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

FIGURES = Path(__file__).resolve().parents[1] / "figures"


def main(folder: Path, names: list[str]) -> None:
    """Write ``<folder>/<name>.png`` for each figure file named."""
    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as tool:
        browser = tool.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        page = browser.new_page(viewport={"width": 960, "height": 800})
        for name in names:
            source = next(FIGURES.glob(f"{name}.*")).as_uri()
            holder = folder / f"{name}.html"
            holder.write_text(
                f"<body style='margin:0'><img src='{source}' style='width:960px;display:block'>",
                encoding="utf-8",
            )
            page.goto(holder.as_uri())
            page.locator("img").screenshot(path=folder / f"{name}.png")
        browser.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
