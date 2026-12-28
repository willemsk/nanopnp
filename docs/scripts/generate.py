"""Write the generated pages of the documentation site into ``docs/_generated/``.

Run before every build, and never committed (WP16 D4, D5)::

    uv run docs/scripts/generate.py && uv run mkdocs build --strict -f mkdocs.generated.yml

It writes the navigation too: ``mkdocs.generated.yml``, ignored, is ``mkdocs.yml`` with the
knowledge base's and the specification's navigation read from each folder's full listing, which
every build reads. ``mkdocs.yml`` is not written: a phase's close brings it up to date
(``.github/scripts/fold_notes.py``; ``SPECIFICATION.md`` section 8.2.67 BQ9).

Eight kinds of file, all derived:

- **The model.** ``SPECIFICATION.md``, the ``specification/`` bundle and the ``knowledge/``
  bundle, copied verbatim, but that each folder's ``index.md`` gains a line for each file it does
  not list yet (:func:`nanopnp.validation.okf.listing`). The model is documented by rendering
  its normative records, never by restating their equations (``SPECIFICATION.md`` section 8.1):
  restated summaries of this model drift and get copied wrong.
- **The workbench's design.** ``docs/design/workbench.md``, with its glossary's pointer replaced by
  the table of :data:`nanopnp.gui.web.glossary.GLOSSARY`, where each meaning is written once.
- **The examples.** Each ``examples/NN-slug/README.md``, so the site shows the exact
  text whose tagged commands VER-46 executes.
- **The release notes.** ``CHANGELOG.md``, copied verbatim, as the versions it records are the
  git tags themselves (``SPECIFICATION.md`` section 2.7, Versioning), with the notes of
  ``changelog.d/`` not yet folded shown in place, as ``.github/scripts/fold_notes.py`` would fold
  them; and ``knowledge/log.md`` with the notes of ``knowledge/log.d/``, which are not copied.
- **The references.** The case-file, field-document, command-line, exit-code, API and terms
  pages, rendered from the live objects by :mod:`nanopnp.cli.reference`.
- **The case schema and bibliography.** ``reference/case.schema.json``, the case document's JSON
  Schema (VER-76), and ``reference/references.bib``, copied from ``bibliography/references.bib``.
- **The modularity measurements.** The numbers the modularity report quotes, measured
  on this tree by :func:`nanopnp.validation.modularity.render_measurements` (WP35 D1).
- **The architecture.** ``project/architecture.md``, each subpackage's modules, stages and
  import edges against section 5.1's module table, by ``docs/scripts/architecture.py``.
- **The records' pages.** The two decisions pages, by ``.claude/scripts/decisions.py``, and the
  review register and the indexes of the plans, code reviews and design reviews, by
  ``.claude/scripts/index_records.py``, each rendered from the tree and never committed.
- **What the explainers' figures are drawn with.** KaTeX as ``web/vendor/`` keeps it, the figures'
  Inter with its licence, and the palettes of :mod:`nanopnp.plot.style` as CSS variables, all in
  ``explainers/``. ``docs/scripts/explainers.py fetch`` adds the maps after this script has run.

Only links are touched in the copies. A relative link to another copied page is
pointed at its copy, and one to any other repository file is pointed at the file on
GitHub, so that the strict build proves every link resolves. This is a separate step
rather than an MkDocs hook so that the configuration stays readable by Zensical
(``knowledge/07-software-stack/13-documentation-tooling-mkdocs-material.md``).
"""

from __future__ import annotations

import importlib.util
import json
import logging
import re
import shutil
import sys
from dataclasses import fields
from pathlib import Path
from types import ModuleType
from typing import Any

from architecture import render as render_architecture

from nanopnp.cli.reference import (
    render_api_reference,
    render_case_reference,
    render_cli_reference,
    render_exit_codes,
    render_field_reference,
    render_terms_reference,
)
from nanopnp.gui.web.glossary import MARKER, markdown_table
from nanopnp.io.case_paths import case_json_schema
from nanopnp.physics.steric import STERIC_MODELS
from nanopnp.plot.style import PALETTES
from nanopnp.post.outputs import OUTPUTS
from nanopnp.validation.ledger import read_ledger
from nanopnp.validation.modularity import render_measurements
from nanopnp.validation.okf import complete_index, listed_folders, site_navigation

logger = logging.getLogger("generate")

