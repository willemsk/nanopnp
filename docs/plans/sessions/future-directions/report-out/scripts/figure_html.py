"""The HTML of what a slide shows beside its words: a figure, a text alternative and the notes."""

from __future__ import annotations

import html
import json
from typing import Any

from texts import inline


def figure(name: str, alternative: str, caption: str = "", **data: Any) -> str:  # noqa: ANN401
    """Return a figure's place on a slide, with its text alternative in a panel.

    ``alternative`` and ``caption`` are Markdown. ``data`` gives the drawing's width, height and
    type size, and the state it opens in.
    """
    given = ""
    for key, value in data.items():
        text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        given += f' data-{key}="{html.escape(text)}"'
    said = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
    return (
        f'<figure class="figure" data-figure="{name}"{given}>\n'
        '<div class="controls"></div><div class="drawing"></div>'
        f"{said}\n{panel('alternative', 'Text alternative', inline(alternative))}\n</figure>"
    )


def panel(kind: str, name: str, *words: str) -> str:
    """Return a panel that a click or a key opens over the slide.

    ``kind`` is ``notes`` or ``alternative``; ``words`` are its paragraphs in HTML. The
    rows of a figure's tables are put under its alternative by the browser.
    """
    rows = '<div class="rows"></div>' if kind == "alternative" else ""
    return (
        f'<details class="{kind}"><summary>{name}</summary>'
        f'<div class="panel" tabindex="0" role="region" aria-label="{name}">'
        f"{''.join(f'<p>{each}</p>' for each in words)}{rows}</div></details>"
    )
