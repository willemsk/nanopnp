"""Tests for the unified bibliography script and reference-style link support."""

from __future__ import annotations

import copy
import importlib.util
import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from tests import REPOSITORY


def _load_script(path: Path, module_name: str) -> ModuleType:
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(module_name, None)
        raise
    return module


def _load_generate() -> ModuleType:
    existing = sys.modules.get("_nanopnp_test_generate")
    if existing is not None:
        return existing
    previous_arch = sys.modules.get("architecture")
    arch_module = _load_script(
        REPOSITORY / "docs" / "scripts" / "architecture.py", "_nanopnp_test_architecture"
    )
    sys.modules["architecture"] = arch_module
    try:
        return _load_script(
            REPOSITORY / "docs" / "scripts" / "generate.py", "_nanopnp_test_generate"
        )
    finally:
        if previous_arch is None:
            sys.modules.pop("architecture", None)
        else:
            sys.modules["architecture"] = previous_arch


def _bibliography() -> ModuleType:
    return _load_script(
        REPOSITORY / ".claude" / "scripts" / "bibliography.py", "_nanopnp_test_bibliography"
    )


def _links() -> ModuleType:
    return _load_script(REPOSITORY / ".claude" / "scripts" / "links.py", "_nanopnp_test_links")


def _user_docs_lint() -> ModuleType:
    return _load_script(
        REPOSITORY / ".claude" / "scripts" / "user_docs_lint.py", "_nanopnp_test_user_docs_lint"
    )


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


def _assert_balanced_braces(text: str) -> None:
    depth = 0
    escaped = False
    for ch in text:
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            assert depth >= 0, "unmatched closing brace in BibTeX output"
    assert depth == 0, f"unbalanced braces in BibTeX output (depth={depth})"


@pytest.mark.records
def test_repository_bibliography_checks_clean_and_bibtex_is_ascii_balanced() -> None:
    bib_mod = _bibliography()
    assert bib_mod.main(["--check"]) == 0
    bib_text = (REPOSITORY / "bibliography" / "references.bib").read_text(encoding="utf-8")
    assert bib_text.isascii()
    _assert_balanced_braces(bib_text)


def test_schema_validation_accepts_valid_data() -> None:
    assert _bibliography().validate_schema(_sample_data()) == []


@pytest.mark.parametrize(
    ("mutate", "expected"),
    [
        (lambda d: d["entries"].append(copy.deepcopy(d["entries"][0])), "duplicate key"),
        (lambda d: d["entries"][0].update(key="BadKey"), "invalid key"),
        (lambda d: d["entries"][0].update(key="bad--key"), "invalid key"),
        (lambda d: d["entries"][0].update(key="bibliography"), "collides"),
        (lambda d: d["entries"][0].update(key="normative-sources"), "collides"),
        (lambda d: d["entries"][0].update(category="missing"), "unknown category"),
        (lambda d: d["entries"][0].update(doi="not-a-doi"), "invalid DOI"),
        (
            lambda d: d["entries"][1].pop("doi_reason"),
            "'doi: null' requires non-empty 'doi_reason'",
        ),
        (lambda d: d["entries"][0].update(verification="guessed"), "invalid verification"),
        (lambda d: d["entries"][0].pop("journal"), "requires non-empty 'journal'"),
        (lambda d: d["entries"][0].update(extra_field="nope"), "unknown field"),
        (
            lambda d: d["entries"][0].update(type="incollection", booktitle="Book"),
            "requires non-empty 'publisher'",
        ),
        (lambda d: d.update(unknown_top=True), "unknown top-level field"),
    ],
)
def test_schema_validation_rejects_invalid_entries(
    mutate: Callable[[dict[str, Any]], object], expected: str
) -> None:
    data = _sample_data()
    mutate(data)
    problems = _bibliography().validate_schema(data)
    assert any(expected in problem for problem in problems), problems


