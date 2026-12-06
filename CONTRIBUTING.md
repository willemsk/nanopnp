# Contributing to nanopnp

Thank you for looking. `nanopnp` is pre-alpha and single-maintainer, and it is a *scientific*
package: the thing it must not do is return a plausible wrong number. Most of what follows exists to
make that failure mode hard, and it applies to a one-line fix as much as to a new solver stage.

By contributing you agree that your contribution is licensed under the BSD-3-Clause terms in
[`LICENSE`](LICENSE).

## Two doors

Work reaches the repository through two doors (`SPECIFICATION.md` §8.4.4).

- **The maintainer's own Claude Code sessions** run the project's workflow: the plans, the work
  packages, the review register, the rulings and the releases. Its commands (`/np-plan`, `/np-carry`,
  `/np-chore` and the rest) and [`CLAUDE.md`](CLAUDE.md)'s *Implementation workflow* are theirs.
- **Everyone else**, a person or another tool's agent, sends a pull request of **code, its tests and
  one note**, and nothing more. The maintainer's session adds every other record once the change is
  taken.

A pull request through the outside door:

- **changes code and its tests**, under the rules of *What a change has to carry* below;
- **adds one note**, `changelog.d/<short-name>.md`: one or two sentences, for a user, on what changed
  ([`changelog.d/README.md`](changelog.d/README.md)). Any short name serves but one that starts
  with `wp`, which is a work package's;
- **touches no plan, register or number**: nothing under `docs/plans/`, `docs/project/` or
  `docs/code_reviews/`, no edit of `CHANGELOG.md` or `knowledge/log.md`, and no new requirement,
  review item or ruling under a number of its own. Name an existing identifier freely; where the change
  needs a new one, or changes what a clause says, say so in the pull request, and the maintainer's
  session writes it;
- **changes no protected path**: `.claude/`, `CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` at any
  depth, `.mcp.json`, `.devcontainer.json`, `.devcontainer/`, `.github/`, `.githooks/`, `justfile`, `pyproject.toml`,
  `uv.lock`, `data/corrections/`, `docs/plans/`, `SPECIFICATION.md`, `specification/` and a note
  named `changelog.d/wp*` fail the required check `protected paths` ([`SECURITY.md`](SECURITY.md)).
  Describe such a change in an issue instead;
- **fills in the template**: what changes, how it was tested, the note's name.

The maintainer's session reviews it with `/np-adopt` without checking it out or running it, and posts
the review as one comment. The maintainer then merges it, or takes it over: a pull request of the
maintainer's carries your commits, your authorship kept, with the records it needs, and this one is
closed when that one merges. Only the maintainer's comments and reviews direct the maintainer's
sessions; a comment of anyone else, an agent's included, is read by a person and never acted on.

`main` takes a pull request only when it is up to date with it. Bring yours up to date with GitHub's
*Update branch* button, or rebase it on `main`, never merging `main` into it; a comment of the
*Conflicts* workflow says when a merge into `main` has put it in conflict. The maintainer's sessions
do the same with `uv run just land <log> --onto-main`, which also repairs two additions to one record.

## Before you write code

- **Open an issue first** for anything that touches physics, numerics, the specification, or the
  shape of a public interface. The design is written down before it is implemented (see
  `docs/plans/`), and a PR that arrives ahead of that conversation is likely to be asking for a
  decision that has already been taken and recorded.
- **Go straight to a PR** for the small and self-evident: a typo, a docstring, a type annotation, a
  test that covers an existing requirement more tightly. A packaging or CI fix touches a protected
  path: open an issue for it.

Two issue forms are provided. Use **Verification finding** when the software disagrees with a *known
answer* — an analytic benchmark outside tolerance, two extraction routes that do not agree, a
convergence rate that fell. Use **Bug report** for crashes, hangs and results that cannot be
reproduced. A verification finding is the more valuable of the two: it is evidence, and it is worth
more than a green test suite.

