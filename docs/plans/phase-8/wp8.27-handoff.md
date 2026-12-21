# WP8.27 hand-off

**Step.** Plan, draft done: [the plan](wp8.27-continuum-and-physics-a-second-pass.md) holds its scope, fifteen drafted
decisions and their grounding at `a2c71d6`; three decisions wait for the author (D1, D7, D8).

**Done.** `f09ba88` docs: WP8.27 plan draft (the plan file), then this note.

**Measured.**

- The draft: 3,149 words; 1,797 outside `### Grounding`, of which `### Decisions` is 1,547, against the caps' 1,650
  for the whole plan outside Grounding and Implementation details.
- `data/corrections/willems2020_nacl.yaml`: 176 lines, its sources and errata in comments.
- `declaration(...).unread`: `pnp-ns` 19 leaves, `pnp` 8, `pb` 23, `pb-linear` 25, `poisson` 26, `epnp-ns` 0.
- Shipped terms with no verifying case: 0, across the six registered models.

**Decided.**

- The planning model: Opus 5.5 at xhigh, to save Fable's quota; lanes: serial, by the author (D15).
- Close calls taken by the plan, for the report: D10 draws f^w alone after a concentration is typed too, settled by
  RUL-P8.4-12's "the wall factor is drawn"; D13 holds Physics' shown state per browser tab and leaves Continuum's
  shared by project and model, as Meso's is, since the ledger names Physics alone; D2 keeps the form's band rows
  beside the histogram's picking bars; D11 opens no field for the axis, an interface or the electrolyte.
- New identifiers to claim at the finish: VER-118 (with Appendix A's rows), RUL-8.27-1 to RUL-8.27-3 in
  `specification/history/wp8.27-continuum-and-physics-a-second-pass.md` and its `.holds.yaml`. VER-118, WB-130 and
  RUL-8.27-* were free at `a2c71d6`.

**Open.** Asked of the author, verbatim:

1. "WP8.27 carries sixteen of the audit's findings across two suites: Continuum (the mesh's quality, Region's grips,
   Mesh's parts, the mesher, a label) and Physics (the electrolyte's parameter file, muting, the wall factor, clicks
   on Conditions, variable names, ranges, picks per tab, unverified terms). Its plan needs fifteen decisions, so it
   runs over the plan's word limits, as WP8.26's did by your ruling. Keep it one package, or make Physics' half a
   package of its own? (the plan's caps; RUL-8.26-1)"
2. "Physics › Electrolyte will let you choose the electrolyte's parameter file (its fitted values and corrections;
   today only the shipped NaCl set), add one from your computer, or clone the chosen one into the project as your
   own copy. How should you edit your copy? The phase plan says 'cloned and edited' and leaves how open. (ledger
   4.4-2)"
3. "When the chosen model does not use a control (pnp-ns reads no correction; a correction set to none makes its Bulk
   and Wall switches meaningless), Electrolyte today shows those switches ON, a held note, and a blank chart, as the
   audit's screenshot shows. How should such controls be muted? (ledger 2-4, 4.4-4)"

**Next.** Record the answers in `specification/history/wp8.27-continuum-and-physics-a-second-pass.md` with its
`.holds.yaml` (`np-plan/rulings.md`), RUL-8.27-1 to RUL-8.27-3 for D1, D7 and D8, and rewrite those three rows to the
ruled choice, the status line, and drop the draft's blockquote under the normativity note. If D7 is ruled the recommended text edit, add a pointer in the first cell of RUL-8.22-4's row in
`specification/history/wp8.22-undo-and-redo.md` and update its line in `wp8.22-undo-and-redo.holds.yaml`. If D1 is
ruled a split, stop and run `/np-plan amend 8` first. Then follow `.claude/skills/np-plan/write.md`: write the In
brief, Implementation details, Work items (the amendments with their items: WB-87 with D4, §5.3.1's NOTE with D13,
VER-104 and VER-105 where changed), Verification (VER-118, new, defined with its rows), Out of scope and Open
questions; update `docs/plans/phase-8/current.md`; run `.claude/skills/np-plan/self-check.md`; commit `docs: WP8.27
implementation plan`.
