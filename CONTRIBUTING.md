# Contributing to nanopnp

Thank you for your interest in contributing to `nanopnp`.

`nanopnp` is a pre-alpha, single-maintainer scientific software package. Its core promise is simple:
**never silently return a plausible wrong number**. Most of the conventions below exist to protect
that promise, whether you are fixing a one-line bug or adding a new solver feature.

By submitting a contribution, you agree that it is licensed under the BSD-3-Clause terms in
[`LICENSE`](LICENSE).

## Contribution paths

To keep the project's planning records, specification, and release metadata consistent while
welcoming outside contributions, the repository uses two contribution paths (**two doors**):

- **External pull requests (contributors and collaborators).** Keep your pull request focused on:
  1. **Code and tests** meeting the quality and scientific standards below.
  2. **One short changelog note** in `changelog.d/<short-name>.md` describing what changed for users
     in one or two sentences (see [`changelog.d/README.md`](changelog.d/README.md)). Use any short
     filename that does *not* start with `wp` (that prefix is reserved for internal work packages).
  3. **A completed pull request template** explaining what changed, how you tested it, and the name
     of your changelog note.
  4. **No edits to internal records or protected paths.** Do not edit `CHANGELOG.md`,
     `knowledge/log.md`, `docs/plans/`, `docs/project/`, or `docs/code_reviews/`, and do not invent
     new requirement or review IDs (citing existing IDs is encouraged). Changes to protected paths
     listed in [`SECURITY.md`](SECURITY.md)—such as `.github/`, `pyproject.toml`, `uv.lock`,
     `data/corrections/`, `SPECIFICATION.md`, `specification/`, `CLAUDE.md`, or `.claude/`—will
     fail the required `protected paths` check; open an issue instead if your fix needs one.

  The maintainer reviews external pull requests directly and either merges them or integrates your
  commits (preserving your git authorship) alongside any required specification or record updates.
- **Maintainer sessions.** The maintainer's own development workflow manages work packages,
  specification updates, review registers, and releases. Internal workflow commands documented in
  [`CLAUDE.md`](CLAUDE.md) apply only to those sessions.

