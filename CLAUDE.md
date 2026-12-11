# Project: nanopnp

Open-source Python reimplementation of the **ePNP-NS** framework for biological nanopores
(Willems et al., *Nanoscale* **12**, 16775–16795, 2020), replacing a COMSOL workflow.
2D-axisymmetric steady state; structure → mesh → solve → analyse. Python 3.12–3.14, developed on 3.14.

## Before doing anything

- **Read `knowledge/index.md`**, the verified knowledge base.
- **`SPECIFICATION.md` is normative** (`FR-`, `QR-`, `CON-`, `PHY-`, `NUM-`, `VER-`, `VAL-`): the map
  to `specification/` and the dated rulings in `specification/history/`, read on demand.
  `uv run .claude/scripts/clause.py <ID>` prints a clause. Cite the identifier you implement or test.
  A change to specified behaviour changes the specification in the same commit.
- **Never web-search the model equations, correction functions or parameters**: popular summaries are
  wrong. §4 of `SPECIFICATION.md` governs the equations, backed by `knowledge/01-physics-epnpns/`;
  where sources disagree, the COMSOL model report governs (§1.6). Web search is fine for library
  versions and APIs (prefer Context7) and for literature newer than the knowledge base.
- **Rules by path.** `.claude/rules/physics-numerics.md` and `.claude/rules/python.md` load when you
  read or edit a file they cover; the second governs prose in code (§8.4.2). A session that writes
  only Markdown reads them explicitly.

## Setup

`uv` owns the environment: no `pip`, no manual `activate`, no bare `python` or `pytest`; `uv run
<anything>` is the only way to run code.

- `uv sync --all-extras` creates or refreshes `.venv` from `uv.lock`; in a session with a stale
  `.venv`, add `--frozen` to install `uv.lock` as it is. The gate and CI fail on a stale lock.
- `uv add [--group dev] <pkg>` adds a dependency. After a hand edit of `pyproject.toml`, run `uv lock`.

## Commands