def test_render_markdown_and_bibtex_formatting_and_escaping() -> None:
    bib_mod = _bibliography()
    lint_mod = _user_docs_lint()
    data = _sample_data()
    sample_md = bib_mod.render_markdown(data)
    assert "$" not in sample_md
    assert lint_mod.INTERNAL_ID.search(sample_md) is None

    data["entries"][0]["authors"].append("Doe, Jr., Jane")
    data["entries"].append(
        {
            "key": "makarov1998",
            "type": "article",
            "category": "normative",
            "authors": [
                "Makarov, Vladimir A.",
                "S\u00f8ren, \u0141ukasz",
                "Wei\u00df, Karl",
                "Boda, Dezs\u0151",
            ],
            "year": 1998,
            "title": "Specials % _ # { } \\ $ ~ ^ \u03b2 \u03b8 \u2013 \u2014",
            "journal": "Biophysical Journal",
            "volume": "75",
            "pages": "A150-A158",
            "doi": "10.1016/S0006-3495(98)77502-2",
            "verification": "metadata-only-paywalled",
            "usage": "SICI DOI link wrapping and escaping.",
        }
    )
    data["entries"].append(
        {
            "key": "akiba2019",
            "type": "inproceedings",
            "category": "normative",
            "authors": ["Akiba, T."],
            "year": 2019,
            "title": "A conference paper",
            "booktitle": "Proceedings of a Conference",
            "pages": "2623-2631",
            "doi": "10.1145/3292500.3330701",
            "verification": "metadata-only-paywalled",
            "usage": "Conference papers must not render as journal articles.",
        }
    )
    data["entries"].append(
        {
            "key": "jakalian2000",
            "type": "article",
            "category": "normative",
            "authors": ["Jakalian, A."],
            "year": 2000,
            "title": "A DOI that contains angle brackets",
            "journal": "Journal of Computational Chemistry",
            "volume": "21",
            "doi": "10.1002/(SICI)1096-987X(20000130)21:2<132::AID-JCC5>3.0.CO;2-P",
            "verification": "metadata-only-paywalled",
            "usage": "Angle brackets in a DOI must not reach a link destination raw.",
        }
    )
    data["entries"].append(
        {
            "key": "oa_only",
            "type": "misc",
            "category": "normative",
            "authors": ["Org One", "Org Two"],
            "corporate_author": True,
            "year": 2024,
            "title": "Open preprint without DOI",
            "howpublished": "Preprint",
            "doi": None,
            "doi_reason": "Preprint without DOI.",
            "open_access": [{"label": "Archive", "url": "https://example.org/oa"}],
            "verification": "verified",
            "usage": "Fallback BibTeX url when doi is null.",
        }
    )
    md = bib_mod.render_markdown(data)
    bib = bib_mod.render_bibtex(data)

    assert "### `willems2020`" in md
    assert "### `iso29148`" in md
    assert "Jane Doe, Jr." in md
    assert "ISO/IEC/IEEE 29148:2018." in md
    assert "ISO/IEC/IEEE, ISO/IEC/IEEE 29148:2018" not in md
    assert "(<https://doi.org/10.1016/S0006-3495(98)77502-2>)" in md
    assert (
        "(<https://doi.org/10.1002/(SICI)1096-987X(20000130)21:2%3C132::AID-JCC5%3E3.0.CO;2-P>)"
        in md
    )
    assert "16775\u201316795" in md
    assert "A150\u2013A158" in md
    assert "[Preprint](https://example.org/preprint)" in md
    assert lint_mod.INTERNAL_ID.search(md) is None

    assert md == bib_mod.render_markdown(data)
    assert bib == bib_mod.render_bibtex(data)
    assert bib.isascii()
    _assert_balanced_braces(bib)
    assert r"Rui{\'c}, Dino" in bib
    assert r"Sch{\"o}berl, Joachim" in bib
    assert r"{\o}" in bib and r"{\L}" in bib and r"{\ss}" in bib
    assert r"Dezs{\H{o}}" in bib
    assert "@inproceedings{akiba2019," in bib and "booktitle = {Proceedings of a Conference}" in bib
    assert "In *Proceedings of a Conference*, pp. 2623\u20132631." in md
    assert r"Accurate modeling \& test of $\alpha$-pores" in bib
    assert r"$\theta$" in bib
    assert r"\textbackslash{}" in bib
    assert r"\textasciitilde{}" in bib and r"\textasciicircum{}" in bib
    assert re.search(r"author\s*=\s*\{\{ISO/IEC/IEEE\}\}", bib)
    assert re.search(r"author\s*=\s*\{\{Org One\} and \{Org Two\}\}", bib)
    assert "pages   = {16775--16795}" in bib
    assert "pages   = {A150--A158}" in bib
    # H6: do not emit open_access URL alongside DOI, but do emit explicit url or null-DOI OA URL.
    willems_block = bib.split("@article{willems2020,")[1].split("\n}")[0]
    assert "url" not in willems_block
    iso_block = bib.split("@techreport{iso29148,")[1].split("\n}")[0]
    assert "https://www.iso.org/standard/72089.html" in iso_block
    oa_block = bib.split("@misc{oa_only,")[1].split("\n}")[0]
    assert "https://example.org/oa" in oa_block