`main` maintains a linear commit history and requires pull requests to be up to date before merging.
Rebase your branch onto `main` (or use GitHub's *Update branch* button) rather than merging `main`
into your branch.

## Issues and design discussions

- **Open an issue first** for any change that affects physics, numerical methods, the specification,
  or the public API. Design decisions are settled before implementation, so discussing first saves
  everyone time.
- **Go straight to a pull request** for small, clear improvements: typo fixes, clearer docstrings,
  type annotations, or tighter tests of existing behaviour. (If a packaging or CI fix touches a
  protected path, open an issue describing it instead.)

When filing an issue, choose the form that fits best:

- **Verification finding:** Use this whenever `nanopnp` disagrees with a known answer—an analytic
  benchmark outside tolerance, two current-extraction routes diverging, or an unexpected drop in
  convergence order. Concrete verification evidence is more valuable than a green test suite.
- **Bug report:** Use this for crashes, hangs, installation issues, or runs that fail to reproduce.

You may also see issues labelled `rev` (review items) or `wp` (planned work packages). These are
mirrored from the project's planning and review files under [`docs/project/review/`](docs/project/review/)
and [`docs/plans/`](docs/plans/). Feel free to comment on them with questions or findings—the
maintainer records any settled outcome back in the source files.

## Development setup

`nanopnp` uses [uv](https://docs.astral.sh/uv/) to manage its Python environment and lockfile.
Always run commands through `uv run` rather than calling `pip`, `python`, or `pytest` directly:

```bash
uv sync --all-extras     # create or refresh .venv from uv.lock
uv run pytest            # run the default test suite (Tiers 1 and 2, excluding slow/nightly)
uv run pytest --nightly  # include end-to-end pipeline walks
uv run pytest --slow     # include slow benchmarks
```

`uv sync` also installs `just`; run `uv run just` to list all helper recipes from the
[`justfile`](justfile) (linting, documentation builds, record checks, and the local push gate).

To build the browser workbench front end in [`web/`](web) (output to
`src/nanopnp/gui/workbench/static/`, which is gitignored and bundled into release wheels), you need
[Node.js](https://nodejs.org) 22.12 or later on `PATH`:

```bash
uv run just web
```

End users installing from a release wheel do not need Node.js.

If you prefer a preconfigured environment without installing anything locally, use the VS Code Dev
Container or GitHub Codespaces configuration in [`.devcontainer/`](.devcontainer).

## Quality checks and CI

Before committing, make sure the lockfile, formatting, linting, strict typing, and record checks
pass:

```bash
uv lock --check
uv run ruff check .
uv run ruff format --check .
uv run mypy src/
uv run .claude/scripts/decisions.py --check
```

These checks stop any new problem, and three more run with the tests or the front-end build:

- **Warnings fail tests.** If a test shows a warning that your change causes, fix the cause. If a
  library raises it, add an entry to `filterwarnings` in `pyproject.toml` that matches the
  library's own text, with a comment that names the library.
- **Unused front-end code fails the build.** `uv run just web` runs Biome for style and Knip, which
  reports files, exports, and dependencies that nothing uses.
- **Source files stay under 1,000 lines.** The limit covers `src/` and the TypeScript code in
  `web/src/` and `web/plugins/`. `tests/tier1/architecture/test_file_sizes.py` lists the few longer
  files with their current length. They may shrink but not grow, so split a long file rather than
  adding it to the list.

Never commit a password, token, or private key. To have git check each commit for secrets before it is
made, and each push for a passing local gate, enable the repository's hooks once in your clone:

```bash
git config core.hooksPath .githooks
```

CI scans every commit for secrets again, but by then the commit is public. If the scan stops you on a
value that is not a secret, say so in your pull request, and the maintainer will add an exception. If a
real secret was pushed, follow [*Leaked secrets*](SECURITY.md#leaked-secrets).

Before pushing a branch, you can run the full local push gate (`.claude/hooks/gate.sh run`, or
`uv run just gate`):

```bash
.claude/hooks/gate.sh run
```

This checks your commits for secrets, the lockfile, formatting, linting, types, records, the
front-end build, and the fast per-push test selection
(`uv run pytest -m "(tier1 or tier2) and not ci"`). If your change touches the workbench, it also
runs the quick component tests in `web/tests/`. The slowest tests of both kinds (marked `ci`) and
the browser tests in `tests/gui/` run automatically in GitHub Actions on every pull request that is
ready for review, alongside linting, type checking, and the strict documentation build (`CI result`
is the required status check). A draft pull request runs only linting, type checking, and the
documentation build; mark it ready to run the tests.

After merging to `main`, CI runs the per-push selection again on Linux. The nightly run adds macOS
and Windows, and the nightly and pre-release workflows run the full Tier 1 and Tier 2 suites
(including `nightly` and `slow` tests) across Python 3.12, 3.13, and 3.14. You can always run a
specific `nightly` test directly by naming its file, for example
`uv run pytest tests/tier2/charge/test_charge_2wcd.py`.

Notes on local testing:
- Tests that exercise the optional Gmsh backend fail rather than skip if system OpenGL/X11
  libraries are missing. On Debian or Ubuntu, install them with
  `sudo apt-get install libglu1-mesa libxft2 libxinerama1 libxcursor1` (or `uv run just gmsh-libs`).
- `uv.lock` is committed and CI runs offline against it. If `pyproject.toml` changes, `uv lock`
  must be updated in the same commit.

## Updating a dependency

Locked dependency updates follow a dedicated procedure—including before-and-after numerical
stability checks—documented step by step in
[`docs/project/updating-a-dependency.md`](docs/project/updating-a-dependency.md).

## Developing the browser workbench

With the `gui` extra installed, start the workbench in live-reload development mode:

```bash
uv run nanopnp gui --dev --state charged-tube
```

This serves the workbench on `127.0.0.1` (add `--port` to pick a fixed port) and opens your
browser. Under `--dev`, edits to Python files anywhere in `src/nanopnp/gui/` restart the server
automatically, and an open workbench page tells you that the server restarted. The queue lives
only in the server's memory, so the notice names each build or run that was waiting or running;
queue it again. Edits to the front end in `web/src/`, `web/plugins/` or `web/index.html` do
not restart the server. Instead, `--dev` rebuilds the host or each plugin that the edit reaches
through its imports, usually within a second or two, and an open page then reloads itself. This
needs Node.js and the packages that `uv run just web` installs; without them, `--dev` warns you
and you rebuild by hand. The watch does not type-check, so run `uv run just web` before you
commit. `--state` accepts `empty`, `charged-tube`, `uncharged`, or `refused`. To open an existing project pass its folder to
`nanopnp gui`, or launch directly from a case file with
`uv run python -m nanopnp.gui.workbench.server --dev my.case.yaml`.

To report what you see on the screen, start the workbench with `uv run just comment-mode` (its
arguments go to `nanopnp gui --dev`) and press `Ctrl+Shift+K` to enter Comment Mode. It freezes the
window, lets you pin comments on points, regions or whole views, and saves them with a picture of
the window to `.nanopnp/feedback/`, which git ignores. `uv run just clean-feedback` removes old
bundles. See [`tools/comment-mode/README.md`](tools/comment-mode/README.md).

If you use Claude Code or Antigravity, `/np-qa` sends a read-only agent through the workbench to test
it as a scientist would and file what it finds the same way, and `/np-triage` turns the bundles into
fixes and tests. See [`tools/qa-agent/README.md`](tools/qa-agent/README.md).

Component tests cover what the workbench page does. They live in `web/tests/`, and each one draws a
single view or the whole page in headless Chromium from answers recorded from the server, so no
server needs to run. Run them with `uv run just web-test`, or name a file, as in
`uv run just web-test tests/views/table.test.ts`. If you change what the server sends, record the
answers again with `uv run just web-answers <suite>/<state>`; a unit test compares them with the
server and tells you when they differ. If you change the arguments of a write, record them with
`uv run just web-answers writes`: a component test fails when the page sends a write that the server
would refuse. If a new component test takes more than 3 seconds, give it the
tag `ci`, as in `test("name", { tags: ["ci"] }, async () => { ... })`; it then runs in GitHub Actions
but not before a push.

The browser tests drive the page and a live server together. They live in `tests/gui/` and use
Playwright with Chromium through pytest-playwright. To run either kind locally, install Chromium
once with `uv run playwright install chromium` (or set `NANOPNP_CHROMIUM` to an existing browser
executable). Run the browser tests with
`NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui`. In CI, a failing test of either kind
uploads its trace and screenshot as the `test-results-<leg>` artifact.

## Building the documentation

The documentation site uses MkDocs with Material for MkDocs and `mkdocstrings`. Build it with all
CI checks enabled using:

```bash
uv run just docs
```

Under the hood, this runs:

```bash
uv sync --all-extras --group docs --frozen           # keep --all-extras so extras are not uninstalled
uv run .claude/scripts/decisions.py --check          # check decision and review records
uv run docs/scripts/generate.py                      # build generated references and navigation
uv run .claude/scripts/links.py                      # verify relative links across tracked Markdown
uv run .claude/scripts/user_docs_lint.py             # enforce user-facing documentation style rules
uv run mkdocs build --strict -f mkdocs.generated.yml # fail on any broken link or cross-reference
```

Key rules for documentation:
- User-facing prose follows [`.claude/rules/user-docs.md`](.claude/rules/user-docs.md) (natural
  scientific English, British spelling, no leaked internal IDs, and no raw `$...$` math on MkDocs
  pages), checked automatically by `.claude/scripts/user_docs_lint.py`.
- Reference pages (case file, field document, CLI, exit codes, Python API, and terms) are generated
  directly from the codebase, and the specification and knowledge base are copied in verbatim.
  Never edit files under `docs/_generated/` by hand.
- Every command block tagged `<!-- example: run -->` in [`examples/`](examples/) is executed
  verbatim by the test suite. Never transcribe computed numbers into prose unless a test verifies
  them.

## Scientific and engineering standards

[`SPECIFICATION.md`](SPECIFICATION.md) is the normative reference for requirements, physics,
numerical methods, and verification. When contributing code:

- **Reference the relevant identifier** (such as `FR-`, `PHY-`, `NUM-`, `VER-`, or `VAL-`) in your
  commit message body, pull request description, and test names for physics, numerics, or core
  mechanisms (for example, `test_ver03_ion_wall_function_check_values`).
- **Keep code and specification aligned.** Never change specified behaviour silently. If your
  change alters specified behaviour, explain the clause and rationale in your pull request so the
  specification can be updated alongside it.
- **Never loosen a tolerance to make a test pass.** If a benchmark fails, either the code has a bug
  or the reference target was wrong—and changing a target requires a documented derivation.
- **Never skip, `xfail`, or delete a failing benchmark.** Analytic benchmarks are designed to
  pinpoint errors in individual physics terms.
- **Guard model deviations behind default-off flags.** Any behaviour that departs from the
  validated ePNP-NS model must be opt-in and recorded in the run's provenance manifest.

Tests live in `tests/tier{1,2,3,4}/` (the directory sets the tier marker automatically), and the
browser tests in `tests/gui/` (marked `gui`). The workbench's component tests live in `web/tests/`.
Inside Tiers 1 and 2, put a test in the folder named after the `nanopnp` subpackage it tests, such
as `tests/tier1/mesh/`, with the guards in `architecture/`, the tests of the development tools in
`validation/`, and the worked examples in `tests/tier2/examples/`; give it a name no other test file
has. Tests import shared helpers
absolutely, as in `from tests.gui.gui_server import until`. Tests must not access the network or
require a commercial licence.

## Physics guidelines

Read [`knowledge/index.md`](knowledge/index.md) before modifying any physics code. It documents the
model's verified derivations as well as known errata in the published literature.

**Do not copy model equations, correction functions, or parameters from web summaries.** Several
circulating summaries of ePNP-NS contain sign or coefficient errors. Where published text and the
[model report of the original work](docs/reference/bibliography.md#willems2020comsol) differ, the
model report governs.

All fitted electrolyte parameters belong in data files under `data/corrections/*.yaml`, never
hard-coded in Python.

## Constraints

Pull requests will be rejected if they introduce any of the following:

- Importing `gmsh` on the default import path (it is GPL-2+ and must stay optional), or adding
  dependencies on Triangle, MeshPy, or TetGen.
- Using PyQt anywhere, or adding front-end dependencies with incompatible licences.
- Requiring a C++ compiler, source build, or JIT toolchain on the end-user installation path.
- Hard-coding fitted correction parameters or `ε_protein` in Python source code.
- Adding features explicitly deferred past v1 (COMSOL import/export, transient solves, general 3D
  production solves, or off-axis analytes), though the architecture should not preclude them.
- Using `import *`, `os.path` (use `pathlib`), or `print()` outside CLI output (use `logging`).

## Code style

- Put code that users install in `src/nanopnp/`. Tools that only this repository's tests, scripts, or
  documentation use go in `src/nanopnp_dev/`, which is never installed. Installed code must not
  import it.
- Start every Python module with `from __future__ import annotations`.
- Add full type annotations to every signature in `src/` (`mypy --strict` must pass).
- Write NumPy-style docstrings for all public functions, classes, and methods in `src/` (including
  dunders), plus a one-line module docstring. Omit docstrings on tests and private helpers, and
  write comments only when the code cannot explain *why*.
- Use SI units internally, and include explicit unit suffixes on boundary/API names (e.g.
  `radius_nm`, `bias_V`, `temperature_K`).
- Cite the source of every physical constant and fit coefficient in a comment.
- Use British spelling in prose and identifiers (for example, `licence`, `idealised`,
  `stabilisation`, `colour`, `modelling`).
- Use `pathlib`, f-strings, `logging`, and Pydantic models at serialisation boundaries.
- Write conventional commit messages (`feat:`, `fix:`, `test:`, `docs:`, `chore:`) with any
  relevant specification identifier in the commit body.

Coding agents contributing via the outside door should read [`CLAUDE.md`](CLAUDE.md) for codebase
conventions while following the external contribution rules above.

## Versions and releases

Package versions are derived automatically from git tags via `hatch-vcs`; version numbers are never
hard-coded in `pyproject.toml` or source files.

- **Changelog notes.** Write a short note in [`changelog.d/`](changelog.d/README.md) rather than
  editing [`CHANGELOG.md`](CHANGELOG.md) directly, so concurrent pull requests never conflict on
  the changelog.
- **Automated tagging.** Releases (`vX.Y.0`) mark the completion of a development phase, taking the
  next minor version in merge order. Between releases, `.github/workflows/tag.yml` automatically
  tags merged work packages as `vX.Y.Z-alpha.N` and publishes pre-releases via
  `.github/workflows/release.yml`. Nobody tags work packages by hand.
- **Cutting a release.** At the end of a phase, `uv run .github/scripts/fold_notes.py X.Y.0` folds
  all pending notes from `changelog.d/` into `CHANGELOG.md` and updates `CITATION.cff`. Merging
  that commit triggers the `vX.Y.0` tag and GitHub Release.
- **Shallow clones.** Because `hatch-vcs` reads tags from git history, a shallow clone
  (`--depth 1`) installs with a placeholder version. Run `git fetch --unshallow --tags` to restore
  accurate version resolution.

## Conduct

All participants are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
