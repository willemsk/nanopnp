# WP8.12 hand-off, plan review

- **Step:** Plan, its review: the main session's review at `c3864ab` reported 19 findings; 18 are fixed and
  committed, and finding 6 is put to the author in one question (`ASK`). Opus 5.5 at high, the author's choice.
- **Done:** `docs: WP8.12 implementation plan, review fixes` (the plan, VER-112 (a), (b), (f), (g) and (k), the
  record's preamble, the position page, `docs/code_reviews/wp8.12.md`); this note. The PR body of #873 is updated
  from `$(git rev-parse --git-common-dir)/np-pr-873.md`, its *Fresh-context review* box unticked.
- **Measured:** The plan after the fixes: 3,785 words; 1,649 outside *Grounding* and *Implementation details*
  (1,650 allowed); the details 1,099 (1,100 allowed); the In brief 261 (275 allowed). `uv run pytest -m records`
  and `uv run just docs` pass on the tree.
- **Decided:**
  - Finding 7: the plan narrows back to its entry, so no question is needed. The three tables are tabs that
    `BottomPanel.tsx` lists while Analysis is shown, `panels.register` is dropped, and WP8.23 keeps plugins' tabs.
    The record's preamble says so.
  - Finding 6: listing the `probe`, `cut` and `show` writes in `frame.UNRECORDED` cannot honour WB-107 as written.
    Each changes `results.yaml`, and `History._check` refuses the next undo of a step holding that file and empties
    the history. The choice is therefore the author's. Until it is ruled, D10, D11 and VER-112 (h) say nothing new,
    and the plan's *Open questions* holds it.
  - Finding 12, the fourteen decisions: kept. D2, D3 and D14 are a ruling or a required row. Each of the other
    eleven fixes a different surface (the shells, the frame's tree, *Data*, the file's keys, the scenes, sweeps,
    names, the marks and tables, the shown run and defaults, the review items, the verification). Merging any two
    would hide a choice the builder must not re-decide.
- **Open:** One question, handed back verbatim in the `ASK`: "Should moving a probe or a cut on a results map, and
  choosing which run Analysis shows, be steps that Ctrl+Z takes back?" Options: "Steps of the history
  (Recommended)", "Not steps, as the undo ruling says", and "Probes and cuts are steps; the shown run is not".
- **Next:** With the author's answer, record it as RUL-8.12-3 in
  `specification/history/wp8.12-the-tree-of-results.md` and its `.holds.yaml` (`.claude/skills/np-plan/rulings.md`).
  Replace the record's last preamble sentence and amend WB-107's row in `docs/design/workbench.md` (its "a probe"
  meaning the other suites' unsaved probes, for the first and third options). Then edit
  `docs/plans/phase-8/wp8.12-the-tree-of-results.md`:
  - D10 and D11 state the ruling and cite RUL-8.12-3.
  - *Open questions* returns to "None".
  - The In brief may say again that Ctrl+Z takes back every edit of the tree, if that holds.
  - For the second or third option, item 1 or a new item gives `gui/workbench/history.py` its comparison of
    `results.yaml` by keys, leaving out the ruled keys, and VER-111 (a) and VER-112 (h) are amended.
  - Keep each cap: the outside count is at its limit.

  Commit as `docs: WP8.12 implementation plan, review fixes` with `RUL-8.12-3` in the body. Update the position page
  `docs/plans/phase-8/current.md`, the PR body (In brief, *Verification*, *Specification changes*) and the review
  report's row 6. Then hand back `DONE` with the manager's summary (`.claude/skills/np-plan/summary.md`).
