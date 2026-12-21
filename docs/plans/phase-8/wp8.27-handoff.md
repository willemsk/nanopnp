# WP8.27 hand-off

**Step.** Plan, written: [the plan](wp8.27-continuum-and-physics-a-second-pass.md) is complete, its self-check run;
next is the main session's fresh-context review of it.

**Done.**

- `f09ba88` docs: WP8.27 plan draft; `d5a9bbf` docs: WP8.27 hand-off, plan draft (both landed in `f326ba4`).
- `55ec409` docs: WP8.27 implementation plan, with VER-118 and Appendix A's rows, WB-130 and WB-131, the ruling
  record `specification/history/wp8.27-continuum-and-physics-a-second-pass.md` and its holds, RUL-8.22-4's pointer,
  and `docs/plans/phase-8/current.md`.

**Measured.**

- The plan (`wc -w`, headings included): 5,181 words in all; Grounding 1,393, Implementation details 695, 3,093
  outside both (Decisions 1,551, Verification 610, Work items 350); In brief 271. Over the caps (3,850; 1,650;
  1,100) by RUL-8.27-1.
- `docs/plans/phase-8/current.md`: 448 words, its In brief 168.
- `uv run pytest -m records`: 7 passed. `uv run just docs`: built, exit 0.

**Decided.**

- The author's answers, recorded as RUL-8.27-1 (one package, over its caps), RUL-8.27-2 (the project's own set
  edited as text in the workbench) and RUL-8.27-3 ("Folded away", against the recommended muting in place).
- RUL-8.27-2's box saves as it is left, the form's rule for every field, so no separate *Save* button: the ruling
  record and WB-130 say so.
- RUL-8.27-3 takes REV-8.14-2 into item 7, since `Form.tsx` changes for folding sections.
- D13's range with one end writes each end at once, so the range's held end goes: VER-111 (b) and WB-107 drop it in
  item 5, with §5.3.1's NOTE.
- Close calls for the summary: D10 (the wall factor alone after a concentration too, by RUL-P8.4-12), D13 (Physics'
  shown state per tab, Continuum's and Meso's left shared), D2 (the form's band rows kept beside the histogram's
  bars).
- Models: planned by Opus 5.5 at xhigh, to save Fable's quota; built by Opus 5.5 at high; lanes serial.

**Open.** None.

**Next.** The main session runs the plan's fresh-context review (`.claude/skills/np-plan/review.md`, step 2) on the
plan's landed head of `docs/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md`, after opening its pull
request from `np-pr-title` and `np-pr.md` in the git common directory (RUL-p855-1). Findings go to a fresh fixer at
step 3; none, and the *Fresh-context review* box is ticked.
