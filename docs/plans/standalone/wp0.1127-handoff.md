# WP0.1127 hand-off

**Step.** Implement, part 3 of 5 closed. Items 1 to 15 are ticked. Part 3 needs its land and its pull request, whose
title, body and base are in the common git directory. Part 4 (items 16 to 19) is next.

**Done.**

- `d69af04` feat: an explainer's study file and the sweeps it compiles to
- `7377657` feat: an explainer's states exported to an index and maps
- `0863a47` feat: the explainers' data computed, taken in, fetched and confirmed
- `573cde9` feat: the explainers' first two studies and the job that computes them
- `caf4194` docs: CLAUDE.md names the case schema v0.10 (the main session's)
- `docs: WP0.1127 hand-off, part 3 closed`, which holds this note, RUL-0.1127-16 and item 15's tick.

**Measured.** The plan holds the rehearsals of the job's commands on ClyA and the job's estimated time (after *Settled in
item 5*), the sizes (under item 12) and the lumen's departure (under D3).

**Decided.** Q14 in the plan, open to the author's answer below. Close calls go to the author from now on (the plan,
*Decided under the author's delegation*).

**The computation.** The main session starts it, once, after the author's answers, the close of part 3's review and the
landing of its fixes (RUL-0.1127-16). No helper, reviewer or test does.

`gh workflow run trial-fixture.yml --ref claude/admiring-brown-mpzsds-part3 -f what=explainers`

A failed job can be run again alone, in the same run. A state that ends in anything but a solution or a gate's refusal
stops its job's export, which names every such state.

**What later items take from this:**

- Items 16 to 18: the index is `Index` in `validation/explainer_index.py`. `map_of` and `decoded` say how a map's byte
  becomes a value: 0 is no value, and 128 of a `signed` scale is exact rest. `combinations` points each combination at its
  state, bit *k* set where switch *k* is off. A state's `start` is for the confirmation, not for the page.
- Item 16's small study is the fixture `made` of `tests/tier1/validation/test_explainers.py`; record its index and maps
  from there.
- Item 17: `docs/scripts/generate.py` puts KaTeX, the fonts and `palette.css` into `docs/_generated/explainers/`.
- Item 20: `explainers.py check` lets an index marked `trial` pass, and a `ci` test keeps it out of a ready pull request.

**Part 2's review fixes** come under these commits by a rebase. No test of part 3 needs them. The compiler takes
`switchable`'s `UnknownNameError` as "not a switch at this point", so run `tests/tier1/validation/test_explainers.py` after
the rebase.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: `trial/` and `followup/` (item 20), and
`screens/part1/shots/` and `screens/part2/shots/` for item 19's digest. The plans in `followup/` name a scratch folder that
is gone, so plan a sweep again from its `.sweep.yaml`. Copy a store before reading runs from it.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. Set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` to 1 in every test call. A fresh worktree needs `uv run just web`, and
`npm ci --prefix .claude/scripts/gui` for the renders.

**Open.** With the author: Q11 (`size_scale` 4 or 2), Q12 (log variables where the flow is off) and Q14 (starts and
retries).

**Next.** On part 4's branch, made from part 3's landed head, start item 16: create `docs/javascripts/explainers/host.mjs`
as *The viewer* in the plan says, and `web/tests/explainers/host.test.ts`. Read VER-132 first with
`uv run .claude/scripts/clause.py`.
