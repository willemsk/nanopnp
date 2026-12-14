# WP8.21 hand-off

**Step:** plan, finished: the author's three answers recorded, the plan written and self-checked, the specification
amended. The plan's pull request is not yet open: its title and body are in `<git common dir>/np-pr-title` and
`<git common dir>/np-pr.md` for the main session to open after the land.

**Done:**
- `06fab9c docs: WP8.21 plan draft` and `1c081e8 docs: WP8.21 hand-off, plan draft`, landed at `f1dca57`.
- `57c3b24 docs: WP8.21 implementation plan`: the plan's In brief, Implementation details, fourteen work items,
  Verification, Out of scope and Open questions; D3, D6 and D10 ruled; the ruling record
  `specification/history/wp8.21-the-shared-views-second-pass.md` with its `.holds.yaml`; WB-85, WB-111 and WB-112;
  VER-103 (q) to (x) and its Appendix A line; VER-102 (s); the Phase 8 plan's entry and criterion 8, the replaced
  text in `phase-8-record.md`; `current.md`.
- `docs: WP8.21 hand-off, plan finish`: this note.

**Measured:**
- The plan: 3,349 words (cap 3,850); 1,648 outside the Grounding and Implementation details (cap 1,650); the
  Implementation details 952 (cap 1,100); the In brief 261 (cap 275).
- `current.md`: 386 words, its In brief 159.
- `uv run .claude/scripts/decisions.py --check`: exit 0.

**Decided:**
- The author answered every question with its recommendation: RUL-8.21-1 (a drag draws a zoom box), RUL-8.21-2
  (properties pane, the bar's ends as buttons), RUL-8.21-3 (where each has content, plus SVG).
- The finish ran on Opus 5.5 at `xhigh`, the draft helper resumed (RUL-p808-2).
- The lanes stand: 780 minutes serial and 585 in lanes, 195 saved, exactly a quarter (RUL-p722-2's floor).
- A view's bar end reaches its box through a new hidden host command, `app:show-property`, built in serial item 3,
  because no plugin can focus a view's property today.

**Open:** none.

**Next:** the main session lands, opens the plan's pull request with `gh api repos/{owner}/{repo}/pulls -f
title="$(cat <git common dir>/np-pr-title)" -f head=<the branch> -f base=main -F body=@<git common dir>/np-pr.md`, and
runs the fresh-context review of the plan on its landed head (`.claude/skills/np-plan/review.md`, step 2;
RUL-p855-1), reporting only; a fresh `np-planner` fixes any findings from step 3.
