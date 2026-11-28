# WP6.12 hand-off

## Step

Plan, finished in one helper: the plan is written, grounded, self-checked and committed. No question went to the
author, so there was no `ASK` and no second plan helper.

## Done

- `fc5e8de` docs: WP6.12 implementation plan
  ([the plan](wp6.12-a-model-as-a-list-of-terms.md), `docs/plans/current.md`, the Phase 6 plan's WP6.12 entry,
  `docs/plans/index.md`, `docs/project/decisions.md`).

## Measured

On the cylinder of `tests/tier1/test_kernel.py` (118 elements), at `3404d47`, by
`"$(git rev-parse --git-dir)/wp6.12/ground.py"`, which is uncommitted and may be absent on another machine:

- `pb` and `pb-linear` composed by hand from the kernel against today's residual and Jacobian: 0, bit for bit.
- `poisson` composed, with a fixed charge at the estimated rule and at rule 8 and a surface charge, on slots one
  order above the estimate: 0, bit for bit; on the coupled slots' rule: 9.5 × 10⁻⁴ relative.
- `pb-linear`, one linear step on the residual against `solve_linear`'s state: 2.1 × 10⁻¹⁵ relative.
- `pnp-ns` with the term Variable density in force or out: 0, bit for bit.
- The plan's words: 3,131 in all, 1,641 outside *Grounding* and *Implementation details*, the In brief 273.
- `docs/plans/current.md`: 755 words by `wc`, 762 before this step; its rule says 700.

## Decided

- The planning model is Fable 5.2 at high effort, the author's choice (§8.2.56 BF9).
- No decision is the author's. §5.5's table and ADR-005's NOTE end the one-class model at WP6.12 (BL1), BL2 rules
  a moved number, BL6 closes MOD-10 here, and §8.2.6 F4 covers `ModelDeclaration`'s changed signature.
- The package claims no new `VER` clause: VER-56 and QR-14 are restated, as the phase plan's verification row has
  it.
- Three close calls the plan's text holds as decisions: the registry moves to `physics/registry.py` and
  `physics/models.py` goes, as the design page has it (D4); the two single-field classes stay two, each taking its
  list (D3; *Out of scope*); `poisson`'s slots keep their own quadrature rule, because sharing the coupled models'
  would move it by 9.5 × 10⁻⁴ (D3).
- The branch `claude/clever-lamport-4y01q3` was at `origin/main` (`3404d47`, `v0.7.0-alpha.11`) and not on
  `origin` when this step began, so no pull request is open.

## Open

None.

## Next

1. After the land, open the package's pull request, as `.claude/skills/np-plan/wp.md` *Finishing* step 4 and
   `.claude/workflow/finish.md` say: title `feat: WP6.12 — a model as a list of terms, and the full check`, base
   `main`, head this branch, the body's In brief the plan's. `gh pr create` is refused here; use
   `gh api repos/willemsk/nanopnp/pulls -f title=... -f head=... -f base=main -f body=...`.
2. Then `/np-implement wp 6.12`, at item 1 of the plan: write the comparison script beside `ground.py`, store the
   six models' operators from the unedited tree with `--write`, and only then edit `src/nanopnp/physics/terms.py`.
3. Item 5 is a `RUN` hand-back: WP6.08's command for the thirteen walks, its log at
   `"$(git rev-parse --git-dir)/wp6.12/walks.log"`.
