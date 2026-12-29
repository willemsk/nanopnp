---
paths:
  - "CLAUDE.md"
  - "SPECIFICATION.md"
  - "knowledge/index.md"
  - ".claude/rules/**"
  - ".claude/agents/**"
  - ".claude/workflow/**"
  - ".claude/skills/**"
  - ".agents/**"
  - "tools/qa-agent/**"
  - "docs/design/workbench.md"
  - "docs/design/kernel.md"
  - "records/plans/**"
---

## Internal documentation style

Internal instructions, workflow skills, plans, and design documents are read by both the author and
every agent session. Write them in clear, direct British technical English so startup context does
not leak terse or cryptic phrasing into user docs, PR descriptions, docstrings, or author choices.

### Hybrid register

- **Rules, agents, workflows, and skills (`CLAUDE.md`, `.claude/**`):** Use structured
  condition-to-action bullets, numbered steps, and tables—with every bullet written as a complete,
  natural English sentence. Avoid telegraphic ellipses (*"changes none"*, *"of one"*, *"but X"* for
  *"except X"*) and stacked multi-colon chains.
- **Conceptual and living design docs (`SPECIFICATION.md`, `knowledge/index.md`, `docs/design/**`,
  plans):** Use crisp, direct engineering-handbook prose. Keep causal explanations intact rather
  than flattening rationales into fragmented checklist bullets.
- **Keep identifiers and stay compact:** Unlike user-facing docs (`.claude/rules/user-docs.md`),
  internal docs keep requirement, ruling, and decision identifiers (`FR-`, `VER-`, `NUM-`, `RUL-`,
  `WB-`, `§8.x`) and stay roughly token-neutral—never pad with filler.

### Spelling and voice

- Use **British spelling** consistently (`normalise`, `analyse`, `visualise`, `colour`, `behaviour`,
  `licence`, `artefact`, `stabilisation`, `towards`, `afterwards`, `3.12 to 3.14`).
- Preserve exact workflow terminology (`hand-back`, `hand-off`, `In brief`).

### Structural invariants (do not break)

- **Preserve YAML frontmatter verbatim** across all Markdown files.
- **Preserve every identifier, section reference (`§...`), CLI command, script path, numeric
  threshold, and verbatim author quote.**
- **Preserve cross-referenced headings and bold labels** referenced elsewhere in the repository or
  in `specification/history/*.holds.yaml` (such as `**Rules by path.**`, `**Open items**`, and
  `**What the author supplies:**`).
- **`docs/design/workbench.md`:** Keep `<!-- glossary: nanopnp.gui.web.glossary -->` verbatim on its
  own line (`docs/scripts/generate.py` requires it) and preserve every `| WB-NN | ... |` table row
  structure (`.claude/scripts/decisions.py` parses it).
- **`DESIGN.md`:** Never hand-edit `DESIGN.md`. Edit `.claude/scripts/gui/design_md.py` and run
  `uv run python .claude/scripts/gui/design_md.py` (verify with `--check`).
- **`bibliography/references.yaml`:** Never hand-edit `docs/reference/bibliography.md` or
  `bibliography/references.bib`. Edit `bibliography/references.yaml`, cite entries with
  CommonMark reference-style links (`[Author (Year)][citekey]`), run
  `uv run .claude/scripts/bibliography.py --render --sync-refs`, and verify with `--check`. This
  citation form applies only to documents inside the bibliography's corpus. The immutable dated
  records `specification/history/`, `records/plans/`, `records/code_reviews/`, and `records/project/review/`
  are out of scope (decision 2, *Corpus scope*, of
  `records/plans/sessions/scientific-rigour-and-bibliography.md`), so a plan may carry its own inline
  footnotes and is not rewritten into citekey links.
- **Bulk parallel rewrites:** When editing many Markdown files concurrently via subagents, assign
  strictly disjoint file lists per subagent and run an automated post-edit audit checking verbatim
  frontmatter, zero dropped identifiers, preserved headings, and British spelling, followed by a
  review-and-polish pass.
- **Verify after edits:** Run `uv run just docs`, `uv run .claude/scripts/duplicates.py`,
  `uv run ruff check .`, `uv run pytest -m records`, and confirm
  `git diff --name-only origin/main | .github/scripts/prose-only.sh` exits `0` for prose-only PRs.
