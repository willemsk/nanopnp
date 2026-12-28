# WP0.1127 hand-off

**Step.** Implement, part 3 of 5 closed again. Items 1 to 15 are ticked. Items 11 to 14 were reopened for the author's
answers. Part 3 needs its land and its pull request, whose title, body and base are in the common git directory, then its
review. Part 4 (items 16 to 19) is next.

**Done,** on part 3's landed head `7c62f51`:

- `85fbb43` feat: a coupled switch, one method and a finer wall for the explainers
- `docs: WP0.1127 hand-off, the author's answers built`, which holds this note.

**Measured.** The plan holds it under *Measured after the author's answers* and *The job's time*.

**Decided.** RUL-0.1127-17 to RUL-0.1127-20 record the author's answers, and Q15 the pages' mesh. A press changes the
switch pressed and what its coupling asks, and nothing else, so turning the mobility's wall factor off and on again
leaves the diffusivity's off (the plan, *The viewer*).

**The computation.** The main session starts it, once, after part 3's review has closed and its fixes have landed
(RUL-0.1127-16). No helper, reviewer or test does. It does not wait for Q16.

`gh workflow run trial-fixture.yml --ref claude/admiring-brown-mpzsds-part3 -f what=explainers`

A failed job can be run again alone, in the same run. A state that ends in anything but a solution or a gate's refusal
stops its job's export, which names every such state.

**What later items take from this:**

- Items 16 to 18: the index is `Index` in `validation/explainer_index.py`. `map_of` and `decoded` say how a map's byte
  becomes a value: 0 is no value, and 128 of a `signed` scale is exact rest. `combinations` points each combination at its
  state, bit *k* set where switch *k* is off. `couplings` names the switches that go off together, with the reason. A state's `start` is for the confirmation, not for the page.
- Item 16's small study is the fixture `made` of `tests/tier1/validation/test_explainers.py`; record its index and maps
  from there.
- Item 17: `docs/scripts/generate.py` puts KaTeX, the fonts and `palette.css` into `docs/_generated/explainers/`.
- Item 20: `explainers.py check` lets an index marked `trial` pass, and a `ci` test keeps it out of a ready pull request.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: `wall/`, the states for item 20's trial
index; `trial/`, `followup/` and `voltage/`, which the plan's other numbers come from; and `screens/part1/shots/` and
`screens/part2/shots/` for item 19's digest. The plans in `followup/` name a scratch folder that is gone, so plan a sweep
again from its `.sweep.yaml`. Copy a store before reading runs from it.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. Set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` to 1 in every test call. A fresh worktree needs `uv run just web`, and
`npm ci --prefix .claude/scripts/gui` for the renders.

**Open.** With the author: Q16, "Against what is a section's current in the lumen held to the run's?" Built: 10⁻³ of the
largest term's current. The first choice, 10⁻³ of the largest species current, fails in 12 of the second page's 52 states.

**Next.** On part 4's branch, made from part 3's landed head, start item 16: create `docs/javascripts/explainers/host.mjs`
as *The viewer* in the plan says, and `web/tests/explainers/host.test.ts`. Read VER-132 first with
`uv run .claude/scripts/clause.py`.