ROOT = Path(__file__).resolve().parents[2]
"""The repository root."""

OUTPUT = ROOT / "docs" / "_generated"
"""Where every generated page goes; gitignored."""

REPOSITORY = "https://github.com/willemsk/nanopnp/blob/main"
"""Where a link to a repository file that is not on the site is pointed."""

LINK = re.compile(r"(!?\[[^\]]*\])\((<[^>\n]+>|[^)\s]+)(\s+\"[^\"]*\")?\)")
"""An inline Markdown link or image, capturing its text, target, and optional title."""

REF_DEF = re.compile(
    r"^( {0,3}\[(?!\^)([^\]\n]*[^\]\s][^\]\n]*)\]:[ \t]+)(<[^>\n]+>|[^ \t\n]+)"
    r"([ \t]+(?:\"[^\n\"]*\"|'[^\n']*'|\([^\n()]*\)))?[ \t]*$",
    re.MULTILINE,
)
"""A CommonMark reference-style link definition, capturing prefix, label, target, and title."""

REGISTERS = ("modularity.md", "modularity-findings.md")
"""The project pages copied so that their links into the plans and reviews reach the repository."""

RECORD_SCRIPTS = ("decisions.py", "index_records.py")
"""The scripts of ``.claude/scripts/`` whose ``render`` gives the records' pages."""

DESIGN = ROOT / "docs" / "design" / "workbench.md"
"""The workbench's design, whose copy gains the glossary's table at its pointer."""

FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
"""Opening delimiter of a CommonMark fenced code block."""

INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)([^\n]+?)(?<!`)\1(?!`)")
"""An inline code span, whose text is shown verbatim, never a link."""


def _copies() -> dict[Path, Path]:
    """Return ``{source: destination}`` for every page copied verbatim."""
    pages = {
        ROOT / "SPECIFICATION.md": OUTPUT / "model" / "specification.md",
        ROOT / "CHANGELOG.md": OUTPUT / "project" / "changelog.md",
    }
    bundle = ROOT / "knowledge"
    for source in sorted(bundle.rglob("*.md")):
        # The log's notes are shown in the log's copy, not as pages of their own.
        if source.relative_to(bundle).parts[0] != "log.d":
            pages[source] = OUTPUT / "model" / "knowledge" / source.relative_to(bundle)
    specification = ROOT / "specification"
    for source in sorted(specification.rglob("*.md")):
        pages[source] = OUTPUT / "model" / "specification" / source.relative_to(specification)
    # model/specification.md is already served at model/specification/, and MkDocs would let
    # the bundle's index overwrite it there without a warning.
    pages[specification / "index.md"] = OUTPUT / "model" / "specification" / "contents.md"
    for source in sorted((ROOT / "examples").glob("*/README.md")):
        pages[source] = OUTPUT / "examples" / f"{source.parent.name}.md"
    # The registers link into plans/ and code_reviews/, which the site leaves out, so their copies
    # point those links at the repository (mkdocs.yml's exclude_docs names the sources).
    for name in REGISTERS:
        pages[ROOT / "docs" / "project" / name] = OUTPUT / "project" / name
    pages[DESIGN] = OUTPUT / "design" / "workbench.md"
    # Published under a non-README filename so Material's navigation.indexes does not
    # treat it as the section index of Developer guides.
    pages[ROOT / "docs" / "sweeps" / "README.md"] = OUTPUT / "project" / "reference-sweep.md"
    return pages


def _with_glossary(text: str) -> str:
    """Return the workbench's design with the glossary's table in place of its pointer."""
    if MARKER not in text.splitlines():
        raise SystemExit(f"{DESIGN.relative_to(ROOT)}: no line {MARKER!r}")
    return text.replace(MARKER, markdown_table())


def _relative(target: Path, start: Path) -> str:
    """Return ``target`` relative to the directory ``start``, POSIX-style."""
    parts_target = target.parts
    parts_start = start.parts
    common = 0
    while (
        common < min(len(parts_target), len(parts_start))
        and parts_target[common] == parts_start[common]
    ):
        common += 1
    up = [".."] * (len(parts_start) - common)
    return "/".join([*up, *parts_target[common:]]) or "."


