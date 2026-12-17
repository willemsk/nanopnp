# WP8.23 hand-off, plan

- **Step:** plan, finished (`np-plan/write.md`, *Finishing*, step 5). The plan and its rulings are committed; the
  main session's fresh-context review of the plan comes next (RUL-p855-1).
- **Done:** `c098ce7` docs: WP8.23 plan draft; `51e3434` docs: WP8.23 hand-off, plan; `b3267f4` docs: WP8.23
  implementation plan, which finishes `wp8.23-the-plugin-interface-opened.md`, writes the ruling record
  `specification/history/wp8.23-the-plugin-interface-opened.md` with its holds file, defines VER-113 in §7.2 and
  Appendix A, and rewrites this stream's `current.md`.
- **Measured:** the plan holds 3,471 words (cap 3,850); 1,628 sit outside Grounding and Implementation details (cap
  1,650); Implementation details hold 955 (cap 1,100); the In brief 273 (cap 275). `current.md` holds 460 words
  (cap 500), its In brief 193. `decisions.py --check` passes, and so do the 3 `records` tests.
- **Decided:** the author's answers are recorded as RUL-8.23-1 (a plugin's kind of item is project files, as
  recommended), RUL-8.23-2 (no upload size limit, against the recommendation of 2 GB) and RUL-8.23-3 (the code
  field is a plain fixed-width box, as recommended). The plan keeps twelve decisions because the entry opens eleven
  separate surfaces. The plan decided that a right-click and Shift+F10 open an item's row menu, and that an old
  project's saved Analysis tab opens the queue once. These clauses are amended by the items that build them: §5.3.5,
  §5.5, ADR-004's two NOTEs and VER-101 (i) to (m). The pull request's title and body are in
  `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md`.
- **Open:** none for the author.
- **Next:** the main session lands `b3267f4` and this note, opens the plan's pull request from `np-pr-title` and
  `np-pr.md`, then runs `/np-plan wp 8.23 review` (`np-plan/review.md`, *The review*): `code-review` at medium
  effort on the plan's head in a fresh context. If the review reports findings, a fresh fixer helper starts at
  steps 3 to 5 of *The review*, reading `docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md` as the review
  left it.
