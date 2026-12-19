"""Tests for the unified bibliography script and reference-style link support."""

from __future__ import annotations

import copy
import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]


def _load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(path.stem, module)
    spec.loader.exec_module(module)
    return module


bibliography = _load(ROOT / ".claude" / "scripts" / "bibliography.py")
_load(ROOT / "docs" / "scripts" / "architecture.py")
generate = _load(ROOT / "docs" / "scripts" / "generate.py")
links = _load(ROOT / ".claude" / "scripts" / "links.py")
user_docs_lint = _load(ROOT / ".claude" / "scripts" / "user_docs_lint.py")


def _sample_data() -> dict[str, Any]:
    return {
        "schema": "nanopnp/bibliography/v1",
        "categories": [
            {"id": "normative", "title": "Normative sources"},
            {"id": "standards", "title": "Standards"},
        ],
        "entries": [
            {
                "key": "willems2020",
                "type": "article",
                "category": "normative",
                "authors": ["Willems, Kherim", "Rui\u0107, Dino", "Sch\u00f6berl, Joachim"],
                "year": 2020,
                "title": "Accurate modeling & test of \u03b1-pores",
                "journal": "Nanoscale",
                "volume": "12",
                "number": "32",
                "pages": "16775-16795",
                "doi": "10.1039/D0NR03114C",
                "open_access": [{"label": "Preprint", "url": "https://example.org/preprint"}],
                "verification": "verified",
                "verification_note": "Full text inspected.",
                "usage": "Primary reference framework.",
            },
            {
                "key": "iso29148",
                "type": "techreport",
                "category": "standards",
                "authors": ["ISO/IEC/IEEE"],
                "corporate_author": True,
                "year": 2018,
                "title": "Systems engineering \u2014 Requirements engineering",
                "institution": "ISO/IEC/IEEE",
                "number": "ISO/IEC/IEEE 29148:2018",
                "doi": None,
                "doi_reason": "Standard identified by ISO designation.",
                "url": "https://www.iso.org/standard/72089.html",
                "verification": "standard",
                "usage": "Specification structure.",
            },
        ],
    }


@pytest.mark.records
def test_repository_bibliography_checks_clean() -> None:
    assert bibliography.main(["--check"]) == 0


def test_schema_validation_accepts_valid_data() -> None:
    assert bibliography.validate_schema(_sample_data()) == []


@pytest.mark.parametrize(
    ("mutate", "expected"),
    [
        (lambda d: d["entries"].append(copy.deepcopy(d["entries"][0])), "duplicate key"),
        (lambda d: d["entries"][0].update(key="BadKey"), "invalid key"),
        (lambda d: d["entries"][0].update(category="missing"), "unknown category"),
        (lambda d: d["entries"][0].update(doi="not-a-doi"), "invalid DOI"),
        (
            lambda d: d["entries"][1].pop("doi_reason"),
            "'doi: null' requires non-empty 'doi_reason'",
        ),
        (lambda d: d["entries"][0].update(verification="guessed"), "invalid verification"),
        (lambda d: d["entries"][0].pop("journal"), "requires non-empty 'journal'"),
    ],
)
def test_schema_validation_rejects_invalid_entries(
    mutate: Callable[[dict[str, Any]], object], expected: str
) -> None:
    data = _sample_data()
    mutate(data)
    problems = bibliography.validate_schema(data)
    assert any(expected in problem for problem in problems), problems


def test_render_markdown_and_bibtex_formatting_and_escaping() -> None:
    data = _sample_data()
    md = bibliography.render_markdown(data)
    bib = bibliography.render_bibtex(data)

    assert "### `willems2020`" in md
    assert "### `iso29148`" in md
    assert "16775\u201316795" in md
    assert "[Preprint](https://example.org/preprint)" in md
    assert "$" not in md
    assert user_docs_lint.INTERNAL_ID.search(md) is None

    assert md == bibliography.render_markdown(data)
    assert bib == bibliography.render_bibtex(data)
    assert r"Rui{\'c}, Dino" in bib
    assert r"Sch{\"o}berl, Joachim" in bib
    assert r"Accurate modeling \& test of $\alpha$-pores" in bib
    assert "author       = {{ISO/IEC/IEEE}}" in bib or "{ISO/IEC/IEEE}" in bib
    assert "pages   = {16775--16795}" in bib


def _write_synthetic_repo(tmp_path: Path) -> dict[str, Any]:
    data = _sample_data()
    bibliography.render_files(tmp_path, data)
    spec_dir = tmp_path / "specification"
    spec_dir.mkdir(parents=True, exist_ok=True)
    nested = tmp_path / "knowledge" / "01-topic"
    nested.mkdir(parents=True, exist_ok=True)
    (spec_dir / "12-references.md").write_text(
        "See [Willems et al. (2020)][willems2020] and [ISO 29148][iso29148].\n",
        encoding="utf-8",
    )
    (nested / "note.md").write_text(
        "See [Willems et al. (2020)][willems2020], [home][homepage], "
        "and `[Ignored][nonexistent]`.\n\n"
        "```markdown\n[Also ignored][fencedkey]\n```\n\n"
        "[homepage]: https://example.org\n",
        encoding="utf-8",
    )
    return data