def _write_synthetic_repo(tmp_path: Path) -> dict[str, Any]:
    data = _sample_data()
    _bibliography().render_files(tmp_path, data)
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
        "![fig][iso29148], \\[escaped][ghost], "
        "and `[Ignored][nonexistent]`.\n\n"
        "~~~markdown\n[Also ignored][tildekey]\n~~~\n\n"
        "````markdown\n```\n[Nested ignored][nestedkey]\n```\n````\n\n"
        "[homepage]: https://example.org\n",
        encoding="utf-8",
    )
    return data


def test_sync_refs_inserts_updates_and_removes_unused_blocks(tmp_path: Path) -> None:
    bib_mod = _bibliography()
    data = _write_synthetic_repo(tmp_path)
    changed = bib_mod.sync_refs(tmp_path, data, write=True)
    assert changed == ["knowledge/01-topic/note.md", "specification/12-references.md"]
    assert bib_mod.check_citations(tmp_path, data) == []

    note_text = (tmp_path / "knowledge/01-topic/note.md").read_text(encoding="utf-8")
    assert "[willems2020]: ../../docs/reference/bibliography.md#willems2020" in note_text
    assert bib_mod.sync_refs(tmp_path, data, write=False) == []

    (tmp_path / "knowledge/01-topic/note.md").write_text(
        "No citations left.\n\n"
        "<!-- bibliography-refs:start -->\n"
        "[willems2020]: ../../docs/reference/bibliography.md#willems2020\n"
        "<!-- bibliography-refs:end -->\n",
        encoding="utf-8",
    )
    assert bib_mod.sync_refs(tmp_path, data, write=True) == ["knowledge/01-topic/note.md"]
    cleaned = (tmp_path / "knowledge/01-topic/note.md").read_text(encoding="utf-8")
    assert "bibliography-refs" not in cleaned


def test_check_citations_detects_dangling_case_collision_and_manual_inside_docs(
    tmp_path: Path,
) -> None:
    bib_mod = _bibliography()
    data = _write_synthetic_repo(tmp_path)
    bib_mod.sync_refs(tmp_path, data, write=True)

    note = tmp_path / "knowledge/01-topic/note.md"
    note.write_text(
        note.read_text(encoding="utf-8")
        + "\nBad [Ghost (2099)][ghost2099].\n"
        + "Wrapped [Willems et al.\n(2020)][Willems2020].\n"
        + "Collision [local][iso29148].\n"
        + "[iso29148]: https://example.org/override\n",
        encoding="utf-8",
    )
    problems = bib_mod.check_citations(tmp_path, data)
    assert any("unknown citekey 'ghost2099'" in p for p in problems), problems
    assert any("must be lowercase 'willems2020'" in p for p in problems), problems
    assert any("collides with bibliography key 'iso29148'" in p for p in problems), problems


