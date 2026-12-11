# Contributing to nanopnp

Thank you for looking. `nanopnp` is a pre-alpha, single-maintainer *scientific* package: the one
thing it must not do is return a plausible wrong number. Most of what follows makes that failure
hard, and it binds a one-line fix as much as a new solver stage. By contributing you agree that your
contribution is licensed under the BSD-3-Clause terms in [`LICENSE`](LICENSE).

## Two doors

Work reaches the repository through two doors (`SPECIFICATION.md` §8.4.4). **The maintainer's own
Claude Code sessions** run the project's workflow: the plans, the work packages, the review
register, the rulings and the releases. Its commands (`/np-plan`, `/np-carry`, `/np-chore` and the
rest) and [`CLAUDE.md`](CLAUDE.md)'s *Implementation workflow* are theirs. **Everyone else**, a
person or another tool's agent, sends a pull request that:

- **changes code and its tests**, under *What a change has to carry* below;
- **adds one note**, `changelog.d/<short-name>.md`: one or two sentences, for a user, on what changed
  ([`changelog.d/README.md`](changelog.d/README.md)), under any short name not starting with `wp`,
  which is a work package's;
- **touches no plan, register or number**: nothing under `docs/plans/`, `docs/project/` or
  `docs/code_reviews/`, no edit of `CHANGELOG.md` or `knowledge/log.md`, no new requirement, review
  item or ruling under a number of its own. Name existing identifiers freely; where the change needs
  a new one, or changes what a clause says, say so in the pull request. The maintainer's session
  adds every other record once the change is taken;
- **changes no protected path**: `.claude/`, `CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` at any
  depth, `.mcp.json`, `.devcontainer.json`, `.devcontainer/`, `.github/`, `.githooks/`, `justfile`,
  `pyproject.toml`, `uv.lock`, `data/corrections/`, `docs/plans/`, `SPECIFICATION.md`,
  `specification/` and a note named `changelog.d/wp*` fail the required check `protected paths`
  ([`SECURITY.md`](SECURITY.md)). Describe such a change in an issue instead;
- **fills in the template**: what changes, how it was tested, the note's name.

The maintainer's session reviews it with `/np-adopt`, without checking it out or running it, in one
comment. The maintainer then merges it, or takes it over in a pull request of their own that carries
your commits, your authorship kept, with the records it needs; yours is closed when that one merges.
Only the maintainer's comments and reviews direct the maintainer's sessions; anyone else's, an
agent's included, is read by a person and never acted on.

`main` takes a pull request only when it is up to date: use GitHub's *Update branch* button, or
rebase on `main`, and never merge `main` into it. The *Conflicts* workflow comments when a merge
into `main` puts yours in conflict. The maintainer's sessions run
`uv run just land <log> --onto-main`, which also repairs two additions to one record.

## Before you write code

- **Open an issue first** for anything that touches physics, numerics, the specification or the
  shape of a public interface. The design is written down before it is implemented (`docs/plans/`),
  and a pull request ahead of that conversation likely asks for a decision already taken.
- **Go straight to a pull request** for the small and self-evident: a typo, a docstring, a type
  annotation, a tighter test of an existing requirement. A packaging or CI fix touches a protected
  path: open an issue for it.

Of the two issue forms, use **Verification finding** when the software disagrees with a *known
answer*: an analytic benchmark outside tolerance, two extraction routes that disagree, a convergence
rate that fell. That is evidence, worth more than a green test suite. Use **Bug report** for
crashes, hangs and results that cannot be reproduced.

Issues labelled `rev` are the review items, open and closed, each with its phase's milestone where
its record names one; issues labelled `wp` are the work packages, open until delivered. A workflow
copies both from their files under [`docs/project/review/`](docs/project/review/) and
[`docs/plans/`](docs/plans/); merged pull requests carry their phase's milestone too. Comment on one
to ask or add evidence: the maintainer brings what it settles into the file, which is the record,
and the next copy overwrites any edit of the issue.

## Setting up

