# WP8.08 hand-off

**Step.** Implement, fourth helper: item 8 begun, not ticked. The branch is `claude/elegant-babbage-oofv8w`; no
package PR is open yet.

**Done.**

- `16f51d4` chore: Molecular's states and measures (WP8.08 item 8). `molecular.states.json`: 13 states on 9 servers (8 on the pore's project, one on
  `charged-tube`), the dock, 22 key actions, and `measures.molecule` for P1. `kit.cjs`: `viewsP1` takes
  `measures.molecule` (`view`, `steps`, `activate`, `hide`, `table`) and times the table's first draw; `frameSnap`
  gives `fields`, each field's shown value. `shoot.cjs`: a write may be `refusable`. `render_workbench.py`: each
  server opens its own copy of a project (`<out>/projects/<server>/<name>`; before, all copies shared one folder),
  the cache built under a lock.

**Measured** (Chromium 158 on SwiftShader, 1440 × 900, the whole pore).

- Whole pore built into `<git common dir>/wp8.08/pore`: 95 s.
- P1 met: 1 build, 1 canvas, 1 mount, draws 34 hidden and 43 shown. The Titratable groups table, 1,092 rows:
  first draw 3,541 ms after the row's click (2,950 ms in a lone page).
- K11 met: 4 tabs wired, 1 separator, 50 to 58.
- K3, second run: 21 of 22 in each theme; light missed `find-residue`, dark `settings-background`, each a check
  timed out on the molecule's redraw. A wait of 2 s now ends each action that redraws it; not yet run again.
  Regions reached in 47 presses of Tab and 47 of Shift+Tab.
- K1 on 6 states (prepare-blocked, prepare-estimated, file-dialog, protonation-picked, edit-staged, pqr), both
  themes: 0 of 12 runs with a violation, no page error.

**Decided.**

- The keys walk ends on the pore's Prepare row (`first-row`), so the dark run starts where the light one did: the
  server keeps the last tool shown.
- Faults seen in the six states' renders (`<git common dir>/wp8.08/kit/try/`), not yet fixed:
  1. Titratable groups: the head's first cell shows no "Group", and the first rows' group cells show over the
     sticky head; the group wraps ("GLU 85 / A") and "State expects, e" takes three lines (WB-84).
  2. Prepare: *Chains in the file* stands open, 12 rows, though D7 says folded; the estimated tilt lies below it.
  3. The blocked note says "22.92 °"; check the space against `Look.text`'s other degrees.
  4. Molecular's reset opens *Orientation, charged-tube* for a PQR model, whose Prepare is held.

**Open.** None.

**Next.** Read the RUN's result, `<git common dir>/wp8.08/kit.log` (one JSON line) and the 26 shots in
`<git common dir>/wp8.08/kit/shots/`, beside the faults above. Fix each fault, then run `--only k1,k2,k3,k11,p1`
again where a fix changes a screen (hand back `RUN`). Then hand back `WORKER` for K4's walk by `np-reviewer`,
after `docs/design/audit/wp8.07-criteria.md`, into `docs/design/audit/wp8.08-criteria.md`; check REV-241's
points on the renders (the tree's mark of the edited model, empty groups, the settings over the view, a
cancelled build's word, the folded bar, a dialog's backdrop over the canvas, the glossary links); and write the
marks into `docs/design/audit/wp8.08.json` after `wp8.07.json`, with P1's table time.