def test_check_citations_detects_manual_bib_defs_stale_block_markers_and_orphan(
    tmp_path: Path,
) -> None:
    bib_mod = _bibliography()
    data = _write_synthetic_repo(tmp_path)
    bib_mod.sync_refs(tmp_path, data, write=True)

    # H2: manual definition inside docs/ using relative path without `docs/`.
    guide = tmp_path / "docs" / "guide" / "manual.md"
    guide.parent.mkdir(parents=True)
    guide.write_text(
        "[willems2020]: <../reference/bibliography.md#willems2020>\n",
        encoding="utf-8",
    )
    root_manual = tmp_path / "manual.md"
    root_manual.write_text(
        "[willems2020]: docs/reference/bibliography.md#willems2020\n",
        encoding="utf-8",
    )
    problems = bib_mod.check_citations(tmp_path, data)
    assert any(
        "docs/guide/manual.md:1: manual bibliography definition for 'willems2020'" in p
        for p in problems
    ), problems
    assert any(
        "manual.md:1: manual bibliography definition for 'willems2020'" in p for p in problems
    ), problems
    guide.unlink()
    root_manual.unlink()

    # M6: malformed markers.
    bad_markers = tmp_path / "bad_markers.md"
    bad_markers.write_text(
        "<!-- bibliography-refs:end -->\n<!-- bibliography-refs:start -->\n",
        encoding="utf-8",
    )
    problems = bib_mod.check_citations(tmp_path, data)
    assert any("end marker precedes start marker" in p for p in problems), problems
    bad_markers.unlink()

    # Stale relative path inside managed block.
    spec = tmp_path / "specification/12-references.md"
    spec.write_text(
        spec.read_text(encoding="utf-8").replace(
            "../docs/reference/bibliography.md#iso29148",
            "wrong/bibliography.md#iso29148",
        ),
        encoding="utf-8",
    )
    problems = bib_mod.check_citations(tmp_path, data)
    assert any("stale bibliography-refs block" in p for p in problems), problems

    # Orphaned YAML entry.
    spec.write_text("See [Willems et al. (2020)][willems2020].\n", encoding="utf-8")
    bib_mod.sync_refs(tmp_path, data, write=True)
    problems = bib_mod.check_citations(tmp_path, data)
    assert any("orphaned entry 'iso29148'" in p for p in problems), problems


def test_unopened_entries_may_stay_uncited_but_may_not_be_cited_while_unopened(
    tmp_path: Path,
) -> None:
    bib_mod = _bibliography()
    data = _write_synthetic_repo(tmp_path)
    spec = tmp_path / "specification" / "12-references.md"
    spec.write_text("See [Willems et al. (2020)][willems2020].\n", encoding="utf-8")
    bib_mod.sync_refs(tmp_path, data, write=True)
    iso = next(entry for entry in data["entries"] if entry["key"] == "iso29148")

    iso["verification"] = "unopened"
    assert bib_mod.validate_schema(data) == []
    assert bib_mod.check_citations(tmp_path, data) == []

    iso["verification"] = "verified"
    problems = bib_mod.check_citations(tmp_path, data)
    assert any("orphaned entry 'iso29148'" in p for p in problems), problems

    spec.write_text(
        "See [Willems et al. (2020)][willems2020] and [ISO 29148][iso29148].\n", encoding="utf-8"
    )
    bib_mod.sync_refs(tmp_path, data, write=True)
    assert bib_mod.check_citations(tmp_path, data) == []

    iso["verification"] = "unopened"
    problems = bib_mod.check_citations(tmp_path, data)
    assert any("'iso29148' is cited but still unopened" in p for p in problems), problems


