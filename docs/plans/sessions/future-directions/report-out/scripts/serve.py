"""A local static server and a browser for the export and the tests, both of them headless."""

from __future__ import annotations

import functools
import http.server
import os
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Browser, sync_playwright
from sources import REPORT_OUT

CHROMIUM = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium")
"""The browser's path; without one there, Playwright's own is used."""

PAGES = Path(os.environ.get("PAGES", REPORT_OUT / "pages"))
"""The folder that is served: the deck's own, or a copy that holds another ``slides.html``."""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_: object) -> None:
        pass


@contextmanager
def served(folder: Path = PAGES) -> Iterator[str]:
    """Serve a folder on a free local port and give its address."""
    handler = functools.partial(_Quiet, directory=str(folder))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{server.server_port}"
        server.shutdown()


@contextmanager
def browser() -> Iterator[Browser]:
    """Give a headless Chromium whose text is drawn the same way on every machine."""
    with sync_playwright() as play:
        path = CHROMIUM if Path(CHROMIUM).exists() else None
        opened = play.chromium.launch(
            executable_path=path, args=["--font-render-hinting=none", "--disable-lcd-text"]
        )
        yield opened
        opened.close()