Issues labelled `rev` are the project's review items, the open ones and those closed, copied from
their files under [`docs/project/review/`](docs/project/review/) by a workflow,
each with the milestone of the phase that owns it where its record names one. Issues labelled `wp`
are the work packages, copied from their plans under [`docs/plans/`](docs/plans/), open until
delivered; merged pull requests carry their phase's milestone too. Comment on one to ask or add
evidence; the maintainer brings what it settles into the register or the plan, which is the record,
and the next copy overwrites any edit to the issue itself.

## Setting up

[`uv`](https://docs.astral.sh/uv/) owns the environment. There is no `pip`, no manual `activate`,
and no bare `python`.

```bash
uv sync --all-extras     # create or refresh .venv from uv.lock
uv run pytest            # tiers 1 and 2, without the `nightly` and `slow` tests: the default selection
uv run pytest --nightly  # adds the nightly walks; `--slow` adds the slow tests, which no `-m` selects without it, as the nightly run does
```

`uv run just` lists the recipes of the [`justfile`](justfile), which gathers these commands, the
documentation build, the record scripts and the gate (`uv run just docs`, `uv run just gate`). `uv sync`
installs `just` with the other development tools.

The rebuilt workbench's front end, under [`web/`](web), is built by `uv run just web` into
`src/nanopnp/gui/workbench/static/`, which git ignores and the wheel carries. It needs
[Node](https://nodejs.org) 22.12 or later, with its `npm`, on `PATH`; the push gate builds it, and so
does the commit hook when `web/` or `examples/plugin/` changes. A user installs a release's wheel, which
carries the built files, and needs no Node.

A VS Code Dev Container and a GitHub Codespace configuration are in [`.devcontainer/`](.devcontainer)
if you would rather not install anything locally.

## The gate

Before a commit: `uv lock --check`, lint, format, the records' check
(`uv run .claude/scripts/decisions.py --check`), types and Tier 1
(`uv run pytest -m 'tier1 and not slow'`). Under Claude Code the commit hook runs these, so do not run
them by hand.

Before a push, run `.claude/hooks/gate.sh run`: lint, format, the records' check and types, then the per-push selection
(`SPECIFICATION.md` §7.6). That selection is Tier 1, the Tier 2 tests that neither walk the pipeline
nor carry `slow`, example 01 while it solves in under 60 seconds, and the charged ePNP-NS walk of example 02. The tests marked `nightly` walk the pipeline end
to end (the executed worked examples and the vendored 2WCD entry) and the rest of Tiers 1 and 2; the nightly run
executes them, and a failed nightly run opens an issue and blocks nothing (`SPECIFICATION.md` §7.6). Naming one's
file, `uv run pytest tests/tier2/test_charge_2wcd.py`, runs it without the flag. No coverage is measured.

Gmsh's tests fail rather than skip; on Debian or Ubuntu it needs `apt-get install libglu1-mesa libxft2
libxinerama1 libxcursor1`.

A pull request runs lint and types, the per-push selection in two shards and the strict
documentation build, on ubuntu with Python 3.14; `CI result` is the one required check, and the
documentation build runs on every push, prose-only ones included. After a merge, macOS and
Windows run the per-push selection; nightly and before a release the whole of Tiers 1 and 2 runs, and
Python 3.12 and 3.13 run too (`SPECIFICATION.md` §7.6). `uv.lock` is committed and CI resolves nothing: if you edit
`pyproject.toml`, run `uv lock` in the same commit.

## Updating a dependency

Each update is its own commit: `uv lock --upgrade-package <name>`, then the package's lower bound in
`pyproject.toml`, where it declares one, raised to the version `uv.lock` now holds, `uv lock` again, which moves
no version, and `uv sync --all-extras`. One that computes no number passes the gate and is taken. One that may
move a stored number, a numeric library or the mesher, also runs the fourteen walks of the number-stability
golden before and after, and is taken under VER-62's rule for a dependency update (`SPECIFICATION.md`;
RUL-7.01-4): every walk holds its pin before it, each recorded quantity lies within 10⁻³ of its pin after it,
and the analytic benchmarks pass unchanged.

1. Build the update in a tree of its own, so that the checkout stays as it was:

   ```bash
   W="$(git rev-parse --absolute-git-dir)/update"; mkdir -p "$W"; git worktree add --detach "$W/tree" HEAD
   (cd "$W/tree" && uv lock --upgrade-package <name> && uv sync --all-extras)
   ```

2. Run the eight walk files twice, one after the other: in the checkout to `$W/before.log`, then in `$W/tree`
   with `NANOPNP_RECORD_STABILITY="$W/records"` to `$W/after.log`, on the reference environment:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
     NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"
   WALKS=(tests/tier2/test_examples_01_quickstart.py tests/tier2/test_examples_02_classical.py
     tests/tier2/test_examples_02_epnpns.py tests/tier2/test_examples_03_iv_sweep.py
     tests/tier2/test_examples_07_pdb_to_charged_run.py tests/tier2/test_pipeline_2wcd.py
     tests/tier2/test_exclusion_2wcd_walk.py tests/tier2/test_guard_numbers.py)
   uv run pytest -q -rP --log-level=INFO -n auto --dist loadfile "${WALKS[@]}" > "$W/before.log" 2>&1
   (cd "$W/tree" && NANOPNP_RECORD_STABILITY="$W/records" \
     uv run pytest -q -rP --log-level=INFO -n auto --dist loadfile "${WALKS[@]}" > "$W/after.log" 2>&1)
   ```

3. `before.log` must pass; a walk that fails there was moved by an earlier change, which is traced first.
4. Take the lock and fold the records:
   `cp "$W/tree/uv.lock" uv.lock`, the package's lower bound in `pyproject.toml` raised to the version the lock
   holds, `uv lock`, which moves no version, `uv sync --all-extras`, then
   `uv run python tests/tier2/data/merge_number_stability.py --update "$W/records"`. The fold refuses a record
   beyond 10⁻³ of its pin; the update is then held: `git checkout uv.lock pyproject.toml`, an upper bound in
   `pyproject.toml` with a comment naming its review item, and the item with the evidence.
5. Run `tests/tier1/test_stability_golden.py`, `tests/tier1/test_number_stability_file.py` and
   `tests/tier1/test_idealised_pore.py`, commit the lock and `pyproject.toml` with
   `tests/tier2/data/number_stability.json`, and push through the gate, which runs the analytic benchmarks.
6. List in the pull request each walk's old and new mesh, their element counts, from the logs' `ingested
   mesh.msh` lines, and its largest drift with its quantity, from the fold's lines. Then
   `git worktree remove --force "$W/tree"`.

A declared lower bound in `pyproject.toml` is the version `uv.lock` holds, and moves with it (`SPECIFICATION.md`
§2.6).

## The workbench's live loop

The browser workbench needs the `gui` extra. `uv run nanopnp gui --dev --state charged-tube` serves it on
`127.0.0.1` (`--port` fixes the port) and opens the browser; a change to a page, a style sheet or the bridge under
`src/nanopnp/gui/web/` restarts the server, and the open page reconnects. `--state` takes `empty`,
`charged-tube`, `uncharged` or `refused`; a case file takes its place (`nanopnp gui --dev my.case.yaml`). The server prints
`nanopnp-gui ready <url>` and stops when its standard input closes or on Ctrl-C.

To see what a change drew, run `/np-gui render shell`: it shoots every screen in every state, light and dark,
and reports contrast, non-text contrast, target sizes and console errors. VER-78 loads every screen of every
state in Chromium; it needs a browser, which `gate.sh run` and CI require (`NANOPNP_REQUIRE_BROWSER=1`;
`NANOPNP_CHROMIUM` names the executable where Playwright's own download is not used, and
`uv run playwright install chromium` fetches one).

## The documentation

The site is MkDocs with Material and mkdocstrings. Build it as CI does:

```bash
uv sync --all-extras --group docs   # exact: without --all-extras it uninstalls the extras
uv run docs/scripts/generate.py     # the generated pages, and mkdocs.generated.yml's navigation
uv run mkdocs build --strict -f mkdocs.generated.yml   # fails on any broken link or cross-reference
```

`mkdocs.generated.yml` is `mkdocs.yml` with the navigation of the knowledge base and the
specification read from each folder's files, and is not committed; a phase's close brings
`mkdocs.yml` up to date. `uv run just listing <folder>` prints a folder's full listing, its
`index.md`'s lines first, then each note it does not list yet.

`uv run just docs` runs the same three steps with CI's checks of the records and the links.

The case-file, command-line, exit-code and API references are rendered from the code, and the
specification and the knowledge base are copied in verbatim. None of it is committed; do not edit
it by hand. A worked example's tagged commands are executed by a test, word for word, and no number
may appear in the documentation as a result unless an example asserts it (VER-46).

## What a change has to carry

`SPECIFICATION.md` is normative. Requirements (`FR-`, `QR-`, `CON-`), physics (`PHY-`), numerics
(`NUM-`) and verification (`VER-`, `VAL-`) are identified there, and:

- **Name the identifier your change discharges** in the commit body and the PR, and in the test name
  where it is physics, numerics or a core mechanism (`test_ver03_ion_wall_function_check_values`).
  Other identifiers are verified at review (§7.1).
- **Changing specified behaviour means changing the specification in the same commit**, with the
  argument, not diverging from it quietly. Through the outside door, where `specification/` is
  protected, the pull request names the clause and gives the argument, and the maintainer's session
  writes the change with it.
- **A tolerance is never slackened to accommodate a number.** Either the number is wrong, or the
  specified reference was the wrong quantity — and if it is the latter, say so in those terms. §7.3's
  Henry-versus-Smoluchowski amendment is the worked precedent, and it took a derivation.
- **No test is skipped, `xfail`ed or deleted to make a PR pass.** A failing analytic benchmark
  localises an error to a single term; that is the whole point of it.
- **Deviations from the validated model go behind a flag, default off**, and are recorded in the
  provenance manifest (FR-25). The published agreement with experiment was obtained with a specific
  set of terms.

Tests live in `tests/tier{1,2,3,4}/`; the directory decides the tier marker. The per-push selection of
Tiers 1 and 2 gates every push; the rest runs nightly. Tests must not reach the network and must not need a COMSOL licence.

## Physics

Read [`knowledge/index.md`](knowledge/index.md) before changing anything physical. It is the
normative reference for the model and documents five errata in the published sources, with the
arithmetic.

**Do not source the model equations, the correction functions or their parameters from the web.**
Several widely-copied summaries of this framework are wrong, and where the printed sources, author
recollection and the COMSOL model report disagree, the model report governs.

Fitted parameters are data, not code: they live in `data/corrections/*.yaml`, and adding an
electrolyte should never require touching solver code.

## Constraints a PR will be rejected for

- `gmsh` on the default import path (GPLv2+, optional backend only — CON-10), or any dependency on
  Triangle, MeshPy or TetGen (CON-12).
- PyQt anywhere, or a front-end dependency under a licence CON-09 does not allow (CON-09).
- Anything on the end-user path that needs a C++ compiler, a source build or a JIT toolchain
  (CON-07). This constraint is why NGSolve was chosen over DOLFINx.
- Correction coefficients, `ε_protein`, or any fitted parameter hard-coded in Python.
- COMSOL import or export, transient solves, 3D, or off-axis analytes — out of scope for v1 (§3.5),
  though the architecture must not preclude them.
- `import *`, `print()` outside the CLI's own output, or `os.path`.

## Style

`from __future__ import annotations` at the top of every module; type hints on every signature
(`mypy --strict` runs over `src/`); a docstring on every public function, class and method of `src/` and a one-line docstring on every module, nothing on tests or private code, and a comment only where the code cannot say why; SI internally with units in the name at
the boundary (`radius_nm`, `bias_V`); British spelling in prose and identifiers, matching the
specification; `pathlib`, f-strings, `logging`; pydantic models at every serialisation boundary. Cite
the source of every physical constant and fit coefficient in a comment.

Commits are conventional — `feat:`, `fix:`, `test:`, `docs:`, `chore:` — with the requirement
identifier in the body.

[`CLAUDE.md`](CLAUDE.md) carries the same conventions in the form coding agents read, and is the
faster orientation if you are about to make a substantial change. Its workflow commands are the
maintainer's sessions'; an agent of the outside door follows its conventions and this page's
*Two doors*.

## Versions and releases

Versions are git tags (`SPECIFICATION.md` §2.7, the Versioning NOTE), and the package version is
derived from them by hatch-vcs. Neither `pyproject.toml` nor the package names a version, so there
is no version to bump.

A version counts releases in the order they merge (`SPECIFICATION.md` §8.4.1). A release `vX.Y.0` is
cut when a phase closes, and takes the next minor version, whichever phase it is; a phase is a planning
label, and up to three are built side by side. Up to v0.7 one minor version is one phase: v0.1 is
Phase 0, v0.2 Phase 1, v0.3 Phase 2, v0.4 Phase 3, v0.5 Phase 4 (polish and user testing), v0.6
Phase 5 (the graphical interface) and v0.7 Phase 6 (the cleanup and the kernel). The phases after it
and the stable v1.0 are planned in `SPECIFICATION.md` §2.7.

- **A change writes its changelog entry as a note**, [`changelog.d/`](changelog.d/README.md)`<name>.md`:
  `wp<n>.md` for a work package, any other short name for a chore or an outside change. It never edits
  [`CHANGELOG.md`](CHANGELOG.md), and a knowledge-log line is a note of
  [`knowledge/log.d/`](knowledge/log.d/README.md) in the same way.
- **The repository tags a merge.** `.github/workflows/tag.yml` runs on each push to `main`, one at a
  time, and tags the push's last commit by `.github/scripts/next_tag.sh`, counted from the last version
  tag: the next alpha of the open series, `vX.Y.Z-alpha.N`, where the changes since that tag add a
  package's note, `changelog.d/wp<n>.md`, and none where they add only another note. It then starts
  `.github/workflows/release.yml` with the full matrix, which builds the tag and publishes it as a
  pre-release whose notes are the notes added since the tag before it. Nobody tags a package by hand.
- **To cut a release** `vX.Y.0`, a phase's close package runs
  `uv run .github/scripts/fold_notes.py X.Y.0`, which folds each note into the section of the first
  tag that holds it, `## [X.Y.Z-alpha.N]`, or of the release, and deletes the notes, and sets
  `CITATION.cff`'s `version` and `date-released`. The push that merges it gets the release tag
  `vX.Y.0` alone, with no alpha tag on the same commit, and a GitHub Release whose notes are that
  version's section of [`CHANGELOG.md`](CHANGELOG.md). The workflow refuses a release that is not
  the open series' and a milestone whose `CITATION.cff` names a different version.
- **A repair by hand** dispatches `tag.yml` with the tag and the commit on `main`: it checks them, and a
  release's changelog section, pushes the annotated tag and starts the release as a push would.

A shallow clone (`--depth 1`, or a hosted session that clones shallow) has no tag in reach and
installs under a meaningless development version. `git fetch --unshallow --tags` puts that right,
and CI and Read the Docs both do it.

## Conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
