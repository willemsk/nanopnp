# WP6.14 hand-off

## Step

Implement: done. Items 1 to 3 are ticked; the author's ruling on the miss is recorded. The ship comes next.

## Done

- `0179787` docs: WP6.14 item 3, the records and the ruling on the miss.
- This commit: docs: WP6.14 hand-off, implement (the tick of item 3).
- PR #234's body brought to the tree with `gh api -X PATCH repos/willemsk/nanopnp/pulls/234 -F body=@<file>`.

## Measured

- The strict documentation build, `uv run just docs`, on the item 3 tree: exit 0, 9.06 s; its `mkdocs.yml` navigation
  is in `0179787`.
- Plan-to-implement cost: not measured by this helper (`usage.py` is the main session's).

## Decided

- The author's answer, verbatim: "Another solver first" — "First build the iterative solver the specification
  already requires before any 3D capability (NUM-22). Then measure the planned mesh again." Recorded as §8.2.64 BN1,
  `specification/history/64-wp614s-measure-ruled-the-iterative-solver-first.md`, against the recommendation.
- The helper numbered the new package by insertion, as §8.2.10 J1 did: NUM-22's solver is WP6.15, VER-17 in 3D
  WP6.16, the installed packages WP6.17, tags following. Live texts were renumbered; history records, code reviews
  and delivered plans keep their numbers, BL4 and BL9 gaining a pointer to BN1.
- NUM-22's route (PETSc's `PCFIELDSPLIT` on NUM-21's source-build path, or NGSolve's own Krylov methods and AMG in
  the same blocks) is the Phase 6 plan's open decision 25, WP6.15's plan's, within CON-07. Criterion 16 is new.
- WP6.14's plan status reads "implemented", so `decisions.py` moved its D1 to D7 to the closed page.

## Open

None.

## Next

1. `/np-ship wp 6.14` on PR #234 (`.claude/skills/np-ship/SKILL.md`), from its §0: the review of the package's
   three commits `51386fe`, `c75e11c`, `0179787` against the plan. The ship deletes this note in its commit after
   the review.
2. After the merge, `/np-plan wp 6.15`: NUM-22's iterative solver, from the Phase 6 plan's WP6.15 entry, open
   decision 25 and criterion 16.