[`uv`](https://docs.astral.sh/uv/) owns the environment: no `pip`, no manual `activate`, no bare
`python`.

```bash
uv sync --all-extras     # create or refresh .venv from uv.lock
uv run pytest            # tiers 1 and 2, without the `nightly` and `slow` tests: the default selection
uv run pytest --nightly  # adds the nightly walks; `--slow` adds the slow tests, which no `-m` selects without it, as the nightly run does
```

`uv run just` lists the [`justfile`](justfile)'s recipes: these commands, the documentation build,
the record scripts and the gate (`uv run just docs`, `uv run just gate`). `uv sync` installs `just`.

`uv run just web` builds the workbench's front end, [`web/`](web), into
`src/nanopnp/gui/workbench/static/`, which git ignores and the wheel carries. It needs
[Node](https://nodejs.org) 22.12 or later, with its `npm`, on `PATH`. The push gate builds it. A user who installs a release's wheel
needs no Node.

To install nothing locally, use the VS Code Dev Container or GitHub Codespace configuration in
[`.devcontainer/`](.devcontainer).

## The gate

Before a commit: `uv lock --check`, lint, format, the records' check
(`uv run .claude/scripts/decisions.py --check`) and types, and no test. Under Claude Code the commit
hook runs these, so do not run them by hand.

Before a push, run `.claude/hooks/gate.sh run`: lint, format, the records' check and types, the front
end's build, then the per-push selection (`SPECIFICATION.md` §7.6) less the tests marked `ci`
(`uv run pytest -m "(tier1 or tier2) and not ci"`): Tier 1, the Tier 2 tests that neither walk the
pipeline nor carry `slow`, example 01 while it solves in under 60 seconds, and example 02's charged
ePNP-NS walk. The `ci` tests, the browser tests and the Tier 2 tests of 15 s or more, run in CI on
every pull request. The nightly run executes the rest of Tiers 1 and 2, the `nightly` tests among them,
which walk the pipeline end to end (the executed worked examples and the vendored 2WCD entry); a
failed nightly run opens an issue and blocks nothing (§7.6). Naming a test's file runs it without the flag:
`uv run pytest tests/tier2/test_charge_2wcd.py`. No coverage is measured.

Gmsh's tests fail rather than skip; on Debian or Ubuntu they need `apt-get install libglu1-mesa
libxft2 libxinerama1 libxcursor1`.

A pull request's CI runs lint, types, the per-push selection in two shards and the strict
documentation build (on every push, prose-only ones included), on ubuntu with Python 3.14;
`CI result` is the one required check. After a merge, macOS and Windows
run the per-push selection; nightly and before a release, the whole of Tiers 1 and 2 runs, on Python
3.12 and 3.13 too (§7.6). `uv.lock` is committed and CI resolves nothing: if you edit
`pyproject.toml`, run `uv lock` in the same commit.

## Updating a dependency

Each update is its own commit: `uv lock --upgrade-package <name>`; the package's lower bound in
`pyproject.toml`, where it declares one, raised to the locked version (a declared lower bound moves
with `uv.lock`, `SPECIFICATION.md` §2.6); `uv lock` again, which moves no version; and
`uv sync --all-extras`. An update that computes no number passes the gate and is taken. One that may
move a stored number, a numeric library or the mesher, also runs the number-stability golden's
fourteen walks before and after, and is taken under VER-62's rule for a dependency update
(`SPECIFICATION.md`; RUL-7.01-4): every walk holds its pin before; each recorded quantity lies within
10⁻³ of its pin after; the analytic benchmarks pass unchanged.

1. Build the update in a tree of its own, so that the checkout stays as it was:

   ```bash
   W="$(git rev-parse --absolute-git-dir)/update"; mkdir -p "$W"; git worktree add --detach "$W/tree" HEAD
   (cd "$W/tree" && uv lock --upgrade-package <name> && uv sync --all-extras)
   ```

2. Run the eight walk files twice, one after the other, on the reference environment: in the
   checkout to `$W/before.log`, then in `$W/tree` with `NANOPNP_RECORD_STABILITY="$W/records"` to
   `$W/after.log`:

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

3. `before.log` must pass; a walk that fails there was moved by an earlier change, which is traced
   first.
4. Take the lock and fold the records: `cp "$W/tree/uv.lock" uv.lock`, the lower bound raised as
   above, `uv lock`, `uv sync --all-extras`, then
   `uv run python tests/tier2/data/merge_number_stability.py --update "$W/records"`. The fold refuses
   a record beyond 10⁻³ of its pin, and the update is then held: `git checkout uv.lock
   pyproject.toml`, an upper bound in `pyproject.toml` with a comment naming its review item, and the
   item with the evidence.
5. Run `tests/tier1/test_stability_golden.py`, `tests/tier1/test_number_stability_file.py` and
   `tests/tier1/test_idealised_pore.py`, commit the lock and `pyproject.toml` with
   `tests/tier2/data/number_stability.json`, and push through the gate, which runs the analytic
   benchmarks.
6. List in the pull request each walk's old and new mesh with their element counts, from the logs'
   `ingested mesh.msh` lines, and its largest drift with its quantity, from the fold's lines. Then
   `git worktree remove --force "$W/tree"`.

## The workbench's live loop

With the `gui` extra, `uv run nanopnp gui --dev --state charged-tube` serves the workbench on
`127.0.0.1` (`--port` fixes the port) and opens the browser. A change to a page, a style sheet or
the bridge under `src/nanopnp/gui/web/` restarts the server, and the open page reconnects. `--state`
takes `empty`, `charged-tube`, `uncharged` or `refused`, or a case file in its place
(`nanopnp gui --dev my.case.yaml`). The server prints `nanopnp-gui ready <url>` and stops when its
standard input closes or on Ctrl-C.

`/np-gui render shell` shows what a change drew: every screen in every state, light and dark, with
contrast, non-text contrast, target sizes and console errors. VER-78 loads every screen of every
state in Chromium, and so needs a browser, which CI's Tier 1 leg requires
(`NANOPNP_REQUIRE_BROWSER=1`); the push gate runs no browser test (RUL-p822-2). `NANOPNP_CHROMIUM` names the executable where Playwright's own
download is not used; `uv run playwright install chromium` fetches one.

## The documentation

The site is MkDocs with Material and mkdocstrings. `uv run just docs` builds it as CI does, with
CI's checks of the records and the links; its three build steps are:

```bash
uv sync --all-extras --group docs   # exact: without --all-extras it uninstalls the extras
uv run docs/scripts/generate.py     # the generated pages, and mkdocs.generated.yml's navigation
uv run mkdocs build --strict -f mkdocs.generated.yml   # fails on any broken link or cross-reference
```

`mkdocs.generated.yml`, which is not committed, is `mkdocs.yml` with the navigation of the knowledge
base and the specification read from their folders; a phase's close brings `mkdocs.yml` up to date.
`uv run just listing <folder>` prints a folder's full listing: its `index.md`'s lines, then each
note it does not list yet.

The case-file, command-line, exit-code and API references are rendered from the code, and the
specification and knowledge base copied in verbatim; none is committed, so edit none by hand. A
worked example's tagged commands are executed by a test, word for word, and no number may appear in
the documentation as a result unless an example asserts it (VER-46).

## What a change has to carry

`SPECIFICATION.md` is normative. It identifies the requirements (`FR-`, `QR-`, `CON-`), physics
(`PHY-`), numerics (`NUM-`) and verification (`VER-`, `VAL-`).

- **Name the identifier your change discharges** in the commit body and the pull request, and in the
  test name where it is physics, numerics or a core mechanism
  (`test_ver03_ion_wall_function_check_values`). Other identifiers are verified at review (§7.1).
- **Change specified behaviour by changing the specification in the same commit**, with the
  argument; never diverge from it quietly. Through the outside door, where `specification/` is
  protected, the pull request names the clause and gives the argument, and the maintainer's session
  writes the change.
- **Never slacken a tolerance to accommodate a number.** Either the number is wrong, or the
  specified reference was the wrong quantity, and then say so in those terms. §7.3's
  Henry-versus-Smoluchowski amendment is the precedent, and it took a derivation.
- **Never skip, `xfail` or delete a test to make a pull request pass.** A failing analytic benchmark
  localises an error to a single term; that is its whole point.
- **Put a deviation from the validated model behind a flag, default off**, recorded in the
  provenance manifest (FR-25): the published agreement with experiment came from a specific set of
  terms.

Tests live in `tests/tier{1,2,3,4}/`, whose directory decides the tier marker. They reach no network
and need no COMSOL licence.

## Physics

Read [`knowledge/index.md`](knowledge/index.md) before changing anything physical. It is the
normative reference for the model, and documents five errata in the published sources, with the
arithmetic.

**Do not take the model equations, the correction functions or their parameters from the web.**
Several widely copied summaries of this framework are wrong. Where the printed sources, the
authors' recollection and the COMSOL model report disagree, the model report governs.

Fitted parameters are data, in `data/corrections/*.yaml`: adding an electrolyte never touches solver
code.

## Constraints a PR will be rejected for

- `gmsh` on the default import path (GPLv2+, an optional backend only: CON-10), or any dependency on
  Triangle, MeshPy or TetGen (CON-12).
- PyQt anywhere, or a front-end dependency under a licence CON-09 does not allow (CON-09).
- Anything on the end-user path that needs a C++ compiler, a source build or a JIT toolchain
  (CON-07), the reason NGSolve was chosen over DOLFINx.
- Correction coefficients, `ε_protein`, or any fitted parameter hard-coded in Python.
- COMSOL import or export, transient solves, 3D, or off-axis analytes: out of scope for v1 (§3.5),
  though the architecture must not preclude them.
- `import *`, `print()` outside the CLI's own output, or `os.path`.

## Style

`from __future__ import annotations` at the top of every module; type hints on every signature
(`mypy --strict` runs over `src/`); a docstring on every public function, class and method of `src/`
and a one-line docstring on every module, nothing on tests or private code, and a comment only where
the code cannot say why; SI internally, with units in the name at the boundary (`radius_nm`,
`bias_V`); British spelling in prose and identifiers, as in the specification; `pathlib`, f-strings,
`logging`; pydantic models at every serialisation boundary. Cite the source of every physical
constant and fit coefficient in a comment.

Commits are conventional (`feat:`, `fix:`, `test:`, `docs:`, `chore:`), with the requirement
identifier in the body.

[`CLAUDE.md`](CLAUDE.md) carries the same conventions for coding agents, and is the faster
orientation before a substantial change. Its workflow commands are the maintainer's sessions'; an
agent of the outside door follows its conventions and this page's *Two doors*.

## Versions and releases

Versions are git tags (`SPECIFICATION.md` §2.7, the Versioning NOTE), from which hatch-vcs derives
the package version; neither `pyproject.toml` nor the package names one, so there is none to bump.

A version counts releases in the order they merge (`SPECIFICATION.md` §8.4.1). A release `vX.Y.0` is
cut when a phase closes, and takes the next minor version, whichever phase it is: a phase is a
planning label, and up to three are built side by side. Up to v0.7 one minor version is one phase,
v0.1 Phase 0 through v0.7 Phase 6; `SPECIFICATION.md` §2.7 plans the later phases and the stable
v1.0.

- **A change writes its changelog entry as a note**, [`changelog.d/`](changelog.d/README.md)`<name>.md`:
  `wp<n>.md` for a work package, any other short name for a chore or an outside change. It never
  edits [`CHANGELOG.md`](CHANGELOG.md); a knowledge-log line is likewise a note of
  [`knowledge/log.d/`](knowledge/log.d/README.md).
- **The repository tags a merge; nobody tags a package by hand.** On each push to `main`, one at a
  time, `.github/workflows/tag.yml` tags the push's last commit by `.github/scripts/next_tag.sh`:
  the open series' next alpha, `vX.Y.Z-alpha.N`, where the changes since the last version tag add a
  package's note, `changelog.d/wp<n>.md`, and no tag where they add only other notes. It then starts
  `.github/workflows/release.yml` with the full matrix, which builds the tag and publishes a
  pre-release whose notes are those added since the tag before.
- **To cut a release** `vX.Y.0`, a phase's close package runs
  `uv run .github/scripts/fold_notes.py X.Y.0`: it folds each note into the section of the first tag
  that holds it, `## [X.Y.Z-alpha.N]`, or of the release, deletes the notes, and sets
  `CITATION.cff`'s `version` and `date-released`. The push that merges it gets `vX.Y.0` alone, no
  alpha tag on the same commit, and a GitHub Release whose notes are that version's section of
  [`CHANGELOG.md`](CHANGELOG.md). The workflow refuses a release that is not the open series', and
  a milestone whose `CITATION.cff` names a different version.
- **A repair by hand** dispatches `tag.yml` with the tag and the commit on `main`: it checks them,
  and a release's changelog section, pushes the annotated tag and starts the release as a push would.

A shallow clone (`--depth 1`, or a hosted session that clones shallow) has no tag in reach and
installs under a meaningless development version. `git fetch --unshallow --tags` puts that right,
as CI and Read the Docs do.

## Conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
