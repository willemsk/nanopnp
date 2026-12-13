# WP8.20 hand-off

**Step:** plan, the draft done; three decisions are with the author (`np-plan/wp.md`, *Putting the decisions to the
author*). The completion helper continues at `np-plan/write.md`.

**Done:** `9921351` docs: WP8.20 plan draft
([the plan](wp8.20-the-frame-tightened-and-made-robust.md): title, scope, D1 to D14 drafted, `### Grounding` at
`bb6a2f2`).

**Measured:**
- `uv run just web` at `bb6a2f2`: 9 `noDescendingSpecificity` warnings, `frame.css` lines 1951 to 2099.
- The draft: 2,038 words, `### Decisions` 793, `### Grounding` 1,070.
- Comparable costs: WP8.04, 10.3 agent hours; WP8.10, 880 minutes serial.
- A first split for D14: serial items about 510 minutes; lane A (layout: `ActivityBar`, `App`, `PaneHead`,
  `Properties`, `frame.css`, `dock.ts`) about 360; lane B (the page's faults and robustness, a new `panel.css`) about
  450. Serial 1,320 minutes against 975: 345 saved, over a quarter, if the seams (`FrameSizes`' fields,
  `Command.hidden`, tone `ok`, the states' shape, `panel.css`'s import) come first.

**Decided:**
- Model and effort: Opus 5.5 at `xhigh`, the author's choice (Fable's quota spent). Lanes: Lanes where they pay
  (Recommended).
- No patch of Lumino is kept: `super`'s accessors and a press flag of the bar's own replace the descriptor and
  `_dragData`; the Tab order stays the frame's own key handling (D8).
- In brief's cost: about three carried sessions, 18 to 28 agent hours, about six touches (the three questions, the
  plan's merge, the digest's cards, the package's merge).
- The caps are tight: trim `### Decisions` to about 600 words once ruled; the report explains the 14 decisions.

**Open** (handed back as `ASK`, verbatim):
1. "What should Delete do for a model in the project tree? This package adds Delete to each model's menu in the
   tree, the first action in the workbench that removes a model; undo arrives two packages later (WP8.22). You
   asked earlier for a safeguard before anything that deletes, like GitHub's danger zone (REV-240). Nothing decides
   yet what happens when a study still uses the model." Offered: refuse while used, always ask (recommended);
   delete with its studies; delete, the studies showing a problem.
2. "What should 'New model' in the project tree make? This package adds a + at the head of the model branches, as
   Studies has one. A new continuum or physics model starts from the defaults and can be edited at once. A new
   molecular model cannot yet take its first structure file: the library checks each value against a whole case,
   and a structure needs its symmetry in the same step (REV-242's first point, placed with the guided route,
   WP8.17)." Offered: continuum and physics only (recommended); all three now; all three, structure asked at once.
3. "What should the footer under each tool's settings show beside its main button? The layout you approved (the
   audit's Wireframe A) keeps each tool's main action, such as Build mesh, in a footer that stays in view, 'with the
   tool's verdict'; the design does not say what the verdict is. Today a check's result, such as 'Quality gate
   passed: least SICN 0.72', is a note in the form that scrolls out of view." Offered: the check's result
   (recommended); the build state; the button alone.

**Next:** read the answers, then write `specification/history/wp8.20-the-frame-tightened-and-made-robust.md` and its
`.holds.yaml` (`np-plan/rulings.md`; RUL-8.20-1 to RUL-8.20-3, amending WB-103 for the footer and REV-240's and
REV-242's placings as ruled), set D3 and D7 in the plan, and continue at `np-plan/write.md`'s *Work items*:
In brief, the work items with the lanes row, *Implementation details*, *Verification* (VER-102 (q) and the next
free `VER-` for the library's rename, deletion and typed numbers), *Out of scope*, `docs/plans/phase-8/current.md`,
the self-check, `docs: WP8.20 implementation plan`, and the PR files in `$(git rev-parse --git-common-dir)`.
