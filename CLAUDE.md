# Project: nanopnp

`nanopnp` is an open-source Python reimplementation of the **ePNP-NS** framework for biological
nanopores (Willems *et al.*, *Nanoscale* **12**, 16775–16795, 2020), replacing a manual COMSOL
workflow. It is a continuum finite-element electrokinetics solver (Poisson–Nernst–Planck coupled
with Navier–Stokes) for single-molecule nanopore sensing in artificial lipid bilayers, computing
ionic conductance, selectivity, electro-osmotic flow, and axial forces from input pore geometries or
structure files. It solves 2D-axisymmetric steady-state transport across a `structure → mesh →
solve → analyse` pipeline, targeting Python 3.12–3.14 (developed on 3.14).

## Before doing anything

- **Read `knowledge/index.md`**, the verified knowledge base.
- **Treat `SPECIFICATION.md` as normative** (`FR-`, `QR-`, `CON-`, `PHY-`, `NUM-`, `VER-`, `VAL-`).
  It maps to the `specification/` files and the dated rulings in `specification/history/`, which you
  can read on demand.
  - Run `uv run .claude/scripts/clause.py <ID>` to print a clause with its NOTEs and rulings.
  - Cite the identifier you implement or test.
  - Whenever you change specified behaviour, update the specification in the same commit.
- **Treat the repository as the primary source for model equations, correction functions, and
  parameters.** Popular summaries are often wrong or use different conventions. §4 of
  `SPECIFICATION.md` governs the equations, backed by `knowledge/01-physics-epnpns/` and
  `docs/reference/bibliography.md`; where sources disagree, the COMSOL model report governs (§1.6).
  Venture onto the web only afterwards when needed—to verify primary peer-reviewed literature, DOIs,
  derivations, literature newer than the knowledge base, or library versions and APIs (prefer
  Context7).
- **Rules by path.**
  - `.claude/rules/physics-numerics.md`, `.claude/rules/python.md`, `.claude/rules/tests.md`,
    `.claude/rules/user-docs.md`, and `.claude/rules/internal-docs.md` load automatically when you
    read or edit matching files.
  - `.claude/rules/python.md` governs prose in code (§8.4.2).
  - `.claude/rules/gui-texts.md` points to the voice of every text that the workbench shows,
    except one that the library raises or the command line also shows
    (`.claude/skills/np-voice/SKILL.md`). Read that skill before writing such a text.
  - `.claude/rules/user-docs.md` governs every direct user-facing Markdown file (`README.md`,
    `CONTRIBUTING.md`, `SECURITY.md`, `docs/index.md`, `docs/getting-started.md`, `docs/guide/**`,
    `docs/examples/**`, `docs/explore/**`, `docs/reference/**`, `docs/model/**`,
    `docs/project/{index,contributing,citing,licence}.md`, `examples/*/README.md`,
    `notebooks/*/README.md`).
  - `.claude/rules/internal-docs.md` governs internal instructions, workflows, skills, plans, and
    living design docs (`CLAUDE.md`, `SPECIFICATION.md`, `knowledge/index.md`, `.claude/**`,
    `.agents/**`, `tools/qa-agent/**`, `docs/design/{workbench,kernel}.md`, `records/plans/**`).
  - Agents that do not auto-load `.claude/rules/` by path must read `.claude/rules/user-docs.md`
    before editing user-facing Markdown and `.claude/rules/internal-docs.md` before editing
    internal instructions, workflows, skills, plans, or design docs.
  - Sessions that write internal Markdown specifying what code, physics, or tests must do (plans,
    specification clauses, or knowledge base notes) must read the first three rule files explicitly.
    Sessions that write only workflow text, records, or PR descriptions do not need to load them
    (RUL-p821-2).

## Setup

`uv` owns the Python environment. Never use `pip`, manual `activate`, or bare `python`/`pytest`—always
run tools through `uv run <command>`.

- Run `uv sync --all-extras` to create or refresh `.venv` from `uv.lock`. If `.venv` is stale in a
  session and you do not want to update `uv.lock`, add `--frozen`. Both the gate and CI fail on a
  stale lock.
- Run `uv add [--group dev] <pkg>` to add a dependency. After editing `pyproject.toml` by hand, run
  `uv lock`. Updating an existing dependency follows `docs/project/updating-a-dependency.md`.