def _excluded() -> tuple[str, ...]:
    """Return the entries of mkdocs.yml's ``exclude_docs``, a folder's with its trailing slash."""
    text = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    block = re.search(r"^exclude_docs: \|\n((?:  .*\n)+)", text, re.MULTILINE)
    assert block is not None, "mkdocs.yml names no exclude_docs"
    return tuple(line.strip() for line in block.group(1).splitlines() if line.strip())


def _served(path: Path) -> bool:
    """Whether the site serves a file of ``docs/`` at its own path."""
    docs = ROOT / "docs"
    if not path.is_relative_to(docs) or path.is_relative_to(OUTPUT) or not path.is_file():
        return False
    relative = path.relative_to(docs).as_posix()
    return not any(
        relative.startswith(entry) if entry.endswith("/") else relative == entry
        for entry in _excluded()
    )


def _mask_fenced_blocks(text: str, spans: list[str]) -> str:
    out: list[str] = []
    block: list[str] = []
    fence_char = ""
    fence_len = 0

    def flush() -> None:
        raw = "".join(block)
        trailing = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
        spans.append(raw[: len(raw) - len(trailing)])
        out.append(f"\0{len(spans) - 1}\0{trailing}")

    for line in text.splitlines(keepends=True):
        stripped = line.rstrip("\r\n")
        if fence_char:
            block.append(line)
            close = stripped.strip()
            if len(close) >= fence_len and set(close) == {fence_char}:
                flush()
                block = []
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
            block = [line]
            continue
        out.append(line)
    if block:
        flush()
    return "".join(out)


def rewrite_links(text: str, source: Path, destination: Path, pages: dict[Path, Path]) -> str:
    """Point each relative link or reference definition of a copied page at the copy or GitHub."""

    def rewrite_target(target: str) -> str:
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            return target
        path, _, anchor = target.partition("#")
        resolved = (source.parent / path).resolve()
        suffix = f"#{anchor}" if anchor else ""
        if resolved in pages:
            return f"{_relative(pages[resolved], destination.parent)}{suffix}"
        if not resolved.exists():
            raise SystemExit(f"{source.relative_to(ROOT)}: broken link {target!r}")
        if _served(resolved):
            return f"{_relative(resolved, destination.parent)}{suffix}"
        return f"{REPOSITORY}/{resolved.relative_to(ROOT).as_posix()}{suffix}"

    def replace_inline(match: re.Match[str]) -> str:
        label, raw_target, title = match.group(1), match.group(2), match.group(3) or ""
        if raw_target.startswith("<") and raw_target.endswith(">"):
            rewritten = f"<{rewrite_target(raw_target[1:-1])}>"
        else:
            rewritten = rewrite_target(raw_target)
        return f"{label}({rewritten}{title})"

    def replace_ref(match: re.Match[str]) -> str:
        prefix, raw_target, title = match.group(1), match.group(3), match.group(4) or ""
        angled = raw_target.startswith("<") and raw_target.endswith(">")
        inner = raw_target[1:-1] if angled else raw_target
        if "`" in inner or "\0" in inner:
            return match.group(0)
        rewritten = rewrite_target(inner)
        return f"{prefix}{f'<{rewritten}>' if angled else rewritten}{title}"

    # Fenced blocks are masked before REF_DEF so literal definitions inside fences stay intact,
    # while inline code stays visible so prose lines with backtick targets are skipped rather than
    # replaced with null-byte placeholders. Inline code is then masked before LINK so ``a[i](x)``
    # is untouched while [`x`](y) keeps its code label whole.
    spans: list[str] = []

    def mask(match: re.Match[str]) -> str:
        spans.append(match.group(0))
        return f"\0{len(spans) - 1}\0"

    fenced_masked = _mask_fenced_blocks(text, spans)
    refs_rewritten = REF_DEF.sub(replace_ref, fenced_masked)
    inline_masked = INLINE_CODE.sub(mask, refs_rewritten)
    masked = LINK.sub(replace_inline, inline_masked)
    return re.sub(r"\0(\d+)\0", lambda match: spans[int(match.group(1))], masked)


def _load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # A dataclass looks its module up by name while the module runs.
    sys.modules.setdefault(path.stem, module)
    spec.loader.exec_module(module)
    return module


def _record_pages() -> dict[Path, str]:
    pages: dict[Path, str] = {}
    for name in RECORD_SCRIPTS:
        pages |= _load(ROOT / ".claude" / "scripts" / name).render()
    return pages


