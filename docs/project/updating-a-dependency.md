# Updating a dependency

A maintainer's session updates a locked Python or npm dependency as this page says. The actions that
CI runs have their own section, *The workflows' actions*, at the end.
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

An npm package with a patch file in `web/patches/` needs one more step. The file's name holds the version it was made
for, so after raising the version, look whether the new release holds the change. If it does, delete the patch file.
If not, make the change again in `web/node_modules/<package>/`, run `npx patch-package <package>` in `web/`, and delete
the old file. Then run the test that the package's review item names, such as REV-8.16-3's for `@lumino/widgets`.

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

## The workflows' actions

`.github/workflows/actions.lock` records the commit of every outside action that a workflow runs
(`SPECIFICATION.md` §7.6, the NOTE on actions). GitHub's `gh actions-lock` writes it; nobody edits it by hand.

**The monthly update.** Dependabot opens one pull request a month with every action that has a newer version, and
renews the lockfile in it. Before merging, look at the lockfile's diff: a changed `commit` belongs to an update, but
a changed `owner_id` or `repo_id` means that the action's repository is no longer the one that was locked, so do not
merge it before you know why. Look also that every commit is Dependabot's own: `protected paths` goes by who opened
the pull request, so it stays green where someone else pushed to its branch.

**Adding an action, or changing a version by hand.** Name the full version, such as `actions/checkout@v7.0.1`, and an
action of this repository with `$/`, such as `$/.github/actions/tier12`. The lockfile then has to be written on a
computer whose GitHub CLI is signed in, which a cloud session's is not for the actions' repositories. In a checkout
of the branch:

```bash
gh extension install github/gh-actions-lock   # once; later: gh extension upgrade actions-lock
gh actions-lock
```

Only `actions.lock` should change. Commit it as it is. A session that cannot run the command says so in its pull
request, and CI's `lint` job stays red until the author has.

**A moved tag.** Find out from the action's repository why the tag moved before you accept its new commit. `lint`
reports one of two cases:

- *Locked commit isn't the tag's commit*: the tag moved forward, and the locked commit still runs. Accept the new
  commit with `gh actions-lock --relock`.
- *Pinned commit not in upstream history*: the tag moved to a history without the locked commit. GitHub then rejects
  every run that uses the action, and `--relock` does not help. Name another version, or accept the new commit with
  `gh actions-lock --accept-moved`.

`lint` does not fail where the tag of its own action, `github/gh-actions-lock@verify/v...`, moves forward: the tool
does not read that tag as a full version. The locked commit still runs there too.
