# WP8.20 hand-off

**Step:** plan, done: the plan is written, self-checked and committed; its fresh-context review comes next
(`np-plan/review.md`; RUL-p855-1).

**Done:**
- `9921351` docs: WP8.20 plan draft
- `6ecc4d8` docs: WP8.20 hand-off, plan draft
- `85abadc` docs: WP8.20 implementation plan
  ([the plan](wp8.20-the-frame-tightened-and-made-robust.md);
  [the rulings](../../../specification/history/wp8.20-the-frame-tightened-and-made-robust.md))

**Measured:**
- The plan: 3,678 words; 1,649 outside `### Grounding` and `### Implementation details` (cap 1,650); details 914;
  the In brief 270.
- Lanes: 1,320 minutes serial against 1,005 with lanes of items 5 to 7 and 9 to 11, 315 saved, under the quarter
  (330), so serial.
- `uv run just docs`, `decisions.py --check` and `pytest -m records` pass at `85abadc`.

**Decided:**
- The author's answers, each the recommendation: "Refuse while used; always ask (Recommended)", "Continuum and
  physics only (Recommended)", "The check's result (Recommended)"; recorded as RUL-8.20-1 to RUL-8.20-3.
- Model and effort: Opus 5.5 at `xhigh` for the draft and the finish, the author's choice (Fable's quota spent);
  lanes where they pay, which fell to serial.
- A tab's title stays in each view's subject, which keys saved workspaces and the suites' test helpers; the host
  shortens the label alone (D5).
- The plan holds 14 decisions, beyond the caps' six, because the package carries about 30 ledger lines that the
  author ruled into one package (RUL-P8.4-11); the words stay within the caps.
- The PR's title and body are in `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md`, its review box
  unticked.

**Open:** none.

**Next:** the main session opens the plan's pull request from `np-pr-title` and `np-pr.md` after landing, then runs
step 2 of *The review* in `.claude/skills/np-plan/review.md` (`code-review` at medium) on the landed head of
`docs/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md`, reporting only; a fresh `np-planner` fixes any
findings from step 3.
