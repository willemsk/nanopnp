---
type: Specification
title: "7.6 Continuous integration"
description: "Maps each CI trigger, a pull request, a push to main, or the nightly run, to the tiers and platforms it runs."
---

### 7.6 Continuous integration

| Trigger | Tiers run |
|---|---|
| A pull request that is ready: marked ready, or pushed to while it is | The per-push selection (Tier 1; Tier 2 without `nightly` or `slow`) the browser suite and the component tests (§7.1) in legs of their own, on ubuntu, Python 3.14; its `CI result` is the one check a merge requires (RUL-p988-7) |
| A push to a draft pull request | No test: the last row's checks, ruff and mypy, reported as `draft result` (RUL-p988-7) |
| A dispatch with `early: true` | A ready pull request's legs on a branch, reported as `early result`, for a session whose pull request is still a draft (§8.4.4; RUL-p988-7) |
| A push to `main` | The per-push selection on ubuntu, Python 3.14; macOS and Windows run nightly (RUL-8.30-7). A dispatch without `full`, a phase close's check, runs it on ubuntu, macOS and Windows (§8.4.4; §8.2.50 AZ8) |
| Nightly | 1 and 2 in full (`--nightly`, and `--slow` for the `slow` tests) on ubuntu, macOS and Windows, Python 3.14; from WP12.03 a few points of VAL-16 and VAL-17, whose miss fails the run unless a ruling accepts it (RUL-P12.1-2, RUL-12.03-5; the NOTE on the comparison); the rest of 3, and 1 on Python 3.12 and 3.13 on the three platforms, recorded and not gated; a failed run opens an issue and blocks nothing |
| Before a tagged release | 1 and 2 in full (`--nightly`, and `--slow` for the `slow` tests), Python 3.12 to 3.14, on the three platforms; 3 on ubuntu, Python 3.14, recorded and not gated. From WP12.03 the full set of VAL-10, VAL-16 and VAL-17 gates a release, with the measured currents of Tier 4 compared and reported in the same run (§7.5; RUL-P12.1-2, RUL-P12.1-7): it runs on the close's tree before the merge, and on no tag (the NOTE on the comparison) |
| Every pull request, from the base branch | `protected paths` (`.github/workflows/guard.yml`, on `pull_request_target`, checking out nothing): it fails where a pull request whose author is not the repository's owner changes `.claude/`, `CLAUDE.md`, `CLAUDE.local.md` or `AGENTS.md` at any depth, `.mcp.json`, `.devcontainer.json`, `.devcontainer/`, `.github/`, `.githooks/`, `justfile`, `pyproject.toml`, `uv.lock`, `data/corrections/`, `records/`, `SPECIFICATION.md` or `specification/`, the paths `.github/CODEOWNERS` names, or a package's note, `changelog.d/wp*`, which earns an alpha tag at the merge (§8.2.67 BQ1, BQ2). Dependabot alone may change `.github/workflows/` and `.github/actions/`, from a branch of this repository (the NOTE on actions) |
| Every push, prose-only pushes included | The strict documentation build of VER-45; `.claude/scripts/decisions.py --check` and `ruff`, which the gate also runs at every commit; the scan for secrets and the check of the actions' lockfile (their NOTEs below); and `.claude/scripts/links.py`, every relative link of the tracked Markdown. A prose-only push changes only Markdown, the history's holds files (`holds-now.yaml`, `*.holds.yaml`), the development records in `records/` and the workflow under `.claude/`, but `.claude/scripts/decisions.py`, which a test loads (`.github/scripts/prose-only.sh`; §8.2.56 BF11; RUL-0.1173-1) |

The per-push selection is Tier 1, the Tier 2 tests that neither walk the pipeline nor carry `slow`,
example 01 while its solve takes under 60 s, and one charged walk, example 02's ePNP-NS pore with
its VER-62 golden (§8.2.13 N4). Each leg that runs Tier 1 builds the front end first, `uv run just
web`, and then runs the server's self-test, `nanopnp gui --selftest`, on its platform (RSK-13): a
pull request's Tier 1 leg, the ubuntu leg of a push to `main`, each platform in the nightly run, in
the run a phase's close dispatches and in the run before a release.