def test_unopened_badge_is_in_legend_and_et_al_renders_as_bibtex_others() -> None:
    bib_mod = _bibliography()
    data = _sample_data()
    data["entries"][0]["authors"] = ["Sehnal, D.", "et al."]
    data["entries"][0]["verification"] = "unopened"

    md = bib_mod.render_markdown(data)
    bib = bib_mod.render_bibtex(data)

    assert "- **Unopened:**" in md
    assert "- **Verification:** Unopened" in md
    section = md.index("## Unopened works")
    assert md.index("### `iso29148`") < section < md.index("### `willems2020`")
    assert "D. Sehnal, et al. (2020)" in md
    assert "author  = {Sehnal, D. and others}," in bib
    assert "et al." not in bib


def test_generate_rewrite_links_handles_ref_defs_fences_and_backtick_targets() -> None:
    gen_mod = _load_generate()
    source = REPOSITORY / "specification" / "12-references.md"
    destination = (
        REPOSITORY / "docs" / "_generated" / "model" / "specification" / "12-references.md"
    )
    text = (
        "See [Willems et al. (2020)][willems2020].\n\n"
        "[`eq:nanopores_bjerrum_length`]: `lambda_B = 0.7 nm` (water, room T)\n\n"
        "[label]: `code_target`\n\n"
        "`[code]: ../docs/reference/bibliography.md#willems2020`\n\n"
        "~~~markdown\n"
        "[tilde]: ../docs/reference/bibliography.md#willems2020\n"
        "~~~\n\n"
        "````markdown\n"
        "```\n"
        "[nested]: ../docs/reference/bibliography.md#willems2020\n"
        "```\n"
        "````\n\n"
        "[sici](<https://doi.org/10.1016/S0006-3495(98)77502-2>)\n\n"
        '[titled](../docs/reference/bibliography.md#willems2020 "Bib")\n\n'
        "[willems2020]: ../docs/reference/bibliography.md#willems2020\n"
    )
    rewritten = gen_mod.rewrite_links(text, source, destination, {})
    assert "[willems2020]: ../../../reference/bibliography.md#willems2020" in rewritten
    assert "[`eq:nanopores_bjerrum_length`]: `lambda_B = 0.7 nm` (water, room T)" in rewritten
    assert "[label]: `code_target`" in rewritten
    assert "`[code]: ../docs/reference/bibliography.md#willems2020`" in rewritten
    assert "[tilde]: ../docs/reference/bibliography.md#willems2020" in rewritten
    assert "[nested]: ../docs/reference/bibliography.md#willems2020" in rewritten
    assert "[sici](<https://doi.org/10.1016/S0006-3495(98)77502-2>)" in rewritten
    assert '[titled](../../../reference/bibliography.md#willems2020 "Bib")' in rewritten


def test_links_ref_def_and_fence_masking() -> None:
    links_mod = _links()
    sample = (
        "   [willems2020]: ../docs/reference/bibliography.md#willems2020\n"
        '[angled]: <../docs/reference/bibliography.md#willems2020> "Title"\n'
        "[^footnote]: ../nonexistent.md\n"
        "[`eq:nanopores_bjerrum_length`]: `lambda_B = 0.7 nm` (water, room T)\n"
        "~~~markdown\n"
        "[fenced]: ../nonexistent.md\n"
        "~~~\n"
        "````markdown\n"
        "```\n"
        "[nested]: ../nonexistent.md\n"
        "```\n"
        "````\n"
    )
    fenced = links_mod._mask_fenced_code(sample)
    matches = [
        (m.group(1), m.group(2).strip("<>"))
        for m in links_mod.REF_DEF.finditer(fenced)
        if "`" not in m.group(2).strip("<>")
    ]
    assert matches == [
        ("willems2020", "../docs/reference/bibliography.md#willems2020"),
        ("angled", "../docs/reference/bibliography.md#willems2020"),
    ]
    sici_link = "[Makarov](<https://doi.org/10.1016/S0006-3495(98)77502-2>)"
    match = links_mod.LINK.search(sici_link)
    assert match is not None
    assert match.group(2).strip("<>") == "https://doi.org/10.1016/S0006-3495(98)77502-2"


