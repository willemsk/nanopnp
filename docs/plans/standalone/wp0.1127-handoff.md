# WP0.1127 hand-off

**Step.** Implement, part 1 of 5. Items 1 to 4 are built and ticked. Item 5's trial is prepared and handed back as a
`RUN`; none of its results has been read.

**Done.**

- `82aaa82` docs: tick WP0.1127 item 4 (WP0.1127 item 4)
- `docs: WP0.1127 hand-off, item 5's trial prepared`, which holds this note and the plan's corrections below.

**Measured.**

- Item 4's checks, run again: 673 Tier 1 tests, `uv run just docs`, the search for the earlier schema names, and 17
  browser tests of `tests/gui/frame/{test_gui_plugins,test_gui_tree}.py`.
- The trial's coarse and default meshes equal those of `docs/scripts/_figures/data/clya-2wcd.npz`, triangle for triangle.
- A trial run of single states in a throwaway store: the full model at −150 mV gives −274.1014 pA (the prototype gave
  −274.1), 40 s; the first state without migration took 57 Newton iterations with the flow and without, each ion at its
  bulk to 10⁻¹⁶, currents near 10⁻²⁷ A; one mismatched state is refused by the two routes at 1.6 × 10⁻² with log
  variables on.
- One solve on the default mesh takes about 7 minutes on one thread from a cold start and holds up to 3.3 GB.

**Decided.**

- Q10, new in the plan: both studies share one base and one mesh. The wall's element is the smaller of 0.05 nm and λ_D/5,
  so the four salts of Q5 have the same mesh. Q5's and Q9's reasons, items 5 and 14, *The pinned case* and *The study
  file* follow.
- The trial solves the 16 mismatched states without log variables too, because the prototype's record that they are
  refused is not in the repository, and the full model on the default mesh at 0.15 and 1 M, which tests Q9.
- The walks in the `RUN` are the nightly consumers of the edited cases, because item 2 changed the extraction after item
  1's walk. `test_examples_05_clya_reference.py`, `test_axis_weight_order.py` and five nodes of `test_term_effects.py`
  are left out: they are slow benchmarks that no gate runs, one of 51 minutes to over 2 hours, and item 4 changed only
  the identifier of the cases they load. They collect, and the sixth node of `test_term_effects.py` is in the `RUN`.

**Environment.** Playwright's own browser is absent, so name one: `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. Set
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 in every test call: without them two tests of
`test_model_interface.py` that compare two runs bit for bit fail on the last digit. A fresh worktree needs
`uv run just web` first, and `npm ci --prefix .claude/scripts/gui` for the renders. Item 6 renders the state
`composer-migration-off` with `render_workbench.py --kit <out> --states .claude/scripts/gui/physics.states.json
--state-ids composer-shipped,composer-migration-off --only k1,cut --shots <out>/shots`.

**Open.** Nothing for the author.

**Next.** Read `/home/user/nanopnp/.git/wp0.1127/trial/run.log`, whose end is `summary.txt` beside it: the walks' result,
then each state's current, time, iterations and refusal, and the comparisons that *Open questions* in the plan asks for.
Fix a failed walk first. Then settle the switches, the claim, the `states:` block (`max_iter` among it), Q5's salts, Q6
and Q9 by those rules, write the numbers and times into the plan with their mesh, configuration and stabilisation mode,
tick item 5, and go on to item 6. `summary.py <plans> <store>` in the same folder reads the sweeps again, and `make.py`
wrote them. Item 20 uses the store, so do not delete it.
