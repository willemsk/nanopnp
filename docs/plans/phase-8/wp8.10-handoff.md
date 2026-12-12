# WP8.10 hand-off

**Step**: plan, finished. The plan is written on the author's three answers; its pull request's title and body
wait in the git directory for the main session.

**Done**

- `2c6e9ad` docs: WP8.10 plan draft
- `25727a0` docs: WP8.10 implementation plan

**Measured**

- The plan's words: 3,776 of at most 3,850; 1,648 of 1,650 outside `### Grounding` and `### Implementation
  details`; the details 1,088 of 1,100; the In brief 266 of 275.
- Lanes: 880 minutes serial; 775 with the host (item 2) beside the logic (item 3).
- `decisions.py --check` passes; the `records` tests, 3 passed in 10 s; `uv run just docs` passes, the site built
  in 9 s.

**Decided**

- The author took the recommendation on each question: RUL-8.10-1 to RUL-8.10-3.
- Decided by the plan and close, for the review and the author's merge: *New study* is the frame's, a + at the head
  of *Studies*, where WB-46 put it beside the study's select (D10); *Result* waits for WP8.12 (D9); REV-263's
  finding 12 closes as built and the true minus goes to WP8.16 (D12); the shots of a result in REV-275's point 6
  go to WP8.12, which narrows the phase plan's entry (D13).
- Added after the draft, each in *Implementation details*: the host's commands `app:show-tool` and `app:ask`, so
  that the graph, a plugin's own view, can show a tool and ask first; *waiting*, a fifth word of Runs' row (D2);
  the sweep's plan kept until a file, the count of the queue's ended entries or the showing changes (D7), since
  any study's run may fill the store.
- *Grounding*'s D6 line is corrected: the pane's `set_variable` takes a unit, and each call passes an empty one.

**Open**

Nothing for the author but the plan's merge.

Not verified: that no browser test of Physics, Continuum or Molecular presses *Stop exposing* and expects the
write at once (none names it); that `store.askFirst` tells a cancel, which `app:ask` needs; how long VER-108 (i)'s
run takes in CI; how 17 band labels read in `views:plot`. No browser ran and no front end was built.

**Next**

The main session lands these commits and opens the plan's pull request from `np-pr-title` and `np-pr.md` in
`$(git rev-parse --git-common-dir)`. Then `/np-plan wp 8.10 review`. After the plan's merge, the build's first
helper reads `.claude/skills/np-implement/wp.md` and `docs/plans/phase-8/wp8.10-study-and-the-runs.md`, and starts
at item 1, the seam.
