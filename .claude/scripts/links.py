"""Check every relative link of every tracked Markdown file (SPECIFICATION.md §7.6; §8.2.36 AL28).

Reads ``git ls-files '*.md'``, less the attachments of ``records/code_reviews/CODE_REVIEW_039/``,
which copy links from other folders; writes a Markdown report to standard output: the count of
relative links, then every broken one as ``file:line target``, then, with ``--anchors``, every
anchor that names a heading the target file does not have, an in-page link's among them. A link is
relative when it has no scheme and does not start with ``#``, or with ``?`` on an explainer's page,
where it leads to a state of the figure (``docs/scripts/explainers.py check`` reads those). Code
spans and fenced blocks are masked first, as ``docs/scripts/generate.py`` masks them, so an
``a[i](x)`` in code is not a link.
A link into ``docs/_generated/`` resolves only after ``docs/scripts/generate.py`` has run, as CI
runs it. The broken links of ``KNOWN`` are records and pass. The exit status is 1 when any other
path is broken.

Run it as ``uv run .claude/scripts/links.py [--anchors]``.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ATTACHMENTS = "records/code_reviews/CODE_REVIEW_039/"
LINK = re.compile(r"(!?\[[^\]]*\])\((<[^>\n]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
REF_DEF = re.compile(
    r"^ {0,3}\[(?!\^)([^\]\n]*[^\]\s][^\]\n]*)\]:[ \t]+(<[^>\n]+>|[^ \t\n]+)"
    r"(?:[ \t]+(?:\"[^\n\"]*\"|'[^\n']*'|\([^\n()]*\)))?[ \t]*$",
    re.MULTILINE,
)
FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)([^\n]+?)(?<!`)\1(?!`)")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:")
HEADING = re.compile(r"^(#+)\s+(.*?)\s*#*\s*$")
EXPLICIT = re.compile(r"\{#([^}\s]+)\}\s*$")
# A record keeps a link as it was written; the first two never resolved, and the rest name a test
# file that WP8.30 moved into its subpackage's folder (RUL-8.30-5), which `git show` finds at the
# record's commit.
KNOWN = frozenset(
    {
        ("records/code_reviews/CODE_REVIEW_013.md", "specification/index.md"),
        (
            "records/plans/phase-4/wp52-specification-and-plans-split.md",
            "../../history/index.md",
        ),
        ("records/code_reviews/CODE_REVIEW_007.md", "../../tests/tier2/test_pnp_benchmarks.py#L17"),
        ("records/code_reviews/CODE_REVIEW_008.md", "../../tests/tier1/test_ngsolve_traps.py"),
        (
            "records/plans/phase-3/wp34-phase-3-close.md",
            "../../../tests/tier1/test_validation_identity.py",
        ),
        (
            "records/plans/phase-6/wp6.17-the-installed-packages.md",
            "../../../tests/tier2/test_installed_package.py",
        ),
    }
)


def _slug(heading: str) -> str:
    """Return the anchor MkDocs' ``toc`` extension gives a heading (Python-Markdown's slugify)."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def _anchors(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = HEADING.match(line)
        if not match:
            continue
        explicit = EXPLICIT.search(match.group(2))
        if explicit:
            anchors.add(explicit.group(1).lower())
            continue
        slug = _slug(match.group(2))
        n = counts.get(slug, 0)
        counts[slug] = n + 1
        anchors.add(slug if n == 0 else f"{slug}_{n}")
    return anchors


def markdown_files() -> list[str]:
    """Return every tracked Markdown file the check reads, relative to the root."""
    result = subprocess.run(
        ["git", "ls-files", "-z", "*.md"], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return sorted(
        name
        for name in result.stdout.split("\0")
        if name and not name.startswith(ATTACHMENTS) and (ROOT / name).is_file()
    )


def _mask_fenced_code(text: str) -> str:
    out: list[str] = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines(keepends=True):
        stripped = line.rstrip("\r\n")
        ending = line[len(stripped) :]
        if fence_char:
            out.append(" " * len(stripped) + ending)
            close = stripped.strip()
            if len(close) >= fence_len and set(close) == {fence_char}:
                fence_char = ""
                fence_len = 0
            continue
        match = FENCE_OPEN.match(stripped)
        if match:
            token = match.group(1)
            info = stripped[match.end() :]
            if token[0] == "`" and "`" in info:
                out.append(line)
                continue
            fence_char = token[0]
            fence_len = len(token)
            out.append(" " * len(stripped) + ending)
            continue
        out.append(line)
    return "".join(out)


def _mask_inline_code(text: str) -> str:
    return INLINE_CODE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def _explains(page: Path) -> bool:
    studies = ROOT / "docs" / "explainers"
    return page.parent == ROOT / "docs" / "explore" and (studies / f"{page.stem}.yaml").is_file()


def main(argv: list[str] | None = None) -> int:
    """Print the link report and return 1 when a relative link's path does not exist."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--anchors", action="store_true", help="also check #anchors")
    arguments = parser.parse_args(argv)
    total = 0
    broken: list[str] = []
    known = 0
    bad_anchor: list[str] = []
    anchor_cache: dict[Path, set[str]] = {}
    for name in markdown_files():
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        fenced_masked = _mask_fenced_code(text)
        code_masked = _mask_inline_code(fenced_masked)
        ref_matches = [
            (match.start(), match.group(2).strip("<>"))
            for match in REF_DEF.finditer(fenced_masked)
            if "`" not in match.group(2).strip("<>")
        ]
        matches = [
            (match.start(), match.group(2).strip("<>")) for match in LINK.finditer(code_masked)
        ] + ref_matches
        for start, target in sorted(matches):
            if SCHEME.match(target):
                continue
            # An in-page link is no relative link, and its file is its own.
            in_page = target.startswith("#") or (target.startswith("?") and _explains(path))
            total += not in_page
            line = text.count("\n", 0, start) + 1
            target_path, _, anchor = target.partition("#")
            resolved = path if in_page else (path.parent / target_path).resolve()
            if not resolved.exists():
                if (name, target) in KNOWN:
                    known += 1
                else:
                    broken.append(f"{name}:{line} `{target}`")
                continue
            if arguments.anchors and anchor and resolved.suffix == ".md":
                if resolved not in anchor_cache:
                    anchor_cache[resolved] = _anchors(resolved)
                if anchor.lower() not in anchor_cache[resolved]:
                    bad_anchor.append(f"{name}:{line} `{target}`")
    print("# Relative links of the tracked Markdown")
    print()
    print(f"Relative links: {total}. Broken paths: {len(broken)}, and {known} known.")
    print()
    print("## Broken paths")
    print()
    for item in broken:
        print(f"- {item}")
    if arguments.anchors:
        print()
        print(f"## Anchors naming no heading ({len(bad_anchor)})")
        print()
        for item in bad_anchor:
            print(f"- {item}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
