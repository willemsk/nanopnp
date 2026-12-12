# WP8.10 hand-off

**Step**: plan. The draft holds `### Decisions` and `### Grounding`; three decisions are with the author.

**Done**

- `2c6e9ad` docs: WP8.10 plan draft

**Measured**

- The draft's words: 2,072; outside `### Grounding` 1,037 of at most 1,650.
- `states.boot("solved")`: 25 s. Its record: 17 rungs, 83 Newton steps; replayed in 1 ms.
- A sweep's plan and forecast: 8 ms and 15 ms for 2 points, 52 ms and 159 ms for 21.
- The comparable package, WP8.09: 2 sessions, 11.6 agent hours, 14 touches.

**Decided**

- Three questions of six candidates. Decided by the plan, each a close call for the summary: *New study* is the
  frame's dialog (D10), since a served form needs a selected study and a project may hold none; *Result* waits for
  WP8.12 (D9); REV-263's finding 12 closes with no change and the true minus goes to WP8.16 (D12).
- A running run's plot follows each Newton step by a topic of its own, `study:run`, named by a call of
  `Opened.later` that arms itself again while a run of the study has not ended: the queue's topics would read the
  problems again at each step.
- A run's queue line reaches Runs by `Entry.tool`, sent as `EntryView.tool`; the host shows the tool's suite and
  row, and adds `entry` to that tool's next `shown` write.

**Open**

1. "Where should a run's convergence plot, its table of rungs and the study's list of runs stand in the new
   workbench?" (D8): three areas, the plot with the rungs under it and the runs at its right (recommended); the
   rungs kept in the pane; or one area of three tabs.
2. "How should Study setup show the study as a graph?" (D5): the workbench's own drawing (recommended); Mermaid, as
   today; or no graph, links in the form.
3. "How should a new variable of a study get its unit?" (D6): a unit box beside the value (recommended); read from
   the typed text; or a short list of units.

Not verified: Mermaid's built size, its licence under CON-09 and whether its boxes take the
keyboard; how 17 band labels read in `views:plot`; today's Study screens. No browser ran and no front end was built.

**Next**

Read `.claude/skills/np-plan/write.md`, `rulings.md`, `self-check.md` and `summary.md`, and
`.claude/workflow/in-brief.md` and `lanes.md`. Then, in `docs/plans/phase-8/wp8.10-study-and-the-runs.md`:

1. Record the answers as RUL-8.10-1 to RUL-8.10-3 in a new `specification/history/wp8.10-study-and-the-runs.md`
   with its `.holds.yaml`, each with a `WB-` row from WB-98 in `docs/design/workbench.md`; rewrite D5, D6 and D8 as
   ruled, and the design document's four Study rows. An answer for Mermaid adds its vetting and pin to the items.
2. Write *Implementation details*: the interface's additions (a write's answer `tool`, `EntryView.tool`, `shown`'s
   `entry`), the side's reads and writes, each tool's form, the frame's dialog and its write `new-study`, the topic
   `study:run`, the ticks' rule, `study.states.json`.
3. Write the In brief, the work items, *Verification* (VER-108, new, in
   `specification/07-verification/02-tier-1.md`, with Appendix A), *Out of scope* (link 4 and the deviations' shot,
   WP8.12; the true minus, WP8.16) and *Open questions*. Set the status line.
4. Add a `**Placed**` line to REV-261, REV-263 and REV-275 for what D9 and D12 move or close.
5. Judge the lanes by `lanes.md` and write D14. A candidate: A, the logic (`gui/web/study.py`, `runs.py`,
   `study_tools.py`); B, the host (`web/src/frame/`, `gui/workbench/frame.py`); the seam before, the side after.
6. Replace the In brief and the Position's last lines of `docs/plans/phase-8/current.md`.
7. Run the self-check and `uv run .claude/scripts/decisions.py --check`; commit
   `docs: WP8.10 implementation plan`; write `np-pr-title` and `np-pr.md` under
   `$(git rev-parse --git-common-dir)`; hand back `DONE` with the manager's summary.
