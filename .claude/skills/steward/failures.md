# A red check on a nanopnp PR

`SKILL.md` beside this file directs the session here whenever a CI check is red before changing anything; `np-builder` and `ci-log-classifier` read *Failure classes* for any failure assigned to them.

Start gathering a failure's source context from the WP's Execution brief.

## What CI runs

`.github/workflows/ci.yml` (whose header lists what each mode runs, on which platforms, and on which Python versions) sets `UV_LOCKED: "1"` throughout, so a `uv.lock` that no longer matches `pyproject.toml` fails every job at `uv sync`. `pytest` runs with `-n auto --dist loadfile`, setting `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, and `MKL_NUM_THREADS` to `1` (`knowledge/07-software-stack/12-the-suites-blas-threads-buy-nothing.md`), while `NPY_DISABLE_CPU_FEATURES` caps NumPy's SIMD dispatch at `X86_V3`, which is VER-62's reference environment (`knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md#815-within-one-build-a-deployed-walks-quantities-repeat-bit-for-bit`).

- **`changes`** determines the run's mode (`pr`, `draft`, `main`, `full`, or `nightly`) by passing the full PR diff (`base...head`), or the push range on `main`, through `.github/scripts/prose-only.sh`; when all changes are prose, test jobs skip their steps and report success.
- **A draft** runs `lint` and `docs` alone and ends in **`draft result`** (RUL-p988-7), which a cancelled run skips. An early run, a dispatch with `early: true`, runs the legs of a ready pull request and ends in **`early result`**.
- **A pull request that is ready** (§7.6, §8.2.10 J4, §8.2.13 N4) runs only on Ubuntu with Python 3.14, executing **`lint`** (the scan for secrets, the check of the actions' lockfile, `ruff check`, `ruff format --check`, and `mypy src/`), **`docs`**, **`tests (tier1)`** and **`tests (tier2)`** (the per-push selection from §7.6 split by marker), **`tests (gui-1)`** and **`tests (gui-2)`** (the browser suite of §7.1 in two legs, which `--gui-shard` cuts by the tests' times in `tests/gui/seconds.json`. Where one leg takes about two minutes longer than another, record the times again with `uv run just gui-seconds <run>`. Reproduce a failure with `NANOPNP_REQUIRE_BROWSER=1 uv run pytest <node id>`, never the whole leg (RUL-p975-1); it uploads its trace and screenshot as `test-results-<leg>`), **`tests (web-1)`** and **`tests (web-2)`** (the component tests of `web/tests/`, §7.1, in two legs, which `--shard` cuts by the files' times in `web/tests/seconds.json`, recorded by the same command. Reproduce a failure with `uv run just web-test <file> -t <title>`. The leg runs its failed files once more to record their traces, and stays red even where that second run passes, which leaves the first run's screenshot and report alone; it uploads them as `test-results-<leg>`), and **`CI result`**, the single required check that fails unless every preceding job succeeded. There is no coverage job (§8.2.13 N2).
- **`docs`** runs VER-45's strict build—`docs/scripts/generate.py` followed by `mkdocs build --strict -f mkdocs.generated.yml`—on **every** push, including prose-only pushes, because prose breaks links and anchors; reproduce it locally with `uv run just docs`.
- **`platforms`** runs the per-push selection with Python 3.14 followed by `nanopnp gui --selftest`. After each merge it runs on Ubuntu alone, while the nightly run and every dispatch without `full` or `early` run it on Ubuntu, macOS, and Windows (RUL-8.30-7). Every test is bounded (600 s by default, or 7,200 s for `nightly` and `slow`), so a hang fails and names its test (§7.6). Neither a pull request nor a package's `/np-ship` checks platform legs, whereas `/np-ship phase` stops while any leg is not `success` (§8.2.50 AZ8). Fix any platform-only failure (seen nightly or at close) forward in a new PR, or in the close package itself if found at close.
- **`full-matrix`** (`full: true`) runs all of Tiers 1 and 2 across all three platforms and Python 3.12 to 3.14 (QR-09, CON-13).
- **`nightly`** runs tests outside the per-push selection across all three platforms (§8.2.13 N4). A failure opens an issue and blocks nothing (fix it forward in a PR), while the 3.12 and 3.13 legs are recorded for information only.
- **`tier3`** runs with `continue-on-error`, so results are recorded rather than gated (§7.1, §7.6). Without `$NANOPNP_REFERENCE_DATA`, every Tier 3 test skips visibly; that skip indicates missing evidence rather than a defect.

From WP12.03, VAL-10, VAL-16 and VAL-17 gate a release and the rest of Tier 4 is reported (RUL-P12.1-7), while `slow` tests are measured rather than gated (see *Commands* in `CLAUDE.md` for all selections). Because the test suite reaches no network and needs no COMSOL licence, any failure in `ruff`, `mypy`, `pytest`, or `vitest` is always real—a lint error, type error, or Tier 1–2 assertion—and never an environment issue.

