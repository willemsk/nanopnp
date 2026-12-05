# WP7.16 hand-off

**Step.** Implement: done. Items 1 to 9 ticked; PR #746 opened against `main` (head `ccr-e8158450-vd5u3u`), its body
at the tree's state; the land of this step's commits brings the PR to them. Next is the ship.

**Done.**

- `9330fde` docs: WP7.16 item 8's outcome, whole in both variants (WP7.16 item 8), the Outcome and the tick together.
- `00f74ec` docs: the speed-up's records, QR-07's numbers and PARDISO's measure (WP7.16 item 9).
- `617a9d7` docs: tick WP7.16 item 9.
- This note's commit.

**Measured.**

- PARDISO's `whole` (`$G/pardiso.log`, `exit 0`, on `21a51ee`): solve stage 834.5 s, wall 866.3 s, peak 11,212 MB;
  against UMFPACK solve 0.544, peak 1.264, first factorisation 0.779, later median 0.428; quantities within
  2.9 × 10⁻¹³.
- PARDISO's 33 factorisations at 1,000,560 unknowns: 7 rung-first at 26.2 to 29.0 s, 26 held at a median of 14.7 s;
  UMFPACK's 33 all 31.9 to 40.5 s, so its `Update()` saves nothing at that size.
- `uv run just docs`: `exit 0` on the item 9 tree.

**Decided.**

- Appendix A counts QR-07 as demonstrated by the harness's measure, as QR-06 by VER-39: 68 of 87, 19 "none yet".
- The plan's Grounding named `np-ship/phase.md`'s step 1; the rerun of `whole` is written into step 3's bullet on the
  end-of-phase numbers, and the plan corrected.
- The ruling records' "Open: WP7.16" cells are left as written, as WP7.10's and WP7.15's are.
- The WP plan's measured cost counts the plan and items 1 to 6 only; the ship completes it.

**Open.** None.

**Next.** `/np-ship wp 7.16` on PR #746, Sonnet 5.5 at medium effort (`.claude/skills/np-ship/wp.md` §0): the review
of the package, then CI to green.
