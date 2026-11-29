# WP6.15 hand-off

**Step.** Implement, done: items 1 to 4 committed and ticked; PR #423's body brought to the tree. The ship is next.

**Done.**

- `39012cc` docs: NUM-22's split meets WP6.15's marks on the pore's 3D mesh (item 3's Outcome).
- `0190243` docs: WP6.15 records (item 4).
- This commit: item 4's tick and the hand-off.

**Measured.**

- `R/12`, 212,466 unknowns, one `pnp` step: iterative steps 9.29, 9.01, 9.02 s (median 9.02); peaks 658 to 659 MiB
  (0.64 GiB); 21 GMRES iterations each; per-field differences 2.7 × 10⁻¹⁰, 8.2 × 10⁻¹², 8.2 × 10⁻¹². Direct
  child 47.34 s, 6.00 GiB. Free residual 340.5 to 2.57 × 10⁻⁷ under both.
- `uv run just docs`: green on `0190243`, 19 s.

**Decided.**

- No miss, so no `ASK` and no ruling; the coarser rungs did not run.
- The WP plan's status is "implemented", as WP6.14's was at this step; the ship makes it "delivered".
- Trap 22 (`GMResSolver` silent at its cap) opens §8.1 as "Twenty-two numbered ways ... was, or would have been,
  wrong": the trap is one the code guards against, not one it fell into.
- The branch is still behind `main` (no `src/` commits there); not rebased.

**Open.** None.

**Next.** `/np-ship wp 6.15` on Sonnet 5.5 at medium effort: read `.claude/skills/np-ship/SKILL.md`, then its
`wp.md` §0, which resumes from PR #423 (head `ccr-a8f5529a-gq95fv`).
