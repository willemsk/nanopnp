# WP0.1127 hand-off

**Step.** Implement, part 2 of 5 closed. Items 1 to 10 are ticked. Part 2 needs its land and its pull request, whose title,
body and base are in the common git directory. Part 3 (items 11 to 15) is next.

**Done.**

- `b6ddd17` feat: the current of each term of an ion's flux
- `a953f5d` feat: currents by term, and in the lumen beyond the membrane
- `af83b8d` feat: a model's equations with every switchable part marked
- `docs: WP0.1127 hand-off, part 2 closed`, which holds this note and item 10's tick.

**Measured.**

- The terms and the stabilisation add up to the whole flux's current to 6 × 10⁻¹⁴ of the largest term, on both pores,
  stabilised and not.
- VER-130 (c)'s pore: 11 sections of the lumen give the run's current to 2.4 × 10⁻⁸ of the largest species current.
- ClyA: the plan's Grounding under D3 holds the times and the departures (item 8).
- The equations at 1160 and 688 px, in both themes: no KaTeX error, and no two names closer than two buttons of 24 px
  need.

**Decided.** The plan holds Q13 and the final form of `switchable` (item 9) and of the lumen's `ψ` (item 8), where the slice
joins elements that share an edge and not a node.

What later items take from this:

- Item 11: call `switchable(resolved, paths=<the study's paths>, terms=<its terms>)`. A factor folds where every part in
  its mark's `within` is off, and a part is off where its own `path` or one of `needs` is. The marks *Momentum* and
  *Velocity continuity* both carry `physics.flow`. A term on `physics.terms` has its name as `on` and nothing as `off`.
- Item 12: call `post.sections.lumen_currents(..., by_term=True)` on a restored state. Without `by_term` each height is
  integrated again, about 20 times slower. `half_nm` is the band's half-width that the index holds. On `size_scale` 4 a
  section departs from the run's current by up to 4.3 × 10⁻⁴, so a check of the profile against the run's current uses
  the two routes' 10⁻³. `terms_A` is keyed by the names that the marks carry (`kernel.part_names`).
- Item 17: a name is `\htmlData{name=<id>}` and a part `\htmlData{part=<id>}`; one id can stand in several places. A mark
  whose `place` is `title` has no typeset name, so its button is the equation's title. The sign before a part stands
  outside its mark. Set the type at 18 px or more, so that the names leave room for the buttons.

**Kept outside the repository,** under `/home/user/nanopnp/.git/wp0.1127/`: `trial/` and `followup/`, as before (item 20),
and `screens/part1/shots/` and `screens/part2/shots/` for item 19's digest. The plans in `followup/` name a scratch folder
that is gone, so plan a sweep again from its `.sweep.yaml` before running it; the store then answers. Copy a store before
reading runs from it.

**Environment.** Playwright's own browser is absent, so name one: `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. Set
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 in every test call. A fresh worktree needs
`uv run just web` first, and `npm ci --prefix .claude/scripts/gui` for the renders.

**Open.** Nothing for the author.

**Next.** On part 3's branch, made from part 2's landed head, start item 11: create `src/nanopnp/validation/explainers.py`
with the study's strict model, *The study file* in the plan, and `tests/tier1/validation/test_explainers.py`. Read VER-132
first with `uv run .claude/scripts/clause.py`.
