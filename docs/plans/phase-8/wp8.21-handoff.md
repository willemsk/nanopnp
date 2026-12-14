# WP8.21 hand-off

**Step:** implement, at the join's end. Items 1 to 10 are ticked; the join awaits its land. No package pull request
is open yet: the finish writes it.

**Done:**
- Lane A, cherry-picked from `worktree-agent-a7b46804fc3d79e5c`: `24174151` feat: the map's value under the
  pointer, ruler, Move and middle pan (WP8.21 item 5); `e052afd3` feat: the map's colour scales, links and saved
  picture (WP8.21 item 6).
- Lane B, cherry-picked from `worktree-agent-af253801dd0b6e9f3`: `d62d339a` (item 7), `c13998fb` (item 8),
  `e120f906` (item 9).
- `6d85ddb2` test: Meso's residue click takes a charged residue; the framing counts the document's camera; and
  `docs: join lanes A and B (WP8.21 item 10)` with this note.

**Measured:**
- The joined tree, after `uv run just web`, browser required: `test_gui_views_map.py`, `test_gui_views_others.py`
  and `test_gui_frame.py` 136 passed in 141 s on 4 workers (`--dist loadfile`); Meso's VER-107 (f) and
  Molecular's VER-106 (m) 2 passed in 435 s, most of it the two modules' fixtures.
- The lanes' build time from the fan-out (17:26) to each lane's last commit: lane A 27 minutes, lane B 61, against
  D12's 780 minutes serial and 585 in lanes.

**Decided:**
- Lane B's choice in item 9, the document's own `camera` node counted as framing, is accepted at the join, since
  D8 taken literally failed Molecular's VER-106 (m). `web/src/scenes.d.ts` and `scenes.py`'s two docstrings say so;
  there is no example plugin copy of `MoleculeScene`. The review may still revert it.
- Meso's VER-107 (f) failure on lane B's tree came from the test's helper, not the layout: `_click_a_residue` now
  takes a predicate and keeps clicking past a pick with no row in the residues table.
- The lanes' records (item 13's changelog line, the Mol* knowledge note, Plotly's facts and the gallery's missing
  two-series plot) stand as Outcomes under items 5 to 9.

**Open:** none.

**Next:** item 11, the compaction checkpoint, then item 12 of
`docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md` (the measures: `views.states.json`, `exact.py`, a
`RUN`, K4's walk) following `.claude/skills/np-implement/wp.md`.
