# WP0.1127 hand-off

**Step.** Implement, part 1 of 5 closed. Items 1 to 6 are ticked. Part 1 needs its land and its pull request, whose title,
body and base are in the common git directory. Part 2 (items 7 to 10) is next.

**Done.**

- `40ca889` docs: the rule for a switch refused alone
- `a1876e3` docs: the trial's numbers and the rule for the flow off
- `ed04ce9` docs: the trial read and its questions settled
- `docs: WP0.1127 hand-off, part 1 closed`, which holds this note and item 6's tick.

**Measured.**

- The walks of VER-62 and VER-80 at `9c83ce3`: 44 passed in 260 s, with no number recorded again.
- The trial and the solves added after it stand in the plan, *Measured in the trial*.
- The static Tier 1 checks (VER-88, VER-61, VER-45): 38 passed.
- The *Equations* screen as shipped and with migration off, in both themes: no axe-core violation in 4 runs and nothing
  cut short in 8.

**Decided.** The plan's *Open questions* hold each outcome. By the rules fixed before the trial, all eleven switches and the
claim on migration stand, log variables stay where the flow is off, no salt of Q5 is replaced, and Q6 is not called on.
Two rules were added after the trial, each committed before the solves that it asks for:

- Q11: the pinned set stays on `size_scale` 4, and the mesh check takes `[presets, each switch off]`, so that a refusal
  that comes from the mesh says so.
- Q12: an entry of `states:` holds a `why`, shown beside the current.

What later items take from this:

- Item 11: `states:` entries take `why`; `mesh_check.of` takes the same words as `confirm`; no `max_iter` in the study of
  ClyA.
- Item 12: each point of a mesh check keeps its status and currents in the index.
- Item 14: the mesh check's job runs two workers, for memory.
- Items 16 and 18: the refusal names the default mesh's current where there is one, and the `why` stands beside the
  current.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: `trial/` and `followup/` (sweeps, plans and
stores, which item 20 uses) and `screens/part1/shots/` (for item 19's digest). `followup/` holds the 64 states without the
flow, with log variables (`plan-log`) and without. Its plans name a scratch folder that is gone, so plan a sweep again from
its `.sweep.yaml` before running it; the store then answers.

**Environment.** Playwright's own browser is absent, so name one: `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. Set
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 in every test call: without them two tests of
`test_model_interface.py` that compare two runs bit for bit fail on the last digit. A fresh worktree needs
`uv run just web` first, and `npm ci --prefix .claude/scripts/gui` for the renders.

**Open.** Nothing for the author.

**Next.** On part 2's branch, made from part 1's landed head, start item 7 in `src/nanopnp/post/qoi.py`: one vector for each
species and flux term, beside `_indicator_integrals`, with the solved `epnp-ns` pore of VER-130 (a) as a module fixture of
`tests/tier2/numerics/test_current_routes.py`. Read VER-130 and NUM-24 first with `uv run .claude/scripts/clause.py`.
