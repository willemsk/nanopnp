"""Write the index of each record folder and the review register, for the documentation site.

Reads the Markdown files of ``records/plans/`` (``current.md`` and the phase, standalone and session
folders, without a helper's ``*-handoff.md``),
``records/code_reviews/`` and ``records/design/reviews/``:
each file's title (its first ``#`` heading) and its own status line, which is the first bold
``**Status: …**`` span of a plan, the dated header line under a code review's title, and the
first body line of a design review (which carries no status line). Renders one index per folder,
listing the files in name order with their status lines (the plans index adds one section per
subfolder, the highest phase first, then Standalone packages and Sessions). Reads too each item
of the review register, a file of ``records/project/review/``, and renders the register as one page:
the table of every item, then every item in full. No record changes, and a re-run on the same
files renders the same pages.

The pages are built with the site and never committed (§8.2.67 BQ6): ``docs/scripts/generate.py``
calls ``render``, and ``uv run .claude/scripts/index_records.py`` writes them to
``docs/_generated/project/`` for a local read.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

from nanopnp_dev.findings import ITEM_ID, item_order

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs/_generated/project"
REVIEW = ROOT / "records/project/review"
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
LINK = re.compile(r"(!?\[[^\]]*\])\(([^)\s]+)((?:\s+\"[^\"]*\")?)\)")
CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)
ITEM_FILE = re.compile(rf"^({ITEM_ID})\.md$")

STATUS = re.compile(r"\*\*Status:\s*(.*?)\*\*", re.DOTALL)
HEADING = re.compile(r"^#\s+(.*)$", re.MULTILINE)
LIMIT = 220

FOLDERS: dict[str, tuple[str, str, str]] = {
    "records/plans": (
        "plans.md",
        "The plans",
        "Planning, not requirements: `SPECIFICATION.md` governs. `current.md` is the live "
        "navigation; every other file is a record, in the folder of its phase, in "
        "`standalone/` or in `sessions/`. "
        "Each line quotes the file's own status line.",
    ),
    "records/code_reviews": (
        "code-reviews.md",
        "The code reviews",
        "One report per review: numbered in order up to the last serial one, then named after "
        "its package or pull request (SPECIFICATION.md §8.4.6). Each line "
        "quotes the report's own header line: date, commit, scope, focus and status.",
    ),
    "records/design/reviews": (
        "design-reviews.md",
        "The design reviews",
        "The author's verdicts and the GUI reviewer's findings on each design round of the "
        "workbench (`docs/design/workbench.md`). Each line quotes the review's first sentence.",
    ),
}


def _title(text: str, path: Path) -> str:
    match = HEADING.search(text)
    return match.group(1).strip() if match else path.stem


def _first_paragraph(text: str) -> str:
    """Return the first paragraph after the title that is not front matter or a heading."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((i + 1 for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
    for index in range(start, len(lines)):
        stripped = lines[index].strip()
        if stripped and not stripped.startswith("#"):
            paragraph = []
            for line in lines[index:]:
                if not line.strip():
                    break
                paragraph.append(line.strip())
            return " ".join(paragraph)
    return ""