Every pipeline run, a walk stopped before the end included, SHALL write a provenance manifest recording input hashes, library versions, mesh hash,
solver settings, stabilisation mode and correction parameter file versions (FR-25).

NOTE (a gated test's runtime; WP33): every push pays for the tests of
Tiers 1 and 2, so their runtime is a cost. It is reduced by sharing identical
work, by dropping work whose result no assertion reads, by coarsening a discretisation where every
gate the test carries is measured to pass at the coarser setting with at least three times its
headroom, by splitting a file so that its parts run in parallel, or by moving a walk to `nightly` (§8.2.13 N4). No tolerance is loosened and no
oracle weakened to save time. A test that asserts a cold computation is never given a warm store.
A test moves to `slow` only if another test on every push gates the same claim on the same kind of
input.

NOTE (the development loop's timings): the commit hook, the push gate and a pull request's CI run are
reported, not enforced (§8.4.2). The floor of the nightly run is example 07's walk, which the runtime
NOTE above does not let the suite shorten. A slow loop is met by the ways of the runtime NOTE, and
the push gate's also by the `ci` marker of the per-push NOTE below, which leaves a test to CI's
pull-request legs and never out of them (RUL-p822-2); never by loosening a tolerance or weakening an
oracle.

NOTE (the per-push selection; §8.2.13 N4): a Tier-1 or Tier-2 test that walks the pipeline end to end
carries the marker `nightly`: an executed worked example of VER-46 other than example 01, or the
vendored 2WCD entry taken through the stages, or a guard walk of VER-80. Example 01 carries it
only if its solve takes 60 s or more on four cores; example 02's ePNP-NS leg with its VER-62
golden carries none, so a moved physics number is caught before the merge. The nightly run, the
release and a `--nightly` run include them. A failed nightly run opens an issue titled
`Nightly failed: <date> <sha7>` and blocks nothing; a golden on another walk is caught the night
after its merge. The selection leaves the
`nightly` tests out unless `--nightly` is passed or the test's file is named, and the `slow` tests
out unless `--slow` is passed, whatever `-m` says. A test that carries both markers is `slow`'s:
`--slow` selects it, and `--nightly` alone does not. That selection, with
the browser suite (§7.1), is what `uv run pytest` runs, and what CI's pull-request legs run. The
commit hook runs no test (RUL-p822-1). The push gate (`gate.sh run`) runs the per-push selection
and, where the change reaches `web/`, `src/nanopnp/gui/`, `docs/design/tokens.css` or `docs/javascripts/explainers/`, the component tests
(§7.1; RUL-0.1015-3) except those tagged `ci`, each over 3 s (RUL-0.1015-4), less the browser suite (RUL-8.30-4)
and the pytest tests marked `ci` (RUL-p822-2, RUL-p1000-6): each test of either tier that `tests/ci_tests.txt`
lists, because it costs 1.5 s or more on four cores with its share of the fixtures it shares, and the few marked in their files. `uv run just ci-tests` records the list
again; a test that the list does not name runs in the gate. CI runs the suite, the component tests and the
`ci` tests on every pull request that is ready, so every change still passes them before its merge. The `nightly` marker never goes on an analytic benchmark, which is the test
that localises a failure (§7.1).

NOTE (a stalled test; WP6.01): every pytest run of the gate and of CI bounds each test, at 600 s in
the per-push selection and at 7,200 s for a `nightly`, `slow`, Tier 3 or Tier 4 test, so a hang
fails and names its test instead of spending the leg's limit. Where the bound ends the test's worker, as on Windows,
the test is reported once and not run again, and the other tests still run. A leg cancelled at its limit opens the
nightly issue as a failed one does. A bound is never raised to make a test pass (§8.2.49 AY4).

NOTE (style and types; WP0.1151; RUL-0.1151-2): the commit hook, the push gate and CI fail on any finding of the ruff
families that `[tool.ruff.lint]` selects and of mypy in strict mode with the codes that `[tool.mypy]` adds. A finding is fixed;
where the rule is wrong for one line, that line's `noqa` or `type: ignore` names the code, and the line or the comment above it
says why.

NOTE (warnings; WP0.1151; RUL-0.1151-2): a warning that no entry of `filterwarnings` in `pyproject.toml` names fails the
test that shows it. A warning whose cause is this repository's is fixed. An entry names one library's own warning by its
text, category and, where it can, module, with the reason that it is let through; `tests/conftest.py`'s notice that a named
file's `slow` tests were left out is the one warning of this repository's own that stays one.

NOTE (the front end's build; ADR-004's packaging NOTE; RUL-P8.3-3; from WP8.03): `uv run just web` builds the
rebuilt workbench's front end, the example plugin and Comment Mode (ADR-004's NOTE on the front end rebuilt) with
Node, 22.12 or later, from their locks; from WP8.04 it first runs Biome, pinned in `web/`, as `biome ci` over
`web/`, `examples/plugin/` and `tools/comment-mode/`, which writes nothing
and fails on a format, lint or import-order finding, and then Knip, pinned beside it, which fails on a file, an
export, a type or a dependency of `web/` that nothing uses, and on a package that is used and not declared
(`web/knip.json`; RUL-0.1151-2). `gate.sh run`, CI's Tier 1 leg and its browser legs run it before pytest;
the component tests, `uv run just web-test`, need Node and a Chromium but no build, and CI's legs of theirs run none;
the commit hook does not (RUL-p822-1). The built files and the
tools' folders are ignored by git, so the build leaves the tree as it was. VER-101 to VER-108 skip where the
front end is not built, and fail there under `NANOPNP_REQUIRE_BROWSER=1`, which CI's Tier 1 and browser legs set, and
the push gate too, for the server tests it runs. A release's workflow builds the
front end before the package and fails where the wheel lacks it.

NOTE (the component tests' legs; WP0.1015): CI runs the component tests in two legs, `tests (web-1)` and
`tests (web-2)`, cut by each file's time in a CI run (`web/tests/seconds.json`, which `uv run just gui-seconds <run>`
records), so that together they run every file once. A leg fails unless the legs' numbers run from 1 to their count, and
`CI result` needs both. The run records no trace, which made the suite about a third longer. A leg with a failure runs
its failed files once more with a trace, as evidence, and stays failed whatever that second run gives.

NOTE (the comparison with the paper; VAL-07 to VAL-10, VAL-16, VAL-17; RUL-P12.1-2; from WP12.03): `ci.yml` runs the
comparison in jobs of its own, which fail the run on a miss that no ruling accepts (RUL-12.03-5; §7.4's NOTE), a missing
row or file, and a refused solve that no review item holds. `tier3`, which is recorded and not gated, holds none of it.
The nightly run takes the nightly set. A dispatch with `comparison: marks`, `nightly` or `full` runs that set alone. The
full set runs on a release's own tree, by the close's dispatch, before the close merges; no tag runs it, an alpha's or a
release's. In its place `release.yml` SHALL refuse to release a milestone tag, from v0.11.0 on and however the release
was started, where no full set passed on a commit that agrees with the tag in all that gives the verdict: the code and
the data, which are `src/nanopnp/` less the shells `gui/`, `cli/` and `agent/` (QR-13), `data/` and `uv.lock`; and the
rules, which are the comparison's own package `src/nanopnp_dev/comparison/` with its sets, its lists of held solves and
of accepted misses and its verdicts, the modules that it takes its cases and its tables from (`paper.py`,
`reference_files.py` and `reference_index.py` of `src/nanopnp_dev/`, and `rest.py` there for the classical model's
name), and the frozen case `docs/validation/cases/clya-0.5M-plus50mV.case.yaml`. The committed tolerances are in `data/`
and count. The validated range, `data/validation/clya-as.yaml`, is left out, because the comparison writes it and does
not read it.

NOTE (a draft; RUL-p988-7): GitHub counts a required check that was skipped as passed, and marking a
draft ready gives its head no new commit. A draft's run therefore never reports `CI result`, skipped or
passed: its last job is named `draft result`, and is skipped where the run is cancelled; an early run's is
named `early result`. From the moment a pull request is marked ready until its own run ends, the required
check is missing and GitHub refuses the merge.

NOTE (secrets; RUL-p1060-1): Betterleaks, at `uv.lock`'s version, looks for tokens and keys in four places,
all through `.github/scripts/secret_scan.sh`. The commit hook reads the lines that the working tree and the
staged change add to `HEAD`; git's own `pre-commit`, once a clone sets `core.hooksPath .githooks`, the staged
ones; `gate.sh run` and both push guards every commit since `main`, with its message, because the tree that a
stamp names does not show them; and CI's `lint` job every commit its head reaches, on every push. A finding
fails each of them and is printed redacted. No scan validates a value with its provider, which would send it
out. It reads neither a binary file, nor a file's name, nor what Betterleaks' own defaults skip, such as
images, fonts and `package-lock.json`. Every exception that the project adds is in `.github/betterleaks.toml`,
a protected path, by its rule, files and shape or by its SHA-256; a comment in the code grants none. A secret
that was pushed is revoked before anything else (`SECURITY.md`).

NOTE (actions; RUL-p1061-1, RUL-p1061-2): a workflow runs an outside action only at the commit that
`.github/workflows/actions.lock` records for it. A `uses:` line names the action's full version, and GitHub's
`gh actions-lock` writes the lockfile, which is never edited by hand. A shared action of this repository is named
with `$/`, which takes it from the workflow's own commit, because the lockfile does not cover what a `./` action
uses. CI's `lint` job runs `gh actions-lock --verify` on every push: it fails where an action has no entry, or
where an entry no longer holds upstream, such as a version tag that was moved. (The tag of the check's own action,
`verify/v...`, is not read as a full version, so moving it forward does not fail the check.) GitHub rejects a run
whose locked commit is no longer in its tag's history. Once a month Dependabot opens one pull request with the
actions' updates and their entries (`.github/dependabot.yml`), leaving out a release of the last 7 days; the author
merges it. The lockfile covers neither the runner images nor what an action downloads as it runs.

NOTE (Gmsh): `gate.sh run` and CI set `NANOPNP_REQUIRE_GMSH=1`, so a Gmsh that cannot import
fails instead of skipping. No coverage is measured and no changed line is required to be executed (§8.2.13 N2).

NOTE (a golden asserted on more than one platform; WP35): a test that holds a computed number
against a recorded one, on every leg, asks one of two questions, and its tolerance follows the
question. Whether a change moved a number is asked on the mesh the number was recorded on, at
round-off, because one mesh and one build repeat bit for bit. Whether a platform's answer is still
right is asked on whatever mesh that platform deploys, and netgen's mesh moves with the platform and
with NumPy's runtime SIMD dispatch upstream of it, so it is held at a tolerance derived from the
spread measured between recorded meshes, with a stated safety factor and a ceiling well inside the
quantity's physical significance. The mesh's content hash decides which question a run answers; it
is never the assertion itself, except in one pinned reference environment, where a moved mesh is a
moved code path and fails. CI and the gate cap NumPy's dispatch at `X86_V3` with
`NPY_DISABLE_CPU_FEATURES`, so that every x86-64 Linux leg is that environment. VER-62 is the
instance, and `nanopnp_dev.stability` the mechanism a later golden reuses.

NOTE (the source archives; RUL-p1132-1, RUL-p1132-2): a release offers two archives of the source, and
each stays under 15,000,000 bytes. The source distribution holds what builds the wheel and the sources of
what it redistributes (CON-09): `src/nanopnp/`, `data/`, `web/` less its tests, the design tokens and the
top-level files that `pyproject.toml` names. GitHub's "Source code" download, which `git archive` also
makes, holds the repository less the tests, the development records in `records/` and the workflow under
`.claude/`, as the `export-ignore` lines of `.gitattributes` say; so it keeps the documentation, the
specification, the knowledge base and the examples. Its tests cannot be run from it, nor can
examples 06 and 07, which read `tests/data/structures/2wcd.pdb.gz`; their pages say so.
A ready pull request's Tier 1 leg makes both, builds the wheel from the source distribution, and fails
where either archive is over the limit or a wheel built from the download has another version than the
checkout's (§2.7). A file that the build comes to read from outside the source
distribution's list is added to that list.

---
