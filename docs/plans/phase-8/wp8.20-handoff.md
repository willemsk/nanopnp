# WP8.20 hand-off

**Step:** implement, item 13 (the measures, D13) done and ticked; item 14 (records) is next, then item 15 (the
digest).

**Done:**
- `5cfee43` fix: the focus kept off the page's body and a log search said, from the criteria's walk (WP8.20 item 13).
- `3fce639` docs: WP8.20's measures and the criteria's walk (WP8.20 item 13).
- `9050bc0` docs: tick WP8.20 item 13, the measures.

**Measured:**
- The second RUN at `b1bd7d8` (`<git common dir>/wp8.20/kit2/`, every file exit 0, no page error): K1 0 of 208
  runs failing; K2 0 of 416; K3 144 of 144 actions in each theme; K11 met in all seven files; the view area 802 px at
  `frame-1280`, 1,228 at `focus-1280`, 848 at `drawer-900`, 700 at `stack-700`.
- K4 (`docs/design/audit/wp8.20-criteria.md`): 40 pass, 0 fail, 15 not applicable (A 23/0/8, AA 17/0/7).
- After `5cfee43`: the frame's and suites' browser tests, 138 passed (browser required); `--only k3,k11` over
  `frame.states.json`: dark 20 of 20, light 18 of 20 (`suite`, `theme-dark`: the run-order artefact recorded at
  `8afb0a3`, not seen in the full RUN), K11 met.
- The two looks: a level-2 tree label 51 px wide at 188 px ("charged-tube" needs 86), a tool's 69 px; the head's parts
  61 of 86 px and 78 of 110 px at 230 px.

**Decided:**
- The hand-off's two looks fail no criterion (each letter drawn, the names whole in the rows' and heading's names,
  whole at 320 × 256 and 720 × 450) and stand on rulings (RUL-P8.4-6's 188 and 230 px, WB-103's one-line head,
  WB-83's indent), so they are not RUL-P7.1-8 misses. Item 15's digest shows them on its 1280 and 1440 px cards for the
  author's marks, quoting these widths. The head now carries its whole text as a title.
- Ctrl+Alt+W acts on the focused tab's view: a focused tab makes its view the active one (`workspace.ts`).
  `workspace:close-view` and `workspace:next-group` now have `enabled`, so the palette greys them where they do not
  apply, and their chords no longer throw a page error.
- `5cfee43`'s focus moves are WCAG 2.4.3 fixes with no specification clause; item 14 may name them in the knowledge
  note.

**Open:** none.

**Next:** item 14, the records, by `/np-implement` (`.claude/skills/np-implement/wp.md`), starting with the ledger
lines the plan's *Scope* lists in `docs/plans/phase-8/audit-ledger.md`, then REV-8.07-2 and REV-8.10-2
(`docs/project/review/`), `changelog.d/` for the plugin interface's breaks (`web/src/workbench-api.d.ts`,
`examples/plugin/src/workbench-api.d.ts`), `docs/guide/plugins.md`, a knowledge note, and
`docs/plans/phase-8/current.md`. On a fresh worktree run `uv run just web` first.
