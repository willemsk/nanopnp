"""Check direct user-facing Markdown against `.claude/rules/user-docs.md`."""

from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# `fnmatch` lets `*` cross `/`, so `docs/guide/*.md` covers nested files under `docs/guide/`.
USER_DOC_GLOBS = (
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "docs/index.md",
    "docs/getting-started.md",
    "docs/guide/*.md",
    "docs/examples/*.md",
    "docs/explore/*.md",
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
# The explainers' figures read each equation's link by its clause, so there an identifier may be the
# whole text of a link into the rendered specification.
CLAUSE_LINK_PAGES = "docs/explore/"
CLAUSE_LINK = re.compile(r"\[(?:PHY|NUM)-\d+\](?=\s*\(\.\./_generated/model/specification/)")
# Only the published citation line directly under each bibliography entry heading stays verbatim.
BIB_CITATION_PATH = "docs/reference/bibliography.md"
BIB_CITATION_LINE = re.compile(r"^(### `[^`\n]+`\n\n)([^\n]+)$", re.MULTILINE)

FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)([^\n]+?)(?<!`)\1(?!`)")
LINK_TARGET = re.compile(r"\]\(([^)]+)\)")
REF_LINK_DEF = re.compile(
    r"^ {0,3}\[(?!\^)([^\]\n]*[^\]\s][^\]\n]*)\]:[ \t]+(<[^>\n]+>|[^ \t\n]+)"
    r"(?:[ \t]+(?:\"[^\n\"]*\"|'[^\n']*'|\([^\n()]*\)))?[ \t]*$",
    re.MULTILINE,
)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
HTML_TAG = re.compile(
    r"</?[A-Za-z][A-Za-z0-9-]*"
    r"(?:\s+[A-Za-z_:][-A-Za-z0-9_:.]*(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'=<>`]+))?)*"
    r"\s*/?>"
)
URL = re.compile(r"https?://[^\s)>]+")
PAPER_TITLE = re.compile(r"Accurate modeling of a biological nanopore")

INTERNAL_ID = re.compile(
    r"\b(?:FR|QR|CON|PHY|NUM|VER|VAL|WB)-\d+\b"
    r"|\b(?:REV|RUL)-[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*\b"
    r"|\bWP\d+(?:\.\d+)?\b"
    r"|§\s*8\.\d+(?:\.\d+)*"
)

US_SPELLING = re.compile(
    r"\b(?:"
    r"modeling|modeled|idealized|stabilization|stabilize|stabilized|stabilizing|"
    r"color|colors|colored|coloring|"
    r"analyze|analyzing|analyzed|"
    r"center|centers|centered|centering|"
    r"neighbor|neighbors|neighboring|"
    r"normalize|normalized|normalizing|"
    r"discretize|discretized|discretizing|"
    r"serialize|serialized|serializing|"
    r"initialize|initialized|initializing|"
    r"factorization|factorize|"
    r"visualize|visualizing|visualization|"
    r"behavior|behaviors|"
    r"parameterize|parameterized|"
    r"optimize|optimized|optimization|"
    r"parallelize|parallelized"
    r")\b",
    re.IGNORECASE,
)

DOLLAR_MATH = re.compile(r"(?<!\\)\$\$[^$\n]+\$\$|(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$")
DISPLAY_MATH_FENCE = re.compile(r"^\s*\$\$\s*$")


def _preserve_newlines(match: re.Match[str]) -> str:
    return re.sub(r"[^\n]", " ", match.group(0))


def _mask_link_target(match: re.Match[str]) -> str:
    return "](" + re.sub(r"[^\n]", " ", match.group(1)) + ")"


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
            # CommonMark: backtick fence info strings cannot contain backticks.
            if token[0] == "`" and "`" in info:
                out.append(line)
                continue
            fence_char = token[0]
            fence_len = len(token)
            out.append(" " * len(stripped) + ending)
            continue
        out.append(line)
    return "".join(out)


def _mask_ref_link_def(match: re.Match[str]) -> str:
    if "`" in match.group(2).strip("<>"):
        return match.group(0)
    return _preserve_newlines(match)


def _bibliography_citation_lines(text: str) -> frozenset[int]:
    fenced_masked = _mask_fenced_code(text)
    return frozenset(
        fenced_masked.count("\n", 0, match.start(2)) + 1
        for match in BIB_CITATION_LINE.finditer(fenced_masked)
    )


def _mask_non_prose(text: str) -> str:
    masked = _mask_fenced_code(text)
    masked = REF_LINK_DEF.sub(_mask_ref_link_def, masked)
    masked = INLINE_CODE.sub(_preserve_newlines, masked)
    masked = LINK_TARGET.sub(_mask_link_target, masked)
    masked = HTML_COMMENT.sub(_preserve_newlines, masked)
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
    if relpath.startswith(CLAUSE_LINK_PAGES):
        text = CLAUSE_LINK.sub(_preserve_newlines, text)
    masked = _mask_non_prose(text)
    exempt_spelling_lines = (
        _bibliography_citation_lines(text) if relpath == BIB_CITATION_PATH else frozenset()
    )
    findings: list[str] = []
    check_ids = relpath not in ALLOW_INTERNAL_IDS
    check_math = relpath.startswith("docs/")
    for lineno, line in enumerate(masked.splitlines(), start=1):
        if check_ids:
            findings.extend(
                f"{relpath}:{lineno} internal-id `{match.group(0)}`"
                for match in INTERNAL_ID.finditer(line)
            )
        if lineno not in exempt_spelling_lines:
            findings.extend(
                f"{relpath}:{lineno} us-spelling `{match.group(0)}`"
                for match in US_SPELLING.finditer(line)
            )
        if check_math:
            findings.extend(
                f"{relpath}:{lineno} mkdocs-dollar-math `{match.group(0)}`"
                for match in DOLLAR_MATH.finditer(line)
            )
            if DISPLAY_MATH_FENCE.match(line):
                findings.append(f"{relpath}:{lineno} mkdocs-dollar-math `$$`")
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