| Command | Purpose |
|---|---|
| `uv run pytest` | Default: Tiers 1–2 without `nightly` and `slow` tests |
| `uv run pytest --nightly` / `--slow` | Add the `nightly` walks / `slow` tests, which no `-m` selects without the flag; a test marked both needs `--slow` alone; naming a `nightly` test's file runs it without the flag |
| `uv run pytest -n auto --dist loadfile` | Parallel; set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` to 1 |
| `uv run pytest -m tier1` / `-m tier3` / `--slow -m slow` | Unit / reference comparison / benchmarks (the last two not gated) |
| `uv run pytest -m "(tier1 or tier2) and not ci"` | The push gate's tests: the browser tests and the heaviest Tier 2 benchmarks, marked `ci`, run in CI |
| `uv run ruff check . && uv run ruff format .`; `uv run mypy src/` | Lint and format; strict types |
| `uv run nanopnp --env` | Resolved environment and data locations |
| `uv run just docs` | Strict documentation build with CI's `docs` checks (VER-45) |
| `uv run just` | Lists the recipes; none commits or pushes |

**The gate.** The commit hook, `.claude/hooks/gate.sh`, runs lint, format, the records' check and
types before each `git commit` Claude Code makes, and no test (RUL-p822-1). Do not run them by hand
first: a manual run writes no stamp, so the hook repeats them. A push needs `gate.sh run` to pass on
its tree: the per-push selection less the `ci` tests, the browser tests and the heaviest Tier 2
benchmarks, which CI's pull-request legs run (RUL-p822-2). A main session runs it through `just land`,
and a helper of `/np-carry` only commits (§8.2.56 BF11; `.claude/workflow/core.md`, *Gate and push*). A
change confined to Markdown and `.claude/`, but `.claude/scripts/decisions.py`, runs only ruff, the
decisions check and, at the push gate, the `records` tests (`.github/scripts/prose-only.sh`).

## Project structure

`src/nanopnp/` has one subpackage per module of SPECIFICATION.md §5.1, whose table says what each
holds: read it before placing new code. `io/` is the base layer and imports only `core` at run
time; `api/` sits above `sweep/`; `cli/` and `gui/` are thin shells that hold no physics. Outside
it: `data/corrections/*.yaml` (fitted parameters, shipped in the wheel) and `docs/plans/`
(planning, not requirements; `SPECIFICATION.md` wins).

A stage takes typed inputs and emits a typed, serialisable artefact that carries a content hash.
Every stage stays independently invocable, cancellable and introspectable (FR-27).

## Testing

A test's directory, `tests/tier{1,2,3,4}/`, decides its tier (§7.1).

| Tier | Content | Runtime | When |
|---|---|---|---|
| 1 | Unit and property tests (VER-01 … VER-11) | seconds | every push |
| 2 | Analytic benchmarks (VER-12 … VER-22) | minutes | every push |
| 3 | Cross-implementation comparison (VAL-01 … VAL-06, VAL-16, VAL-17) | hours | nightly, recorded not gated |
| 4 | Experimental reproduction (VAL-07 … VAL-14) | hours | before a tagged release |

- **The test scope** (§7.1; §8.2.13 N1): write a test only for physics and numerics, core
  mechanisms, and the licence and architecture guards (CON-10, CON-12, VER-61, VER-65, VER-79, no
  backend import). Each entry point keeps a thin smoke test. Test a refusal only where it is a
  numerical or physical gate.
- A new test's name or first line says which silent failure it catches, for example
  `test_ver03_ion_wall_function_check_values`.
- Name a requirement identifier in a test only where the requirement is physics, numerics or a core
  mechanism; review verifies the others (§7.1; N3).
- No tolerance is slackened and no kept test is weakened.
- Fix Tier 2 before you chase a Tier 3 discrepancy.
- Tests use no network and no COMSOL licence. Tier 3 reads archived reference data.

## Provenance and reproducibility

The case file (`schema: nanopnp/case/v0.8`) is the unit of reproducibility. Every artefact carries a
content hash over its payload and producing parameters: its cache key. Every result carries a
manifest (FR-25, §5.3.3) holding the input hashes, library versions, mesh hash, solver settings,
stabilisation mode, correction file versions and **every switch set away from the validated
default**. A result whose manifest cannot reconstruct the run is not a result.

## Implementation workflow

One work package per PR, green on Tiers 1–2 before the next one in its stream; up to three streams,
one phase each, each with its position page `docs/plans/phase-<n>/current.md`. §8.4.4 holds the
workflow's rules and pauses; §8.4.5 the agents, the models and the kept scripts. A choice put to the
author follows `.claude/workflow/author.md`.

- `/np-plan <project | phase n | amend n | wp n> [review]` puts the decisions to the author and
  commits the plan, or reviews it and summarises it for approval. A package's plan is its own PR,
  `docs: plan WP<n>: <title>`, which the author approves by merging.
- `/np-implement [wp <n>]` builds the plan, gates, pushes and opens the PR.
- `/np-ship [wp <n> | phase <n>]` runs the `/code-review` hunt in the main session, has
  `np-reviewer` review the package and the hunt's findings and fix them once, and drives CI to
  green. The repository tags the merge; a phase's close folds the notes for the release.
- `/np-carry wp <n>` runs all three in one session through fresh helpers, which commit; its main
  session lands each hand-back with `just land`, with `--onto-main` where the branch is behind
  `main`.
- A package's build, or a code chore's, may run two lanes in worktrees where the author chose it
  before planning (`.claude/workflow/lanes.md` says when the split pays).
- `/np-chore <what>` makes one change no package owns, in its own session, as a `chore:` PR the
  author merges. `/np-adopt <pr> [take]` reviews an outside PR (code, tests and one note) without
  checking it out; with `take`, a chore cherry-picks its reviewed commits and adds the records.

**Models:** by role, fixed in `.claude/agents/` (§8.4.5). `/np-plan` asks first, and plans on Fable 5.2
at high effort, or on Opus 5.5 at xhigh when Fable's quota is spent; under `/np-carry`, a later plan
helper runs on the model the author picks for it, Sonnet, Opus or Fable at high. Opus 5.5 at high
builds and reviews; Sonnet 5.5 at medium ships, fixing a red CI's format and lint alone, and runs
`/np-carry`'s main session. Every session and agent names its effort. A scoped item goes to a
Sonnet 5.5 sub-agent; Haiku 5.5 takes only mechanical, repetitive, fully specified work under 100k
tokens of context.

**Code review reports** go to `docs/code_reviews/`, named after their unit as §8.4.6 says:
`wp6.17.md` for a package, `pr641.md` for a chore, `-2` on a second report.

**Open items** (§8.4.6) outlive the session that found them: a deferral to a later package, a doubt
only the author can settle, or a finding whose fix is more than a small edit. Each is a file
`docs/project/review/REV-<unit>-<k>.md` (`REV-6.17-1`, `REV-p641-1` for a chore) until the commit
that resolves it sets its `status` to `fixed`. A small finding, a doubt among them whose fix moves
no ruling, gets no item: the session that finds it fixes it, and a review, a ship or a chore is not
done until it does (§8.2.58 BH1). A PR body is never the only record of an open item.

## Git

- Conventional commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`), with the identifier in the
  body (`VER-03`).
- A version is a git tag, never a number in `pyproject.toml` or the package (§2.7). The repository
  tags each merge; a session tags nothing (§8.4.1; `CONTRIBUTING.md`, *Versions and releases*).
- `main` keeps a linear history. Rebase a branch on `main`, never merge `main` into it, and push a
  rebased branch with `--force-with-lease` (`.claude/workflow/core.md`, *Gate and push*).

## Durable learnings

Write a durable fact, with its source, as a concept in the relevant `knowledge/` directory, new or
existing, by `knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`:

- Mark each claim `[tested: <test>]`, naming a test in scope, or `[verified]`, with a source footnote.
- A new concept is `knowledge/<folder>/<slug>.md`, with no number in its name or title, and `title`
  and `description` in its front matter.
- Its log line is a note, `knowledge/log.d/<date>-<name>.md`. Never edit `knowledge/log.md` or add a
  line to an `index.md`: a phase's close folds the notes into the log (`knowledge/log.d/README.md`)
  and writes the listing (`uv run just listing <folder>`).

Status and scope opinions belong in the specification.

## Do NOT

- Import `gmsh` on the default path. It is GPLv2+ and an optional backend only (CON-10, ADR-002).
- Depend on Triangle, MeshPy or TetGen (CON-12).
- Use PyQt, or a front-end dependency under a licence CON-09 does not allow (CON-09).
- Add anything to the end-user path that needs a C++ compiler, a source build or a JIT (CON-07).
- Write the weak forms twice, or put backend-specific constructs in `physics/` (QR-13).
- Hard-code correction coefficients, `ε_protein` or any fitted parameter in Python.
- Add COMSOL import or export (N7), transient solves (N3), 3D (N4) or off-axis analytes (N5). The
  architecture must not preclude them. 3D is solved in Phase 6's benchmarks alone (CON-01's NOTE).