def _clip(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= LIMIT else text[: LIMIT - 1].rstrip() + "…"


def _status(folder: str, text: str) -> str:
    if folder == "records/plans":
        match = STATUS.search(text)
        return (_clip(match.group(1)) if match else "") or "no status line"
    return _clip(_first_paragraph(text)) or "no status line"


def _escape(text: str) -> str:
    return text.replace("|", "\\|")


def _rebase(text: str, link: str) -> str:
    """Point the relative links of a quoted status line at the file they were written in."""
    directory = link.rpartition("/")[0]

    def fix(match: re.Match[str]) -> str:
        target = match.group(1)
        if re.match(r"[a-z]+:", target):
            return match.group(0)
        if target.startswith("#"):
            return f"]({link}{target})"
        return f"]({directory}/{target})" if directory else match.group(0)

    return re.sub(r"\]\(([^)\s]+)\)", fix, text)


def _files(directory: Path) -> list[Path]:
    plans = directory.is_relative_to(ROOT / "records/plans")
    return [
        p
        for p in sorted(directory.glob("*.md"))
        if p.name != "index.md" and not (plans and p.name.endswith("-handoff.md"))
    ]


def _relative(target: Path, start: Path) -> str:
    common = 0
    while common < min(len(target.parts), len(start.parts)) and (
        target.parts[common] == start.parts[common]
    ):
        common += 1
    up = [".."] * (len(start.parts) - common)
    return "/".join([*up, *target.parts[common:]]) or "."


def _from_output(path: Path) -> str:
    return _relative(path, OUTPUT)


def index(folder: str) -> str:
    """Return the index of ``folder`` as Markdown, its links written from ``OUTPUT``."""
    _, title, intro = FOLDERS[folder]
    lines = [
        f"# {title}",
        "",
        intro,
        "",
        "Written by `.claude/scripts/index_records.py` from the tree this site was built from.",
        "",
    ]
    base = ROOT / folder
    sections: list[tuple[str | None, list[Path]]] = [(None, _files(base))]
    if folder == "records/plans":
        phases = sorted(
            (d for d in base.glob("phase-*") if d.is_dir()),
            key=lambda d: int(d.name.split("-")[1]),
            reverse=True,
        )
        sections += [(f"Phase {d.name.split('-')[1]}", _files(d)) for d in phases]
        if standalone := _files(base / "standalone"):
            sections.append(("Standalone packages", standalone))
        sections.append(("Sessions", _files(base / "sessions")))
    for heading, paths in sections:
        if heading:
            lines += ["", f"## {heading}", ""]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            link = _from_output(path)
            status = _escape(_rebase(_status(folder, text), link))
            lines.append(f"- [{_escape(_title(text, path))}]({link}): {status}")
    return "\n".join(lines) + "\n"


def _item_links(text: str) -> str:
    # An item's links are written from its file; the register's page is in OUTPUT.

    def replace(match: re.Match[str]) -> str:
        label, target, title = match.groups()
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            return match.group(0)
        path, _, anchor = target.partition("#")
        if item := ITEM_FILE.match(path):
            return f"{label}(#{item.group(1)}{title})"
        moved = _relative((REVIEW / path).resolve(), OUTPUT)
        return f"{label}({moved}{'#' + anchor if anchor else ''}{title})"

    spans: list[str] = []

    def mask(match: re.Match[str]) -> str:
        spans.append(match.group(0))
        return f"\0{len(spans) - 1}\0"

    masked = LINK.sub(replace, CODE.sub(mask, text))
    return re.sub(r"\0(\d+)\0", lambda match: spans[int(match.group(1))], masked)


def register() -> str:
    """Return the review register as one page: the table of every item, then each in full."""
    rows: list[str] = []
    sections: list[str] = []
    statuses: dict[str, int] = {}
    for path in sorted(REVIEW.glob("REV-*.md"), key=lambda path: item_order(path.stem)):
        text = path.read_text(encoding="utf-8")
        match = FRONT_MATTER.match(text)
        if match is None:
            raise SystemExit(f"{path.relative_to(ROOT)}: no front matter")
        item = yaml.safe_load(match.group(1))
        name, title = item["id"], item["title"]
        statuses[item["status"]] = statuses.get(item["status"], 0) + 1
        ruling = _item_links(item["ruling"])
        finding = f"[{_escape(title)}](#{name})"
        rows.append(
            f"| {name} | {item['area']} | {item['severity']} | {item['status']} | {ruling} "
            f"| {finding} |"
        )
        body = text[match.end() :].strip().splitlines()
        heading = body[0].removeprefix("# ") if body and body[0].startswith("# ") else name
        sections += [f"### {heading} {{#{name}}}", *_item_links("\n".join(body[1:])).splitlines()]
        sections.append("")
    counts = "; ".join(f"{status} {count}" for status, count in sorted(statuses.items()))
    lines = [
        "# Review register",
        "",
        "Every item a work package's implementation or review left open, open or closed, one row "
        "each, then each item in full (§8.2.8 H12; §8.2.67 BQ5). Each item is a file of "
        f"[`records/project/review/`]({_from_output(REVIEW)}/), and "
        f"[the review findings]({_from_output(ROOT / 'records/project/review-findings.md')}) say "
        "what its fields mean. Written by `.claude/scripts/index_records.py` from the tree this "
        "site was built from.",
        "",
        f"Items: {len(rows)}. By status: {counts}.",
        "",
        "| ID | Area | Severity | Status | Ruling | Finding |",
        "|---|---|---|---|---|---|",
        *rows,
        "",
        "## Items",
        "",
        *sections,
    ]
    return "\n".join(lines).rstrip() + "\n"


def render() -> dict[Path, str]:
    """Return each page by the path it is written to: the three indexes and the register."""
    pages = {OUTPUT / name: index(folder) for folder, (name, _, _) in FOLDERS.items()}
    return pages | {OUTPUT / "review-register.md": register()}


def main() -> int:
    """Write the pages for a local read and return the process exit status."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for path, text in render().items():
        path.write_text(text, encoding="utf-8")
        count = sum(1 for line in text.splitlines() if line.startswith(("- [", "| REV-")))
        sys.stdout.write(f"{path.relative_to(ROOT).as_posix()}: {count} lines\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
