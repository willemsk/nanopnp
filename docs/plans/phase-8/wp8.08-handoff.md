# WP8.08 hand-off

**Step.** Implement: done. Every item ticked, 1 to 10; the package is finished and its PR,
[#816](https://github.com/willemsk/nanopnp/pull/816), `feat: WP8.08 — Molecular in the rebuilt workbench`, is open
against `main` from `claude/elegant-babbage-oofv8w`, its body stating that the review waits for `/np-ship`. The ship
is next.

**Done.**

- `35f52e2` docs: WP8.08 delivered: both plans' status and the stream's position

**Measured.**

- `uv run just docs` on the finished tree: green, 25 s.
- The marks stand as measured at `377f75e` (item 9, `docs/design/audit/wp8.08.json`); item 10's changes were not
  measured again by the kit, only by the touched tests (28 passed).

**Decided.**

- The PR's identifiers: VER-106 (a) to (l), VER-102 (m), VER-103 (l), (m), VER-48's worded checks by tests; QR-13 by
  C3; QR-16 by K1 to K4; ADR-004's *Plugins*, IF-09, FR-31, FR-34, WB-90 to WB-92, RUL-8.08-1 to RUL-8.08-3 and
  REV-241, REV-262 in part checked against the code, verified at review.
- The tag: the repository gives the merge the next `v0.9.0-alpha.N` in merge order, `v0.9.0-alpha.6` if it merges
  next after WP8.07's `v0.9.0-alpha.5`.

**Open.** None.

**Next.** Ship: `/np-ship wp 8.08` on PR #816, by `.claude/skills/np-ship/wp.md` §0, which resumes from the PR. First
command: `gh api repos/willemsk/nanopnp/pulls/816 -q '[.head.sha,.state]'`.
