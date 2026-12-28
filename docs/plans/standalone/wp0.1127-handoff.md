# WP0.1127 hand-off

**Step.** Implement, part 1 of 5. Items 1 to 3 are built, ticked and committed, and nothing has landed: items 1 to 4 land
together. Item 4 is with a worker.

**Done.**

- `411d8b5` feat: migration as a term of its own with a switch (WP0.1127 item 1)
- `20bb9e9` feat: no route check, ratio or slope of currents nothing drives (WP0.1127 item 2)
- `cc98697` feat: case and physics-model schemas v0.10, with Migration in earlier lists (WP0.1127 item 3)

**Measured.**

- The equations, definitions and notes of the three coupled models in 2,688 settings, before and after the split: no
  difference.
- The stored walks of VER-62 and VER-80 on item 1's tree, under
  `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`: `test_guard_numbers.py` 7 passed in 37 s, examples 01, 02
  (both) and 03 in 9 to 17 s each, example 07 10 passed in 198 s; no number recorded again. Without that cap the guard
  numbers skip here.
- Without migration on VER-133 (f)'s pore (−0.05 C/m², 0.15 M, 150 mV): 127 Newton iterations, 22 at −0.01 C/m²; the
  currents 10⁻²⁹ A, against 2 × 10⁻¹⁰ A with migration.
- At `cc98697`'s tree: 1,609 Tier 1 tests of twelve folders, all 495 component tests, and
  `tests/gui/suites/test_gui_physics.py` pass.

**Decided.**

- The solve's key leaves *Migration* out in `io/resolved.py`, not in `_model_options`, because the model is built from the
  options (the plan's Grounding, D11).
- A study's states without migration raise `numerics.nonlinear.max_iter`, since no ion screens the fixed charge there and
  NUM-17 caps each step (the same place; item 5 settles the number for ClyA).
- `physics.states.json` gained the state `composer-migration-off`, which item 6 renders for the digest with
  `render_workbench.py --kit <out> --states .claude/scripts/gui/physics.states.json --state-ids
  composer-shipped,composer-migration-off --only k1,cut --shots <out>/shots`. Both were read here in light: no finding.

**Environment.** Playwright's own browser is absent, so name one: `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. Set
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 in every test call: without them two tests of
`test_model_interface.py` that compare two runs bit for bit fail on the last digit, and pass with them. A fresh worktree
needs `uv run just web` first, and `npm ci --prefix .claude/scripts/gui` for the renders.

**Open.** Nothing for the author.

**Next.** Read the worker's reply on item 4 and run its checks again without reading its files: the edited Tier 1 test
files, `uv run just docs`, and

`git grep -n 'nanopnp/case/v0.8\|nanopnp/physics-model/v0.8' -- src tests examples data docs/guide .claude CLAUDE.md`,

which may show the upgrades in `src/nanopnp/io/{case,models}.py`, one sentence of `docs/guide/case-files.md` and test
lines that assert an upgrade, and nothing else. Tick item 4 in a commit of its own. Then prepare item 5: write its sweeps
under `$(git rev-parse --git-common-dir)/wp0.1127/` and hand back `RUN` for them, with the `nightly`, `slow` and Tier 3
files that the worker edited and did not run, and `land: yes`, or the lease of the branch's first land where the main
session has not used it yet.