def _correction_files() -> str:
    """Return every shipped correction parameter file, verbatim, as one page."""
    lines = [
        "# Shipped correction parameter files",
        "",
        "Each file under `data/corrections/`, verbatim. They are the fitted parameters of the",
        "ePNP-NS corrections, with the provenance of every coefficient in its comments; see",
        "[Correction data files](../../reference/corrections.md) for how a case selects one.",
        "",
    ]
    for path in sorted((ROOT / "data" / "corrections").glob("*.yaml")):
        lines += [f"## `{path.stem}`", "", "```yaml", path.read_text(encoding="utf-8").rstrip()]
        lines += ["```", ""]
    return "\n".join(lines)


def _schema_with_registered_names() -> dict[str, Any]:
    """Return the case schema with the registered steric models and outputs as enums."""
    schema = case_json_schema()
    schema["$defs"]["Steric"]["properties"]["model"]["enum"] = list(STERIC_MODELS.options())
    schema["properties"]["outputs"]["items"]["enum"] = list(OUTPUTS.names())
    return schema


def _palettes_css() -> str:
    """Return the figures' colours as CSS variables, for the site's light and dark pages."""
    schemes = {"light": "default", "dark": "slate"}
    blocks = []
    for palette in PALETTES:
        held = {each.name: str(getattr(palette, each.name)) for each in fields(palette)}
        # The names of the theme and of its Matplotlib colour maps are no colours.
        lines = [
            f"  --np-{name.replace('_', '-')}: {value};"
            for name, value in held.items()
            if value.startswith("#")
        ]
        blocks.append(
            "\n".join([f'[data-md-color-scheme="{schemes[palette.name]}"] {{', *lines, "}"])
        )
    return "/* Written by docs/scripts/generate.py from nanopnp.plot.style. */\n" + "\n".join(
        blocks
    )


def _explainer_assets(folder: Path) -> None:
    """Copy what the explainers' figures need and MkDocs, which serves ``docs/`` alone, lacks."""
    shutil.copytree(
        ROOT / "web" / "vendor" / "katex",
        folder / "katex",
        ignore=shutil.ignore_patterns("*.md"),
    )
    shutil.copytree(ROOT / "docs" / "scripts" / "_figures" / "fonts", folder / "fonts")
    (folder / "palette.css").write_text(_palettes_css() + "\n", encoding="utf-8")


def main() -> int:
    """Regenerate ``docs/_generated/`` from scratch."""
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    pages = _copies()
    notes = _load(ROOT / ".github" / "scripts" / "fold_notes.py")
    folders = set(listed_folders(ROOT))
    for source, destination in pages.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        text = notes.preview(source, source.read_text(encoding="utf-8"))
        if source.parent in folders and source.name == "index.md":
            text = complete_index(source.parent, text)
        if source == DESIGN:
            text = _with_glossary(text)
        destination.write_text(rewrite_links(text, source, destination, pages), encoding="utf-8")
    rendered = {
        "reference/correction-files.md": _correction_files(),
        "reference/case-file.md": render_case_reference(),
        "reference/field-document.md": render_field_reference(),
        "reference/cli.md": render_cli_reference(),
        "reference/exit-codes.md": render_exit_codes(),
        "reference/api.md": render_api_reference(),
        "reference/terms.md": render_terms_reference(
            read_ledger(ROOT / "tests" / "data" / "ledger.json")
        ),
        "project/modularity-measurements.md": render_measurements(),
        "project/architecture.md": render_architecture(),
    }
    for name, text in rendered.items():
        path = OUTPUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    records = _record_pages()
    targets = pages | {path: path for path in records}
    for path, text in records.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rewrite_links(text, path, path, targets), encoding="utf-8")
    schema = OUTPUT / "reference" / "case.schema.json"
    schema.write_text(
        json.dumps(_schema_with_registered_names(), indent=2) + "\n", encoding="utf-8"
    )
    bibtex = OUTPUT / "reference" / "references.bib"
    shutil.copyfile(ROOT / "bibliography" / "references.bib", bibtex)
    _explainer_assets(OUTPUT / "explainers")
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    generated = ROOT / "mkdocs.generated.yml"
    generated.write_text(site_navigation(config, ROOT), encoding="utf-8")
    written = len(pages) + len(rendered) + len(records) + 2
    logger.info("wrote %d pages to %s", written, OUTPUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
