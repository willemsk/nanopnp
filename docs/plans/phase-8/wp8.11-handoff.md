# WP8.11 hand-off, ship (pulling in REV items)

**Step:** Ship, after the review. The author said "Pull in REV items" for PR #850 (head 6a2cfcc9, CI green, not merged). REV-8.11-1, REV-8.11-2 and REV-8.11-3 in `docs/project/review/` are being pulled in (BF5, BF8).

**Done:** Nothing committed yet beyond this note. The worktree was reset to 6a2cfcc9.

**Measured:** None.

**Decided:** The author's word "Pull in REV items" covers all three items. Following the reviewer's recommendations: REV-8.11-1 follows the newest run that reached its quantities (as `StudyModel.runs` filters) and amends §5.3.5; REV-8.11-2 reports a problem for an entry naming a study the project does not index, none for a study not yet run, and amends §5.3.5's sentence on the results' own problems; REV-8.11-3 is a planning practice (a clause's amendment goes in the item that builds the behaviour) written into `.claude/skills/np-plan/` guidance.

**Open:** None.

**Next:** Hand back `WORKER` (np-builder) to fix the three items, each as its own commit with its REV file's `status` set to `fixed`. Then hand back `REVIEW` (np-reviewer, `effort: medium`) on the diff alone. Then set the plan Outcome and PR **Verification**, delete this note, and go to §5 (WAIT).
