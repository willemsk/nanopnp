# WP8.11 hand-off

**Step.** Plan, first helper: the draft is committed and grounded at `4b3976d`; one decision, D3, is handed back
as `ASK`. Fable 5.2 at high wrote it; lanes where they pay, by the author.

**Done.**

- `70ed554d` docs: WP8.11 plan draft ([the plan](wp8.11-the-results-file.md)).

**Measured.** All of it is in the plan's *Grounding*, D4, D5 and D7. Not there: two runs of
`write_charged_tube`'s case in a project take 17.8 s, which is why D7 takes the cylindrical pore (1.2 s);
comparable library packages measured 2.0 to 3.0 agent hours (WP7.03, WP7.04, WP7.06, WP7.18).

**Decided.** What no record holds yet:

- The plan is written under D3's recommended answer, the move at the results' first opening. Under it:
  `ProjectResults.read` runs the move whenever `comparisons/` holds a file; `Project.create` no longer makes
  `comparisons/`; the kind `comparison`, `ComparisonFile` and `ProjectRuns`' three comparison methods stay until
  WP8.13, whose entry in the Phase 8 plan gains "the comparison kind and its methods leave with it" (its previous
  text quoted in `phase-8-record.md`); WP8.12's tree is the first caller. The cost is about 3 agent hours.
- Another answer moves this, and needs `gui/web/frame.py`'s rail and `gui/web/analysis_tools.py` grounded again
  before writing:
  - **At the project's opening, Comparison rewired:** `Project.open` runs the move after `index()`; `comparison`
    leaves `ITEM_KINDS`, `FOLDERS`, `ITEM_SUITES` and `LIBRARY_FIELDS`, and a project file's `library.comparisons`
    is read and dropped; `ProjectRuns`' three methods read and write the node and its group; an item 6 changes
    `gui/web/analysis.py`, `analysis_tools.py`, `pages.py`, `frame.py`, `changes.py`, `states.py` and
    `.claude/scripts/gui/render_shell.py`, about 120 minutes, done when
    `tests/tier1/test_gui_screens.py` passes with `NANOPNP_REQUIRE_BROWSER=1`.
  - **At the project's opening, Comparison removed:** the same library changes; item 6 deletes the Comparison tool,
    its three routes, `states.py`'s and `render_shell.py`'s `tube-bias` and VER-78 (o), about 60 minutes; the
    ruling is a line of WP8.13's list.
- Out of scope, each WP8.12's: the default tree (WB-62), a run named by what differs (WB-63), the links (WB-61),
  the other plot types and their samplings (WB-56), the default quantities (WB-59) and every run in Data
  (REV-273's point 1). A converter of the file: v1.0's (BC20).
- Eight decisions against a guideline of six; the plan says why, and the report repeats it.
- Close calls the report names: D1's map-only plot group; D5's check per definition.
- The author's touches: this answer and two merges.

**Open.** The question handed back, by its header:

1. *Comparisons*: "When should a project's saved comparisons move into the new results file?"

**Next.** With the author's answer:

1. Read this note, then `docs/plans/phase-8/wp8.11-the-results-file.md`, then
   `.claude/skills/np-plan/write.md` and `rulings.md`, `.claude/workflow/in-brief.md`, and
   `.claude/rules/physics-numerics.md`, `python.md` and `tests.md`.
2. Write `specification/history/wp8.11-the-results-file.md` and its `.holds.yaml`, RUL-8.11-1, laid out as
   `wp8.10-study-and-the-runs.md` beside it; amend §5.3.5's "From that package" sentence with the moment ruled.
3. In the plan: set D3 to "ruled by the author (RUL-8.11-1)"; apply what the answer moves; write the In brief
   before `## Execution brief`; move *Drafted for the finish* into `### Implementation details`,
   `### Work items` (a checkpoint after item 5), `### Verification` and `### Out of scope`, and delete it; confirm
   D8; set the status line, naming this helper's model; *Open questions* to "None".
4. Add VER-109's row to `specification/07-verification/02-tier-1.md` and to Appendix A's FR-32 row.
5. Replace the In brief and the Position of `docs/plans/phase-8/current.md`.
6. Run `self-check.md`; count the words against the caps; commit `docs: WP8.11 implementation plan`; write the
   pull request's title and body under `$(git rev-parse --git-common-dir)`; hand back `DONE` with the manager's
   summary.

```bash
uv run .claude/scripts/decisions.py --check
uv run .claude/scripts/clause.py VER-108
```