- An outside action in a workflow is locked in `.github/workflows/actions.lock` (§7.6). When you add
  one or change its version, ask the author to run `gh actions-lock` on the branch: a cloud session
  cannot, and the file is never edited by hand (same page, *The workflows' actions*).

## Commands

| Command | Purpose |
|---|---|
| `uv run pytest` | Default suite: Tiers 1–2 and the browser suite (`tests/gui/`, marked `gui`), excluding `nightly` and `slow` tests |
| `uv run pytest --nightly` / `--slow` | Include `nightly` walks or `slow` tests (`-m` will not select them without the flag; a test marked both needs `--slow` alone; naming a `nightly` test file directly runs it without the flag) |
| `uv run pytest -n auto --dist loadfile` | Parallel run; set `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` |
| `uv run pytest -m tier1` / `-m tier3` / `--slow -m slow` | Unit tests / reference comparisons / benchmarks (the last two are not gated) |
| `uv run pytest -m "(tier1 or tier2) and not ci"` | Push-gate test selection: excludes the browser suite and the slowest tests (marked `ci`, most by `tests/ci_tests.txt`), which run in CI |
| `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui` | The browser suite, failing rather than skipping where no browser launches |
| `uv run just web-test [files]` | The workbench's component tests (`web/tests/`); `uv run just web-answers <suite>/<state>` records the server's answers they draw from |
| `uv run ruff check . && uv run ruff format .`; `uv run mypy src/` | Lint and format; strict type checking |
| `uv run nanopnp --env` | Print resolved environment and data locations |
| `uv run just docs` | Run the strict documentation build and CI's `docs` checks (VER-45) |
| `uv run just` | List available recipes (none of them commits or pushes) |

**The gate.**
- Before every `git commit` made by Claude Code, `.claude/hooks/gate.sh` runs the scan for
  secrets, lint, format, the records check, and type checking—no tests (RUL-p822-1). Do not run those
  checks manually first: manual runs write no stamp, so the hook will repeat them.
- Before pushing, `gate.sh run` must pass on the exact commit tree. It runs the per-push test
  selection excluding the browser suite and the `ci`-marked tests (the slowest of both
  tiers), which run in CI once the pull request is ready rather than a draft (RUL-p822-2,
  RUL-p1000-6, RUL-8.30-4, RUL-p988-7). Where the change reaches the workbench, it also runs
  the component tests except those tagged `ci`, which take over 3 s each (RUL-0.1015-3,
  RUL-0.1015-4).
- A main session runs the push gate via `just land`; a `/np-carry` helper only commits (§8.2.56 BF11;
  `.claude/workflow/core.md`, *Gate and push*).
- Changes confined to Markdown, `bibliography/references.{yaml,bib}`, `records/`, and `.claude/`
  (except `.claude/scripts/{decisions,bibliography,links,user_docs_lint}.py`) run only ruff, the scan for
  secrets, the decisions and bibliography checks, and—at the push gate—the `records` tests
  (`.github/scripts/prose-only.sh`).
- When the scan for secrets (Betterleaks, §7.6) stops a commit or a push, never pass it with
  `--no-verify`. Remove a real secret, and tell the author at once if it was ever pushed, because it
  must be revoked. Add an exception to `.github/betterleaks.toml` only for a value that you know is
  not a secret, and name it in the pull request.

## Project structure

`src/nanopnp/` has one subpackage per module listed in `SPECIFICATION.md` §5.1—check that table
before placing new code.

- `io/` is the base layer and imports only `core` at runtime.
- `api/` sits above `sweep/`.
- `cli/` and `gui/` are thin shells that hold no physics.
- Outside `src/`: `data/corrections/*.yaml` holds fitted electrolyte parameters (shipped in the
  wheel), and `records/` holds the plans, code reviews, open items and design rounds. These are not
  normative requirements (`SPECIFICATION.md` always wins), and nothing in `src/` or `docs/` is built
  from them except the site's record pages.

Every pipeline stage takes typed inputs and emits a typed, serialisable artefact with a content hash.
Each stage must remain independently invocable, cancellable, and introspectable (FR-27).

## Testing

Test tiers, scope, and naming rules are defined in `.claude/rules/tests.md` (*Rules by path*).

**Run only the tests your change can affect** (§8.4.2; RUL-p975-1): the test files you changed, and
those covering the code you changed or its callers. Never start a whole tier, the whole browser suite,
or a bare `uv run pytest` by hand, and never ask an agent to: `just land`'s push gate and CI run the full
selections. Rerun a failed test alone by its node id. When you cannot tell what a change reaches (a
shared fixture, a dependency, a base class), run the folders it reaches.

## Provenance and reproducibility

The case file (`schema: nanopnp/case/v0.10`) is the unit of reproducibility. Every artefact carries a
content hash over its payload and producing parameters as its cache key. Every result carries a
manifest (FR-25, §5.3.3) recording input hashes, library versions, mesh hash, solver settings,
stabilisation mode, correction file versions, and **every switch set away from the validated
default**. A result whose manifest cannot reconstruct the run is not a valid result.

## Implementation workflow

Deliver one work package per PR, or per stack of linked PRs where the author chose one
(`.claude/workflow/stack.md`), green on Tiers 1–2 before starting the next package in its stream.
Up to three streams may run concurrently (one per phase), each tracked by its position page at
`records/plans/phase-<n>/current.md`. §8.4.4 defines workflow rules and pause points; §8.4.5 defines
agents, models, and maintained scripts. Any choice presented to the author follows
`.claude/workflow/author.md`.

- `/np-plan`, `/np-implement`, `/np-ship`, and `/np-carry` plan, build, ship, and carry a work
  package. Each skill documents its steps, and `.claude/workflow/core.md` holds shared rules.
- `/np-plan new <what>` or `/np-carry new <what>` starts a standalone package, `WP0.<pr>`, for work
  that needs a plan but belongs to no phase (`.claude/workflow/core.md`, *Standalone packages*).
- `/np-chore <what>` makes a standalone change not owned by a work package in its own session as a
  `chore:` PR, or a stack of them (`.claude/workflow/stack.md`), for the author to merge.
- `/np-adopt <pr> [take]` reviews an external PR (code, tests, and one review note) without checking
  it out; with `take`, a chore cherry-picks its reviewed commits and updates the records.
- `/np-spike <question>` tests what a plan rests on with a short experiment in the repository
  `willemsk/nanopnp-spikes`; nanopnp keeps only the outcome and a link.
- `/np-qa` walks the workbench with the read-only QA agent, and `/np-triage` sorts what it filed; run
  either only when the author asks (`tools/qa-agent/README.md`).

**Models:** Set by role and, for a plan, a build, or a chore, by scope (`.claude/workflow/core.md`,
*Models and executors* and *Models by scope*, §8.4.5). Every session and agent states its effort
level. A main session delegates scoped items to a Sonnet 5.6 sub-agent, and reserves Haiku 5.5 for
mechanical, repetitive, fully specified work under 100k tokens of context. A worker given such an
item starts no agent of its own.

## Git

- Use conventional commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`) and cite the relevant
  identifier in the commit body (`VER-03`). When a commit message or PR body contains `$`, `$$`, or
  backticks, pass it through a single-quoted heredoc (`git commit -F - <<'EOF'`) rather than a
  double-quoted `-m` argument so the shell does not expand variables or PIDs.
- Package versions come exclusively from git tags—never hard-code a version number in
  `pyproject.toml` or `src/` (§2.7). The repository tags each merge automatically; sessions never
  create tags (§8.4.1; `CONTRIBUTING.md`, *Versions and releases*).
- Keep `main` linear: rebase feature branches onto `main` rather than merging `main` into them, and
  push rebased branches with `--force-with-lease` (`.claude/workflow/land.md`, step 7).

## Durable learnings

Record durable facts—with their sources—as new or updated concept notes in the relevant `knowledge/`
directory following `knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`, which
specifies placement, claim tags, and log entries. A `[tested: <test>]` tag must name an in-scope
test.

## Do NOT

- Import `gmsh` on the default import path; it is GPLv2+ and must remain an optional backend only
  (CON-10, ADR-002).
- Depend on Triangle, MeshPy, or TetGen (CON-12).
- Use PyQt, or add any front-end dependency whose licence violates CON-09 (CON-09).
- Add anything to the end-user install path that requires a C++ compiler, a source build, or a JIT
  (CON-07).
- Duplicate weak forms or place backend-specific constructs inside `physics/` (QR-13).
- Hard-code correction coefficients, `ε_protein`, or any fitted parameter in Python.
- Implement COMSOL import/export (N7), transient solves (N3), 3D simulations (N4), or off-axis
  analytes (N5), though the architecture must not preclude adding them later. (3D is solved only in
  Phase 6 benchmarks; see CON-01's NOTE.)
