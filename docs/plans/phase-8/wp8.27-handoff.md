# WP8.27 hand-off

**Step.** Implement: items 1 to 7 built and ticked; next is item 8 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), the two suites in the browser.

**Done.**

- `0520f54a` feat: the host's folding sections, tab id and kept refusals, and the shared views' marks (WP8.27 item 7).
- `4a4eb01e` docs: tick WP8.27 item 7.

**Measured.**

- `tests/gui/views/test_gui_views_map.py` and `test_gui_views_others.py`, `-n 4 --dist load`, browser required: 78 passed
  in 168 s.
- `tests/gui/frame/test_gui_frame.py`, `test_gui_frame_undo.py` and `test_gui_plugins.py`: 68 passed, 1 failed (the
  example's interface copy, since synced and passed).
- VER-104 (b) without `quiet(page)`: 6 of 8 runs failed before the fix; 24 of 24 passed after.
- The static VER-88, VER-61 and VER-45 files: passed.

**Decided.**

- REV-8.14-2's cause and fix stand in the plan's Outcome under item 7. VER-104 (b) already drops `quiet(page)` (item 8's
  line), and quiets only after the refusal shows, to assert that it and `-2` still stand.
- A folding section (`data-folds`, `data-folded`) wraps its fields, tables and actions in `.np-SectionBody`, hidden
  while folded; its title button has `data-fold`, so `focusField` unfolds it as it does a table. In a folding section
  with a note, every field's, row's and action's held reason is for a reader alone (`FormTableView`'s `quiet`). A
  section folds again where a read brings `folded` anew.
- The tab's id: `crypto.randomUUID()`, or 16 random bytes in hex outside a secure context. A duplicated browser tab
  copies session storage, so it shares the id.
- The map's probe gains `edged`, the ids of the cells layers drawn with every edge: item 8's *Edges* check reads it.
- The unverified mark is a `role="note"` span with `data-unverified`, its `aria-label` and `title`
  "No analytic case verifies <names>.", names joined in words.
- The gallery: the command `gallery:muted` opens chart `which=muted` (every correction of the set applied but
  viscosity, unread); `pick-region` with `right` answers the first physics model's `electrolyte.temperature_K`; the
  equations' first block is marked unverified.
- `/np-gui render`: a one-state file at `electrolyte-folded` (pnp-ns, then `@electrolyte`) drew with no page error and
  K1 passed in both themes. The kit needs `npm ci` in `.claude/scripts/gui/` and every server its states file's
  `dock`, `keys` and `measures` name; `fixture` needs `fixture.sh`. Item 10 adds the state.

**Open.** None.

**Next.** The main session lands these commits. The next helper, on Opus 5.5 at high, reads the plan's item 8 line,
D2 to D14 and VER-118 (n) and (o). It starts at `web/plugins/continuum/index.ts` (the plan's item 8 details), then
writes (n) in `tests/gui/suites/test_gui_continuum.py` and (o) in `test_gui_physics.py`, updating the old ids:
`test_gui_continuum.py` lines 462 (`parts-boundaries` is now `parts`) and 486 (the bands' rows' ids carry the
measure), and VER-104 (f) in `test_gui_physics.py` (about line 375), whose `]` now reaches `solid:<name>` domains. It
checks with `uv run just web`, then `NANOPNP_REQUIRE_BROWSER=1
NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome uv run pytest -n 4 --dist load
tests/gui/suites/test_gui_continuum.py tests/gui/suites/test_gui_physics.py`. Item 10 must update `band:0.7,0.8`
and `parts-boundaries` in `.claude/scripts/gui/continuum.states.json` (lines 309 and 562). Item 11 must fix
`docs/guide/workbench.md` line 155, which still lists "a range typed at one end" among held values, and set
REV-8.14-2's `status` to `fixed`.
