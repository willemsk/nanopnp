# Updating a dependency

A maintainer's session updates a locked dependency as this page says;
[`CONTRIBUTING.md`](https://github.com/willemsk/nanopnp/blob/main/CONTRIBUTING.md)'s *Updating a
dependency* points here.

Each update is its own commit: `uv lock --upgrade-package <name>`; the package's lower bound in
`pyproject.toml`, where it declares one, raised to the locked version (a declared lower bound moves
with `uv.lock`, `SPECIFICATION.md` §2.6); `uv lock` again, which moves no version; and
`uv sync --all-extras`. An update that computes no number passes the gate and is taken. One that may
move a stored number, a numeric library or the mesher, also runs the number-stability golden's
fourteen walks before and after, and is taken under VER-62's rule for a dependency update
(`SPECIFICATION.md`; RUL-7.01-4): every walk holds its pin before; each recorded quantity lies within
10⁻³ of its pin after; the analytic benchmarks pass unchanged.

Two Playwrights move together: `uv.lock`'s, which the browser tests use, and the one
`web/package.json` pins, which the component tests use. At one version both want the same Chromium,
so one download serves both. Update them in one commit, `web/package-lock.json` by
`npm install --save-dev --save-exact playwright@<version>` in `web/`, and run `uv run just web-test`.

A numeric library or the mesher is updated in these steps:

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
   WALKS=(tests/tier2/examples/test_examples_01_quickstart.py tests/tier2/examples/test_examples_02_classical.py
     tests/tier2/examples/test_examples_02_epnpns.py tests/tier2/examples/test_examples_03_iv_sweep.py
     tests/tier2/examples/test_examples_07_pdb_to_charged_run.py tests/tier2/pipeline/test_pipeline_2wcd.py
     tests/tier2/numerics/test_exclusion_2wcd_walk.py tests/tier2/solve/test_guard_numbers.py)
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
5. Run `tests/tier1/validation/test_stability_golden.py`, `tests/tier1/validation/test_number_stability_file.py` and
   `tests/tier1/pipeline/test_idealised_pore.py`, commit the lock and `pyproject.toml` with
   `tests/tier2/data/number_stability.json`, and push through the gate, which runs the analytic
   benchmarks.
6. List in the pull request each walk's old and new mesh with their element counts, from the logs'
   `ingested mesh.msh` lines, and its largest drift with its quantity, from the fold's lines. Then
   `git worktree remove --force "$W/tree"`.
