# WP8.08 hand-off

**Step.** Implement: item 8 begun, not ticked; a helper fixed the failed land of `c8798e6`. The branch is `claude/elegant-babbage-oofv8w`; no
package PR is open yet.

**Done.**

- `c8798e6` fix: Molecular's faults from the measures (WP8.08 item 8). The plot's table class `np-views-table`
  was also the table view's root class: every table view was set in the monospace, and its row heads stood sticky
  over the head (the missing "Group", the rows over the head); now `np-views-plot-table`. A row head on one line, a
  picked row's left bar (K2's "selected fill" at 1.07), the filter box at 24 px (K2's compact target) and hidden
  with no row. `FormTable.folded`; *Chains in the file* opens folded. `numbers.shown` writes the degree against its
  number (WB-21 amended). The file field's buttons on one line. A PQR model's *Built*: "Nothing to build: …". The
  keys walk's `slow` actions wait for the draw (K3 light's `find-residue` timed out on the first load); the file
  dialog opens by the keys (K2's compact "fill" was a row hovered). REV-8.08-1: a PQR model opens on Prepare,
  deferred to WP8.17.
- `225afb8` fix: a build whose child is still spawning is not taken for one that stopped. The land's push gate
  failed VER-105 c and VER-106 c (a row never built). The queue marks an entry running before it spawns the
  child, and a poll on another thread in that window failed the build as "Stopped" and removed its case folder.
  `SolverProcess.ended` now needs an exit code; a build's and a run's poll read it.

**Measured** (Chromium 158 on SwiftShader, 1440 × 900, the whole pore), the RUN before `c8798e6`.

- K1: 26 runs, 0 with a violation, no page error.
- K2: 52 runs, 22 failing: the three faults above, now fixed.
- K3: dark 22 of 22; light 21 of 22 (`find-residue`). Regions in 47 Tab presses and 21 Shift+Tab presses.
- K11 met: 3 tabs wired, 1 separator, 50 to 58.
- P1 met: 1 build, 1 canvas, 1 mount, draws 33 hidden and 41 shown; the Titratable groups table's first draw
  2,912 ms after the row's click.
- The land fix: with a 1 s pause in the child's start, the build failed as "Stopped" before it and ended
  `done` after it; a whole push selection rerun before it failed VER-106 g the same way.
- After `c8798e6`, K1 on `prepare-blocked`, `protonation-picked`, `pqr`, both themes: 0 of 6 with a violation.

**Decided.**

- A hovered quiet button's fill is pointer feedback, not a state 1.4.11 asks for: the state avoids the hover.
- The PQR model's reset (fault 4) moves WB-75 or D3, so it is REV-8.08-1's, not fixed here.

**Open.** None.

**Next.** Once the land has pushed `225afb8`, go on as before: read the RUN's result, `<git common dir>/wp8.08/kit.log` (the JSON line before `exit`) and the shots in
`<git common dir>/wp8.08/kit/shots/`: K2 and K3 met in both themes, the Titratable groups table's head whole, the
degrees, Chains folded. A fault left: fix it and hand back `RUN` again. Else hand back `WORKER` for K4's walk by
`np-reviewer`, after `docs/design/audit/wp8.07-criteria.md`, into `docs/design/audit/wp8.08-criteria.md`; check
REV-241's points on the renders (the tree's mark of the edited model, empty groups, the settings over the view, a
cancelled build's word, the folded bar, a dialog's backdrop over the canvas, the glossary links); and write the
marks into `docs/design/audit/wp8.08.json` after `wp8.07.json`, with P1's table time.
