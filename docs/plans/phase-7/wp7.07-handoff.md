# WP7.07 hand-off

## Step

Plan, second helper (Opus 5.5 at high): the plan is finished on the code at `b75f975` and self-checked; it waits
for the author's merge of its pull request, `docs: plan WP7.07: The library's shape`.

## Done

- `a96e086` `docs: WP7.07 plan draft`, by the first helper (Fable 5.2 at high).
- `docs: WP7.07 implementation plan`, this helper's one commit: the plan, `wp7.07-the-librarys-shape.md` beside
  this note; the ruling record `specification/history/wp7.07-the-librarys-shape.md` with its `.holds.yaml`
  (RUL-7.07-1); the Phase 7 plan's status line, WP7.07 entry and open decision 13, the replaced text in
  `phase-7-record.md`; `current.md`.

## Measured

- 3,380 words in the plan (cap 3,850): 770 in Grounding, 964 in Implementation details, 1,646 outside both
  (cap 1,650); 258 in the In brief.
- 49 public members of `Project`: twelve kept, 36 moved to the six parts, `open_items` gone.
- 27 `Project.<method>` pointers outside `specification/history/`: 26 in the specification, one in
  `docs/design/workbench.md`.

## Decided

- The author answered "Named parts, old calls gone (Recommended)" (RUL-7.07-1) and picked Opus 5.5 at high
  effort for this helper.
- The ruling amends no clause: IF-01's NOTE already lets the surface break before v1.0 with the break in the
  changelog. Its holds line points at §5.3.1's, §5.3.2's and §5.3.5's pointers and VER-60, open for WP7.07.
- The self-check found one gap, fixed: item 6 now names the six classes, `ProjectModels` to `ProjectWindow`.
- WP7.06 is on `main` (`b75f975`); `current.md` now says merged.

## Open

None.

## Next

The author merges the plan's pull request. Then the build: restart the branch from `origin/main`
(`git checkout -B ccr-e5177109-xnba3l origin/main`), read `docs/plans/phase-7/wp7.07-the-librarys-shape.md`, and
start at work item 1 as `.claude/skills/np-implement/wp.md` says; the first land takes `--lease` with the sha last
pushed.
