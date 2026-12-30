---
paths:
  - "README.md"
  - "CONTRIBUTING.md"
  - "SECURITY.md"
  - "docs/index.md"
  - "docs/getting-started.md"
  - "docs/guide/**"
  - "docs/examples/**"
  - "docs/explore/**"
  - "docs/reference/**"
  - "docs/model/**"
  - "docs/project/index.md"
  - "docs/project/contributing.md"
  - "docs/project/citing.md"
  - "docs/project/licence.md"
  - "examples/*/README.md"
  - "notebooks/*/README.md"
---

## User-facing documentation style

User-facing Markdown (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, the MkDocs site under `docs/`,
and example/notebook READMEs) is written for researchers — experimentalists, computational
scientists, and method developers — not as internal specification memos.

### Voice and phrasing

Write natural, active, direct scientific English. Avoid terse inverted specification-speak and
internal shorthand:

| Avoid | Prefer |
|---|---|
| *A mesh is supplied from outside, or built by the pipeline.* | *Supply an external mesh through `inputs.mesh`, or let `nanopnp` generate one.* |
| *Nothing is a validated release yet: the comparison gates v0.13.* | *Full gated validation against the published datasets is scheduled for `v0.13`.* |
| *The share gates nothing and moves no reported number.* | *This diagnostic never alters or gates the reported scalar currents.* |
| *A refusal names the key and exits 3.* | *Invalid keys are rejected during validation (exit code `3`).* |
| *The maintainer's sessions add the plans and rulings.* | *The maintainer handles planning records and specification updates when integrating the PR.* |

### Headings

Give a heading, a card's title, or a page's title the plain name of its content. Never use a call to
action, a slogan, a figure of speech, a question, or a clause that opens with *How*, *Why*, *Which*
or *If* (the author's mark of 28 December 2026: "This is not a video game"; RUL-p1142-2). A task may
be named by its verb, as in *Verify your installation*.

| Avoid | Prefer |
|---|---|
| *Choose your path* | *Where to start* |
| *The equations at work* | *Equations and current* |
| *Why `willems2020` mode exists* | *The `willems2020` mode* |
| *How long a sweep will take* | *Estimated run time* |

### Naming COMSOL

Name COMSOL only where a reader needs the name to understand something or to do something, and
"in general as little as possible" (the author's mark of 28 December 2026; RUL-p1142-3). Such places
are a file in its format, a command that compares with its exports, a feature that `nanopnp` leaves
out, and the title of a cited work. Everywhere else, write *the reference model*, *the original
model* or *the model report*.

### No internal identifiers or process jargon

- Do **not** cite internal specification, requirement, review, ruling, or work-package identifiers
  (`FR-`, `QR-`, `CON-`, `PHY-`, `NUM-`, `VER-`, `VAL-`, `WB-`, `RUL-`, `REV-`, `WPn`, `§8.x`, or
  `P1`/`P2` user-persona labels; `P1`/`P2` finite-element orders are fine) in user-facing prose.
  Link to the normative page in [`docs/model/index.md`](../../docs/model/index.md) or the relevant
  guide page instead.
- Narrow exceptions: `docs/model/index.md` (which maps case keys to specification clauses) and
  `CONTRIBUTING.md` (when explaining commit/test identifier conventions to contributors). In
  `docs/explore/`, a clause's identifier may also be the whole text of a link to that clause in the
  rendered specification, because the interactive figure reads each equation's link by it.
- `.claude/scripts/user_docs_lint.py` checks this automatically in `uv run just docs` and CI.

### Spelling and formatting

- Use **British spelling** consistently in prose: `licence` (noun; `licensed` verb), `modelling`,
  `idealised`, `stabilisation`, `colour`, `analyse`, `factorisation`, `centre`, `visualisation`,
  `parallelise`. Leave code identifiers, HTML attributes, URLs, and published BibTeX titles intact.
- **No raw `$...$` or `$$` LaTeX math in MkDocs pages.** `mkdocs.yml` does not enable `arithmatex`,
  so unquoted `$...$` renders literally. Use Unicode superscripts/subscripts (`10⁻⁸`, `C₁₂`, `Na⁺`)
  instead, and wrap literal KaTeX syntax examples (as in `docs/guide/plugins.md`) in backticks or
  code fences.
- Format Python code fences cleanly (`uv run ruff format --check .` checks Python blocks inside
  Markdown files too, at 100-character line length).

### Scientific and technical invariants

- **Show a model equation only with its source.** A user-facing page (any page this rule governs)
  may show an equation from the model when it helps the reader use `nanopnp`: to interpret an output,
  choose a parameter, or follow a sign convention. Each such equation must meet all three conditions:
  - It comes from a specification clause (§4 physics, §6 numerics, or a clause they cite) with the
    same symbols, signs, and conventions. Do not rederive it, and do not rearrange it in a way that
    changes a symbol, a sign, or a convention.
  - A link next to it leads to that clause's section in the rendered specification under
    `docs/_generated/model/specification/`. Use a link, never a bare identifier.
  - It is written in Unicode inline notation or a plain code span, never as raw `$...$` or `$$` LaTeX.
- **Interactive figures in `docs/explore/`** (`docs/design/figures.md`, *Interactive figures*). A
  figure may typeset the equations that it reads from the program's registry, each with its clause's
  link. Hand-written prose still follows the three conditions above. A computed number stands only
  inside the figure, between the marks that `uv run docs/scripts/explainers.py pages` writes, under
  *Illustration, not a prediction*. Never write such a number into the prose around it. The one exception is
  a picture that `uv run docs/scripts/figures.py` draws from an index, such as the README's animated
  figure: it carries the label in the picture and in its caption (RUL-0.1127-25).
- **Never copy correction formulas or fitted coefficients** into a user-facing page; link to
  `docs/reference/corrections.md` or the specification instead. The coefficients live only in
  `data/corrections/*.yaml`.
- **Never transcribe unasserted computed numbers** as physical predictions in user docs (VER-46).
- **Verify against live code before documenting.** Check CLI flags, defaults, validation refusals,
  API signatures, and GitHub Release URLs directly against `src/nanopnp/` rather than copying
  stale prose.
- **Preserve tested example/notebook command blocks verbatim.** In `examples/*/README.md` and
  `notebooks/*/README.md`, never modify `<!-- example: ... -->` tags or lines inside `console`
  fences unless updating their test, and never add untagged `console` fences in
  `examples/*/README.md`.
- **Cite literature through the unified bibliography.** Use CommonMark reference-style links
  (`[Author (Year)][citekey]`) backed by `bibliography/references.yaml`; run
  `uv run .claude/scripts/bibliography.py --sync-refs` to maintain the managed reference block at
  the bottom of the file, and never hand-edit `docs/reference/bibliography.md`.
- **Preserve cross-referenced anchors.** When renaming a heading referenced elsewhere, keep the
  anchor with `{#existing-anchor}` (or update all callers) and run `uv run just docs` plus
  `uv run .claude/scripts/links.py --anchors`.
