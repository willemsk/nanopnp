# A red check on a nanopnp PR

The steward (`SKILL.md` beside this file) sends a session here when a check is red, before it changes
anything; `np-builder` and `ci-log-classifier` read *Failure classes* for a failure they are given.

A failure's source context starts with the WP's Execution brief.

## What CI runs

`.github/workflows/ci.yml` (its header lists what each mode runs, on which platforms and Pythons)
sets `UV_LOCKED: "1"` throughout, so a `uv.lock` that no longer matches `pyproject.toml` fails every
job at `uv sync`. pytest runs `-n auto --dist loadfile` with `OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` at 1
(`knowledge/07-software-stack/12-the-suites-blas-threads-buy-nothing.md`), and
`NPY_DISABLE_CPU_FEATURES` caps NumPy's SIMD dispatch at `X86_V3`, VER-62's reference environment
(`knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md#815-within-one-build-a-deployed-walks-quantities-repeat-bit-for-bit`).

- **`changes`** names the run's mode (`pr`, `main`, `full`, `nightly`). It passes the whole PR's diff
  (`base...head`), or the push range on `main`, through `.github/scripts/prose-only.sh`; when all is
  prose, the test jobs skip their steps and report success.
- **A pull request** (§7.6, §8.2.10 J4, §8.2.13 N4) runs on ubuntu, 3.14 only: **`lint`** (`ruff
  check`, `ruff format --check`, `mypy src/`); **`docs`**; **`tests (tier1)`** and **`tests
  (tier2)`**, the per-push selection (§7.6) split by marker, each reproduced with
  `uv run pytest -m "tier1 and not slow"` (or `tier2`); and **`CI result`**, the one required check,
  which fails unless every job before it succeeded. There is no coverage job (§8.2.13 N2).
- **`docs`** is VER-45's strict build: `docs/scripts/generate.py`, then `mkdocs build --strict -f
  mkdocs.generated.yml`, which the generator writes. It runs on **every** push, prose-only ones
  included, because prose breaks links and anchors. Reproduce it with `uv run just docs`.
- **`platforms`** runs the per-push selection on ubuntu, macOS and Windows, 3.14, then `nanopnp gui
  --selftest`, after a merge, nightly and on a dispatch without `full`. Each test is bounded (600 s;
  7,200 s for `nightly` and `slow`), so a hang fails naming its test (§7.6). A pull request and a
  package's `/np-ship` read no platform leg; `/np-ship phase` stops while a leg is not `success`
  (§8.2.50 AZ8). A platform-only failure shows on `main`, at night or at the close. Fix it forward in
  a new PR, or at the close in the close package itself.
- **`full-matrix`** (`full: true`) runs the whole of Tiers 1 and 2 on the three platforms × 3.12 to
  3.14 (QR-09, CON-13).
- **`nightly`** runs the tests outside the per-push selection on the three platforms (§8.2.13 N4); a
  failure opens an issue and blocks nothing: fix it forward in a PR. Its 3.12 and 3.13 legs are
  recorded only.
- **`tier3`** runs with `continue-on-error`: recorded, never gated (§7.1, §7.6). Without
  `$NANOPNP_REFERENCE_DATA` every Tier 3 test skips visibly; that skip is missing evidence, not a
  defect.

Tier 4 gates releases; `slow` tests are measured, never gated (the selections: `CLAUDE.md`,
*Commands*). The suite reaches no network and needs no COMSOL licence, so a failure in `ruff`, `mypy`
or `pytest` is always real: a lint, a type error or a tier 1–2 assertion, never the environment.

These steps reach the network: `actions/checkout`, `astral-sh/setup-uv`, the apt cache action
(`awalsh128/cache-apt-pkgs-action`), `uv sync`, `playwright install` and the artefact uploads. A
failure there is infrastructure: re-run the job. But a stale `uv.lock` also fails at `uv sync`, and is
real. Read the log first, and establish which you have before you change a line.

Before you change anything, reproduce the failing job's exact command locally; for one matrix leg,
under its interpreter (`uv run --python 3.12 pytest …`).

## Failure classes

| Symptom | What it is | What to do |
|---|---|---|
| `ruff` | Formatting drift or a real lint | `uv run ruff format .`; fix the code. A `noqa` needs a same-line reason |
| `docs` | A broken link, anchor or nav entry, or a moved generated page | Fix it. Never drop `--strict` or exclude the page |
| `mypy src/` | Strict-mode gap | Annotate; extend `core/typing.py`'s aliases rather than `Any` or a bare `type: ignore` |
| Lockfile out of date | `pyproject.toml` moved without `uv lock` | `uv lock`, commit it |
| `nanopnp gui --selftest` | A compiled payload broken on that runner, or the served renderer changed (RSK-13) | Root-cause it. Never add `continue-on-error` |
| One Python version only | A compatibility gap | Fix across 3.12–3.14; **never** narrow `requires-python` (QR-09) |
| Windows or macOS only | Paths, line endings, thread counts, float repr | `pathlib` everywhere; pin thread counts in the test |
| A tier 1 test | A real regression | Root-cause it |
| A `nightly` run | A test outside the per-push selection failed (a walk, a golden or a platform); it blocks nothing | Reproduce it locally with `uv run pytest --nightly --slow <node id>`, root-cause it and fix forward in a PR, under the Tier 2 rules below |
| `gmsh does not import` | The runner lacks the X and GL libraries | Install them (`knowledge/07-software-stack/04-geometry-meshing-and-io.md`); never unset the variable |
| Fails under `-n`, passes serially | Order dependence or leaked state (a global, a patched attribute, a cwd) | Name the state and isolate it. Never drop `-n`, pin a worker or call it a flake |
| A tier 2 analytic benchmark | **Evidence** | Read the next section first |
| VER-62 number stability | The message decides: a recorded or moved mesh on the reference environment is evidence of a moved physics number (§8.2.7 G10); an unseen mesh on another leg is a platform deploying a mesh the golden has not seen | Investigate, then revert or rule and re-pin (§8.2.7 G10). Fold an unseen mesh in with `tests/tier2/data/merge_number_stability.py --entry` and say so in the PR; never fold a reference-environment record or edit `moved_tolerance` by hand |
| Timeout or OOM | A benchmark outgrew the budget | Reduce the *mesh*, never the assertion; else ask |

## Tier 2 failures are physics evidence

An analytic benchmark localises an error to one term, so its failure is worth more than a green PR.
Never make one pass by weakening it: no slackened tolerance; no `xfail`, skip or deletion; no coarser
assertion; no swapped reference quantity; no re-running until it passes.

A tolerance is specified (§7.3). Changing one is a specification amendment that argues why the
*reference* was the wrong quantity; §7.3's Henry versus Smoluchowski amendment is the precedent.

The benchmarks are deterministic, so "flake" is not a diagnosis: name the mechanism (a thread count,
an ordering, a seed) and fix it. If the physics or the discretisation is wrong, stop and report the
failing quantity, its location and what it implies. Diagnosis stays with the session that fixes the
failure, under `/np-carry` the `np-builder` it goes to (§8.2.56 BF1); any other sub-agent may only
read a long log (`ci-log-classifier`).