Only these steps reach the network: `actions/checkout`, `astral-sh/setup-uv`, the apt cache action (`awalsh128/cache-apt-pkgs-action`), the lockfile's check (`github/gh-actions-lock`), `uv sync`, `npm ci`, `playwright install`, and artefact uploads. A failure in one of those steps is an infrastructure issue that should be retried by re-running the job—except for a stale `uv.lock`, which also fails at `uv sync`, and a finding of the lockfile's check, which are real defects. Read the log first to establish which failure occurred before changing a line.

Before changing anything, reproduce the failure locally: run the failing test by its node id with the job's own options and environment, not the whole job (RUL-p975-1). For a specific matrix leg, run it under that interpreter, such as `uv run --python 3.12 pytest <node id>`. Run its whole file only when the test passes alone, since a test before it may then be the cause.

## Failure classes

| Symptom | What it is | What to do |
|---|---|---|
| `ruff` | Formatting drift or a real lint violation. | Run `uv run ruff format .` and fix the code. Every `noqa` requires a same-line reason. |
| `secret_scan.sh` | A token or key in a commit or its message (§7.6), which is public by the time CI reads it, or a harmless value that looks like one. | Stop and tell the author the file, line and commit, never the value: a real secret is revoked first (`SECURITY.md`, *Leaked secrets*). Only a value known to be harmless gets an exception in `.github/betterleaks.toml`. |
| `gh-actions-lock`, or `lockfile missing pin` | An action has no entry in `.github/workflows/actions.lock`, or its locked version's tag moved (§7.6). | Never edit the lockfile or drop the check. Stop and ask the author to run `gh actions-lock` on the branch (`docs/project/updating-a-dependency.md`, *The workflows' actions*); say for a moved tag which one, because the cause comes first. |
| `docs` | A broken link, anchor, or navigation entry, or a moved generated page. | Fix it. Never drop `--strict` or exclude the page. |
| `mypy src/` | A strict-mode typing gap. | Annotate the code, extending `core/typing.py`'s aliases rather than using `Any` or a bare `type: ignore`. |
| Lockfile out of date | `pyproject.toml` changed without running `uv lock`. | Run `uv lock` and commit the updated lockfile. |
| `nanopnp gui --selftest` | A compiled payload broke on that runner, or the served renderer changed (RSK-13). | Find and fix the root cause. Never add `continue-on-error`. |
| One Python version only | A compatibility gap across Python versions. | Fix across Python 3.12–3.14; **never** narrow `requires-python` (QR-09). |
| Windows or macOS only | Platform differences in paths, line endings, thread counts, or float formatting. | Use `pathlib` everywhere and pin thread counts inside the test. |
| A tier 1 test | A real regression. | Find and fix the root cause. |
| A `nightly` run | A test outside the per-push selection failed (such as a walk, golden, or platform test); it blocks nothing. | Reproduce it locally with `uv run pytest --nightly --slow <node id>`, find the root cause, and fix forward in a PR under the Tier 2 rules below. |
| `gmsh does not import` | The runner lacks the required X and GL libraries. | Install them (`knowledge/07-software-stack/04-geometry-meshing-and-io.md`); never unset the variable. |
| Fails under `-n`, passes serially | Order dependence or leaked shared state (such as a global, patched attribute, or cwd). | Name the leaked state and isolate it. Never drop `-n`, pin a worker, or dismiss it as a flake. |
| A tier 2 analytic benchmark | **Evidence.** | Read the next section first. |
| VER-62 number stability | A recorded or moved mesh on the reference environment is evidence of a moved physics number (§8.2.7 G10), whereas an unseen mesh on another leg is a platform deploying a mesh the golden record has not seen. | Investigate, then revert the regression or rule and re-pin (§8.2.7 G10). Fold an unseen mesh in with `tests/tier2/data/merge_number_stability.py --entry` and state so in the PR; never fold a reference-environment record or edit `moved_tolerance` by hand. |
| Timeout or OOM | A benchmark outgrew the budget. | Reduce the *mesh* rather than weakening the assertion, or ask if unsure. |

## Tier 2 failures are physics evidence

Because an analytic benchmark localises an error to one term, its failure is worth more than a green PR. Never make one pass by weakening it: do not slacken a tolerance, add `xfail`, skip or delete the test, coarsen an assertion, swap the reference quantity, or rerun until it passes.

Tolerances are specified (§7.3). Changing a tolerance requires a specification amendment arguing why the *reference* was the wrong quantity, following the precedent of §7.3's Henry-versus-Smoluchowski amendment.

The benchmarks are deterministic, so "flake" is not a diagnosis: name the mechanism (such as a thread count, ordering, or seed) and fix it. If the physics or the discretisation is wrong, stop and report the failing quantity, its location, and what it implies. Diagnosis stays with the session that fixes the failure—under `/np-carry`, the `np-builder` it goes to (§8.2.56 BF1)—while any other sub-agent may only read a long log (`ci-log-classifier`).
