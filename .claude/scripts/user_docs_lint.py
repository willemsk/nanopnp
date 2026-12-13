"""Check direct user-facing Markdown against `.claude/rules/user-docs.md`."""

from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

USER_DOC_GLOBS = (
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "docs/index.md",
    "docs/getting-started.md",
    "docs/guide/*.md",
    "docs/guide/**/*.md",
    "docs/examples/*.md",
    "docs/reference/*.md",
    "docs/model/*.md",
    "docs/project/index.md",
    "docs/project/contributing.md",
    "docs/project/citing.md",
    "docs/project/licence.md",
    "examples/*/README.md",
    "notebooks/*/README.md",
)

# Files where specification identifiers are intentionally explained or mapped.
ALLOW_INTERNAL_IDS = frozenset({"docs/model/index.md", "CONTRIBUTING.md"})

# MkDocs pages that intentionally document `$...$` KaTeX strings for the workbench UI.
ALLOW_DOLLAR_MATH = frozenset({"docs/guide/plugins.md"})

FENCED_CODE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE = re.compile(r"`[^`\n]*`")
LINK_TARGET = re.compile(r"\]\([^)]+\)")
HTML_TAG = re.compile(r"<[^>]+>")
URL = re.compile(r"https?://[^\s)>]+")
PAPER_TITLE = re.compile(r"Accurate modeling of a biological nanopore")

INTERNAL_ID = re.compile(
    r"\b(?:FR|QR|CON|PHY|NUM|VER|VAL|REV|RUL)-\d+\b|\bWP\d+(?:\.\d+)?\b|§\s*8\.\d+"
)

US_SPELLING = re.compile(
    r"\b(?:"
    r"modeling|idealized|stabilization|stabilize|stabilized|"
    r"color|colors|colored|coloring|"
    r"analyze|analyzing|analyzed|"
    r"center|centered|centering|"
    r"factorization|factorize|"
    r"visualize|visualizing|visualization|"
    r"behavior|behaviors|"
    r"parameterize|parameterized|"
    r"optimize|optimized|optimization|"
    r"parallelize|parallelized"
    r")\b",
    re.IGNORECASE,
)

DOLLAR_MATH = re.compile(r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$")


def _preserve_newlines(match: re.Match[str]) -> str:
    return re.sub(r"[^\n]", " ", match.group(0))


def _mask_non_prose(text: str) -> str:
    masked = FENCED_CODE.sub(_preserve_newlines, text)
    masked = INLINE_CODE.sub(_preserve_newlines, masked)
    masked = LINK_TARGET.sub("]()", masked)
    masked = HTML_TAG.sub(_preserve_newlines, masked)
    masked = URL.sub(_preserve_newlines, masked)
    return PAPER_TITLE.sub(_preserve_newlines, masked)


def _is_user_doc(relpath: str) -> bool:
    return any(fnmatch.fnmatch(relpath, pattern) for pattern in USER_DOC_GLOBS)


def user_doc_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z", "*.md"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return sorted(
        name
        for name in result.stdout.split("\0")
        if name and _is_user_doc(name) and (ROOT / name).is_file()
    )


def check_file(relpath: str) -> list[str]:
    text = (ROOT / relpath).read_text(encoding="utf-8")
    masked = _mask_non_prose(text)
    findings: list[str] = []
    check_ids = relpath not in ALLOW_INTERNAL_IDS
    check_math = relpath.startswith("docs/") and relpath not in ALLOW_DOLLAR_MATH
    for lineno, line in enumerate(masked.splitlines(), start=1):
        if check_ids:
            for match in INTERNAL_ID.finditer(line):
                findings.append(f"{relpath}:{lineno} internal-id `{match.group(0)}`")
        for match in US_SPELLING.finditer(line):
            findings.append(f"{relpath}:{lineno} us-spelling `{match.group(0)}`")
        if check_math:
            for match in DOLLAR_MATH.finditer(line):
                findings.append(f"{relpath}:{lineno} mkdocs-dollar-math `{match.group(0)}`")
    return findings


def main() -> int:
    files = user_doc_files()
    findings: list[str] = []
    for relpath in files:
        findings.extend(check_file(relpath))
    print("# User-facing Markdown style check\n")
    print(f"Files checked: {len(files)}. Findings: {len(findings)}.")
    if findings:
        print("\n## Findings\n")
        for item in findings:
            print(f"- {item}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
