# WP0.1127 hand-off

**Step.** Plan, review fixed: the twelve findings of the fresh-context review on `a5df064` are applied, and the report is
[`wp0.1127.md`](../../code_reviews/wp0.1127.md). The plan is ready to merge.

**Done.** `docs: WP0.1127 implementation plan, review fixes` (the plan, VER-130, VER-132 and VER-133, Appendix A, the
ruling record's sidecar, the report), and this note.

**Measured.** In throwaway scripts at `7c4298e`, none committed:

- `epnp-ns` with its drift taken out, on a charged cylinder pore at 0.15 M and 150 mV, with the flow and without:
  concentrations at their bulk to 3 × 10⁻¹⁵ in L², the velocity zero, the two routes 0.999 apart on round-off, so today's
  `extract` refuses it.
- The same with no flow and no steric flux: `cell_peclet` raises, because no term states a drift.
- The split's display records in 48 settings of the three models: every equation equals today's; one note differs, which
  the plan's `varies` change removes.
- The distinct states of the eleven switches: 576 with migration, 2 without.
- A two-point sweep over `numerics.log_variables`: the refused warm start falls back to a cold solve.

At `a5df064`: example 07's case beside a supplied mesh and PQR file resolves once `structure:`, `geometry:` and
`numerics.mesh` are dropped, and `numerics.mesh.size_scale: 1.0` passes there unread, being the default.

**Decided.** Under the author's delegation (RUL-0.1127-15), Q1 to Q9 in the plan. New with the review: Q9 (the second
page's label rests on two points, 0.15 M at ±150 mV), and Q4 narrowed, so that no public function offers a current beyond
the membrane's faces. No ruling was changed. Three choices of the plan's changed what a builder does:

- No solve key moves, that of a case that lists its terms included, and a state stored before the split still opens.
- A registered term counts as driving a current, so its routes are always checked.
- Every phase's close runs the confirmation; the notice of the solver's tree only informs.

Opus 5.6, the plan at `xhigh` and these fixes at high, to save Fable's quota. Lanes: where they pay, and none does (D10).
Delivery: a stack of five parts (RUL-0.1127-10).

**Open.** Nothing for the author.

**Next.** The main session lands these commits, ticks the pull request's *Fresh-context review* box, makes it ready and
merges it under the delegation (`np-plan/review.md`, step 5). The first builder then starts at item 1 of the plan, in
`src/nanopnp/physics/coupled.py`; items 1 to 4 land together.