def test_sync_refs_inserts_updates_and_validates(tmp_path: Path) -> None:
    data = _write_synthetic_repo(tmp_path)
    changed = bibliography.sync_refs(tmp_path, data, write=True)
    assert changed == ["knowledge/01-topic/note.md", "specification/12-references.md"]
    assert bibliography.check_citations(tmp_path, data) == []

    note_text = (tmp_path / "knowledge/01-topic/note.md").read_text(encoding="utf-8")
    assert "[willems2020]: ../../docs/reference/bibliography.md#willems2020" in note_text
    assert bibliography.sync_refs(tmp_path, data, write=False) == []


def test_check_citations_detects_dangling_manual_stale_and_orphan(tmp_path: Path) -> None:
    data = _write_synthetic_repo(tmp_path)
    bibliography.sync_refs(tmp_path, data, write=True)

    # Dangling citekey.
    bad_note = tmp_path / "knowledge/01-topic/note.md"
    bad_note.write_text(
        bad_note.read_text(encoding="utf-8") + "\nBad [Ghost (2099)][ghost2099].\n",
        encoding="utf-8",
    )
    problems = bibliography.check_citations(tmp_path, data)
    assert any("unknown citekey 'ghost2099'" in p for p in problems), problems

    # Manual bibliography definition outside managed block.
    manual = tmp_path / "manual.md"
    manual.write_text(
        "[willems2020]: docs/reference/bibliography.md#willems2020\n",
        encoding="utf-8",
    )
    problems = bibliography.check_citations(tmp_path, data)
    assert any("manual bibliography definition for 'willems2020'" in p for p in problems), problems
    manual.unlink()

    # Stale relative path inside managed block.
    spec = tmp_path / "specification/12-references.md"
    spec.write_text(
        spec.read_text(encoding="utf-8").replace(
            "../docs/reference/bibliography.md#iso29148",
            "wrong/bibliography.md#iso29148",
        ),
        encoding="utf-8",
    )
    problems = bibliography.check_citations(tmp_path, data)
    assert any("stale bibliography-refs block" in p for p in problems), problems

    # Orphaned YAML entry.
    spec.write_text("See [Willems et al. (2020)][willems2020].\n", encoding="utf-8")
    bibliography.sync_refs(tmp_path, data, write=True)
    problems = bibliography.check_citations(tmp_path, data)
    assert any("orphaned entry 'iso29148'" in p for p in problems), problems


def test_generate_rewrite_links_handles_ref_defs_and_ignores_prose_and_code() -> None:
    source = ROOT / "specification" / "12-references.md"
    destination = ROOT / "docs" / "_generated" / "model" / "specification" / "12-references.md"
    text = (
        "See [Willems et al. (2020)][willems2020].\n\n"
        "[`eq:foo`]: outside, `phi ~ 1/z` (not a link definition)\n\n"
        "`[code]: ../docs/reference/bibliography.md#willems2020`\n\n"
        "```markdown\n"
        "[fence]: ../docs/reference/bibliography.md#willems2020\n"
        "```\n\n"
        "[willems2020]: ../docs/reference/bibliography.md#willems2020\n"
    )
    rewritten = generate.rewrite_links(text, source, destination, {})
    assert "[willems2020]: ../../../reference/bibliography.md#willems2020" in rewritten
    assert "[`eq:foo`]: outside, `phi ~ 1/z` (not a link definition)" in rewritten
    assert "`[code]: ../docs/reference/bibliography.md#willems2020`" in rewritten
    assert "[fence]: ../docs/reference/bibliography.md#willems2020" in rewritten


def test_links_ref_def_regex_matches_only_real_definitions() -> None:
    sample = (
        "[willems2020]: ../docs/reference/bibliography.md#willems2020\n"
        '[angled]: <../docs/reference/bibliography.md#willems2020> "Title"\n'
        "[^footnote]: ../nonexistent.md\n"
        "[`eq:nanopores_bjerrum_length`]: `lambda_B = 0.7 nm` (water, room T)\n"
    )
    matches = [(m.group(1), m.group(2).strip("<>")) for m in links.REF_DEF.finditer(sample)]
    assert matches == [
        ("willems2020", "../docs/reference/bibliography.md#willems2020"),
        ("angled", "../docs/reference/bibliography.md#willems2020"),
    ]


def test_user_docs_lint_bibliography_rules(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bib_file = tmp_path / "docs" / "reference" / "bibliography.md"
    bib_file.parent.mkdir(parents=True)
    bib_file.write_text(
        "Accurate modeling and stabilization in a title.\n"
        "[willems2020]: ../reference/bibliography.md#willems2020\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(user_docs_lint, "ROOT", tmp_path)
    assert user_docs_lint.check_file("docs/reference/bibliography.md") == []

    bib_file.write_text(
        "Accurate modeling with PHY-01 and $x + y$ math.\n"
        "[modeling]: ../reference/bibliography.md#willems2020\n",
        encoding="utf-8",
    )
    findings = user_docs_lint.check_file("docs/reference/bibliography.md")
    assert any("internal-id `PHY-01`" in f for f in findings), findings
    assert any("mkdocs-dollar-math" in f for f in findings), findings
    assert not any("us-spelling" in f for f in findings), findings
