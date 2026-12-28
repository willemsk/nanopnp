---
name: np-docs-audit
description: Audit or rewrite direct user-facing Markdown documentation against .claude/rules/user-docs.md and live code. Use when reviewing, updating, or rewriting README.md, CONTRIBUTING.md, SECURITY.md, docs/index.md, docs/getting-started.md, docs/guide/**, docs/examples/**, docs/explore/**, docs/reference/**, docs/model/**, docs/project/{index,contributing,citing,licence}.md, or example/notebook READMEs.
---

# User-facing documentation audit

Single source of truth for style and invariants: read `.claude/rules/user-docs.md` in full before
editing any user-facing Markdown file.

## Workflow

1. **Check live code first.** Verify every CLI command, flag, default, validation refusal, Python
   API symbol, and published GitHub Release URL against `src/nanopnp/` and `git tag` / `gh release`
   before writing or revising prose.
2. **Apply `.claude/rules/user-docs.md`.**
   - Rewrite terse, inverted specification phrasing into natural, active scientific English.
   - Remove leaked internal IDs (`FR-`, `QR-`, `CON-`, `PHY-`, `NUM-`, `VER-`, `VAL-`, `WB-`,
     `RUL-`, `REV-`, `WPn`, `§8.x`, or `P1`/`P2` user-persona labels) outside the allowlisted pages
     (`docs/model/index.md`, `CONTRIBUTING.md`) and the clause links of `docs/explore/`.
   - Enforce British spelling in prose and Unicode superscripts (`10⁻⁸`) instead of `$...$` math on
     MkDocs pages.
   - Check that every model equation matches its specification clause in symbols, signs, and
     conventions, has a link next to it to that clause in the rendered specification, and uses
     Unicode or a code span.
     Remove copied correction formulas and fitted coefficients, and never quote unasserted result
     numbers.
3. **Protect tested command blocks and anchors.**
   - Leave every `<!-- example: ... -->` tag and `console` code fence in `examples/*/README.md` and
     `notebooks/*/README.md` byte-for-byte intact unless updating the corresponding test.
   - Preserve any `#anchor` linked by another page (using `{#old-anchor}` if a heading title
     changes).
4. **Verify before committing.** Run:
   ```bash
   uv run just docs
   uv run .claude/scripts/links.py --anchors
   uv run ruff check . && uv run ruff format --check .
   uv run pytest tests/tier2/examples/test_examples_readmes.py
   uv run pytest -m records
   ```
