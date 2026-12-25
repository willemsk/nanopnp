"""Generate ``report-illustrated.md`` and ``pages/slides.html``.

Run from the repository's root::

    uv run --frozen python <report-out>/scripts/build.py

The report comes from ``report.md`` and the deck from ``deck.md``, at the commits that
``sources.py`` names. No sentence is written here but the illustrated report's first line and the
deck's search tag, which ``build.md`` quotes.
"""

from __future__ import annotations

import sys

from slides import deck, placed
from sources import REPORT_OUT
from texts import built, caption_name, report

GENERATED = (
    "*Generated from [report.md](report.md) by `scripts/build.py`; edit that file, not this one.*"
)

TITLE = "nanopnp: the future-directions spikes"
SEARCH = (
    "Slides on nanopnp's future-directions spikes: for each one the problem, the proposed "
    "solution, the results and the conclusion, with drawings and figures. Page sideways with the "
    "arrow keys or the two buttons, press N for a slide's notes and T for its text alternative."
)


def illustrated() -> str:
    """Return the report with each built figure's image one line above its caption."""
    ready = set(built())
    lines = [GENERATED]
    quoted = False
    for line in report().splitlines():
        if line.startswith("> ") and not quoted:
            name = caption_name(line[2:])
            if name in ready:
                lines.append(f"![{name}](figures/{name}.png)")
        quoted = line.startswith(">")
        lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> None:
    """Write the illustrated report and the deck."""
    content = illustrated()
    (REPORT_OUT / "report-illustrated.md").write_text(content, encoding="utf-8")
    sys.stdout.write(f"report-illustrated.md: {len(content)} characters\n")
    slides = placed()
    made = deck(TITLE, SEARCH, slides)
    (REPORT_OUT / "pages" / "slides.html").write_text(made, encoding="utf-8")
    sys.stdout.write(f"slides.html: {len(slides)} slides\n")


if __name__ == "__main__":
    main()
