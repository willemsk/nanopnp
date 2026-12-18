# WP8.24 hand-off, plan

- **Step:** Plan, finished. The plan is committed with its rulings, VER-114 and the phase plan's amendment; its
  fresh-context review has not run.
- **Done:** `4f70131` docs: WP8.24 plan draft; this commit, `docs: WP8.24 implementation plan`.
- **Measured:** The plan: 4,270 words against 3,850 at most; 2,390 outside Grounding and Implementation details
  against 1,650; Implementation details 1,090 against 1,100; the In brief 268. The self-check's runs:
  `decisions.py --check`, `ruff check`, `duplicates.py`, `pytest -m records` (6 passed) and `just docs` (exit 0)
  pass; `prose-only.sh` exits 0. The section's band, on `cylindrical_pore_case` over eight bands 0.02 to 0.6 nm
  wide: the total within 2.9 × 10⁻⁸ of the recorded current, a species within 8.7 × 10⁻⁸; 9.8% off beyond a face,
  unchecked.
- **Decided:** The author's answers, recorded as RUL-8.24-1 to RUL-8.24-3: "One package (Recommended)", "Between
  the faces only (Recommended)", "The plotting library (Recommended)"; no objection to the residuals' straight
  lines. After the draft, the plan set two tolerances for the streamlines: 10⁻⁴ of the window's shorter side for a
  drawn map and 10⁻¹⁰ in criterion 18's test, because a solved velocity's gradient jumps at each cell edge. No
  assertion is made at the drawn tolerance. The word caps are exceeded under RUL-8.24-1. The stream's `current.md`
  was stale (WP8.30 and the night-legs chore are on `main`) and is rewritten.
- **Open:** None.
- **Next:** The main session opens the plan's pull request from `np-pr-title` and `np-pr.md` under
  `$(git rev-parse --git-common-dir)`, then runs the fresh-context review of the plan,
  `/np-plan wp 8.24 review` (`np-plan/review.md`; RUL-p855-1), on
  `docs/plans/phase-8/wp8.24-the-results-extended.md` at the landed head, and ticks the pull request's
  *Fresh-context review* box once its fixes have landed.