def test_user_docs_lint_ref_defs_and_bibliography_citation_lines(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lint_mod = _user_docs_lint()
    monkeypatch.setattr(lint_mod, "ROOT", tmp_path)

    # H3: footnotes and prose pseudo-definitions must remain linted; real link defs are masked.
    guide = tmp_path / "docs" / "guide" / "sample.md"
    guide.parent.mkdir(parents=True)
    guide.write_text(
        "[^1]: modeling note.\n"
        "[NOTE]: modeling prose continues here.\n"
        "[`eq:foo`]: `x` (modeling note)\n"
        "[modeling]: ../reference/bibliography.md#willems2020\n",
        encoding="utf-8",
    )
    guide_findings = lint_mod.check_file("docs/guide/sample.md")
    assert any(":1 us-spelling `modeling`" in f for f in guide_findings), guide_findings
    assert any(":2 us-spelling `modeling`" in f for f in guide_findings), guide_findings
    assert any(":3 us-spelling `modeling`" in f for f in guide_findings), guide_findings
    assert not any(":4 " in f for f in guide_findings), guide_findings

    # M5: only the citation line directly under ### `<key>` is exempt from US_SPELLING.
    bib_file = tmp_path / "docs" / "reference" / "bibliography.md"
    bib_file.parent.mkdir(parents=True)
    bib_file.write_text(
        "# Bibliography\n\n"
        "Intro with modeling.\n\n"
        "### `willems2020`\n\n"
        "Willems (2020). *Accurate modeling and stabilization*. PHY-01 $x + y$.\n\n"
        "- **Verification:** Verified — modeling check.\n"
        "- **Used for:** Pore stabilization.\n",
        encoding="utf-8",
    )
    bib_findings = lint_mod.check_file("docs/reference/bibliography.md")
    assert any(":3 us-spelling `modeling`" in f for f in bib_findings), bib_findings
    assert any(":7 internal-id `PHY-01`" in f for f in bib_findings), bib_findings
    assert any(":7 mkdocs-dollar-math" in f for f in bib_findings), bib_findings
    assert not any(":7 us-spelling" in f for f in bib_findings), bib_findings
    assert any(":9 us-spelling `modeling`" in f for f in bib_findings), bib_findings
    assert any(":10 us-spelling `stabilization`" in f for f in bib_findings), bib_findings


# On Windows a bare `bash` starts the one in System32, WSL's, which Windows searches before PATH and
# which exits 1 where no distribution is installed, the script's own answer for code. Git's bash,
# which runs the gate and CI's steps there, is found from Git's folder.
def _bash() -> str:
    if os.name != "nt":
        return "bash"
    done = subprocess.run(["git", "--exec-path"], capture_output=True, text=True, check=True)
    folder = Path(done.stdout.strip())
    found = [each / "bin" / "bash.exe" for each in folder.parents]
    return str(next(path for path in found if path.is_file()))


@pytest.mark.parametrize(
    ("path", "expected_exit"),
    [
        ("bibliography/references.yaml", 0),
        ("bibliography/references.bib", 0),
        ("docs/reference/bibliography.md", 0),
        (".claude/scripts/decisions.py", 1),
        (".claude/scripts/bibliography.py", 1),
        (".claude/scripts/links.py", 1),
        (".claude/scripts/user_docs_lint.py", 1),
    ],
)
def test_prose_only_classifies_bibliography_and_tested_scripts(
    path: str, expected_exit: int
) -> None:
    script = REPOSITORY / ".github" / "scripts" / "prose-only.sh"
    result = subprocess.run(
        [_bash(), str(script)],
        # Bytes: in text mode Windows sends CRLF, and the script reads the CR as part of the path.
        input=f"{path}\n".encode(),
        cwd=REPOSITORY,
        # Bash warns on stderr of a locale the machine lacks.
        env={**os.environ, "LC_ALL": "C"},
        capture_output=True,
        check=False,
    )
    # The script prints nothing, so a shell that never ran it cannot pass on its exit alone.
    answered = (result.returncode, result.stdout, result.stderr)
    assert answered == (expected_exit, b"", b""), f"{path}: got {answered}"
